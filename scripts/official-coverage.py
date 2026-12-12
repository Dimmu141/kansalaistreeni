"""Map the app's questions to the official citizenship-test study material.

Run this on the day Migri publishes the material. Save each chapter page as
HTML (or the text as .txt/.md), then:

    python scripts/official-coverage.py material/*.html --language fi
    python scripts/official-coverage.py material-sv/*.html --language sv

It splits the material into sections by heading and matches every question in
the chosen language to its closest section (TF-IDF on word stems). It writes:

    build/official-coverage/<lang>/summary.md          gaps and weak matches
    build/official-coverage/<lang>/section-coverage.csv  each section, how many questions
    build/official-coverage/<lang>/question-map.csv      each question, its best section

The scores are hints for a human editor, not decisions: a "gap" section needs
new questions, a "not found" question needs checking against the material.

    python scripts/official-coverage.py --self-check

runs the matcher with the app's own lessons standing in for the material and
reports how often a question lands in its own topic (a sanity check).
"""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "app" / "src" / "main" / "assets" / "demo-content.json"
OUT = ROOT / "build" / "official-coverage"

STEM = 6
STRONG, WEAK = 0.20, 0.10
THIN_SECTION_WORDS = 40

STOPWORDS = {
    "fi": set("""ja tai on ei se ne ovat oli olla että kun jos mutta myös sekä kuin
        joka jotka mikä mitkä kuka ketkä missä mihin mistä miten milloin miksi
        tämä tämän tässä nämä niiden sen sitä siitä siihen hän he me te sinä minä
        voi voit voivat pitää täytyy saa saavat esimerkiksi eli noin vain kaikki
        jokainen muun muut muita suomessa suomen suomi""".split()),
    "sv": set("""och eller är inte det den de var vara att när om men även samt än
        som vilken vilka vad vem var hur varför denna detta dessa deras han hon
        vi ni du jag kan får måste ska till för med från på av alla varje andra
        exempel finland finlands""".split()),
}

WORD = re.compile(r"[a-zåäöéü]{3,}")


def stems(text, language):
    stop = STOPWORDS.get(language, set())
    return [w[:STEM] for w in WORD.findall(text.lower()) if w not in stop]


class _SectionParser(HTMLParser):
    """Splits an HTML page into (heading, text) pairs, skipping page chrome."""

    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "svg", "form", "button"}
    HEADINGS = {"h1", "h2", "h3", "h4"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections = []
        self.skip_depth = 0
        self.in_heading = False
        self.heading = []
        self.title = "(start)"
        self.body = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip_depth += 1
        elif tag in self.HEADINGS and not self.skip_depth:
            self._flush()
            self.in_heading, self.heading = True, []
        elif tag in {"p", "li", "br", "div", "tr"}:
            self.body.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip_depth:
            self.skip_depth -= 1
        elif tag in self.HEADINGS and self.in_heading:
            self.in_heading = False
            self.title = " ".join("".join(self.heading).split()) or "(untitled)"

    def handle_data(self, data):
        if self.skip_depth:
            return
        (self.heading if self.in_heading else self.body).append(data)

    def _flush(self):
        text = " ".join("".join(self.body).split())
        if text:
            self.sections.append((self.title, text))
        self.body = []

    def close(self):
        super().close()
        self._flush()


def split_html(raw):
    parser = _SectionParser()
    parser.feed(raw)
    parser.close()
    return parser.sections


def split_text(raw):
    """Markdown headings, or short unpunctuated lines standing alone, start a section."""
    sections, title, body = [], "(start)", []
    blocks = re.split(r"\n\s*\n", raw.replace("\r\n", "\n"))
    for block in blocks:
        lines = [line.strip() for line in block.strip().split("\n") if line.strip()]
        if not lines:
            continue
        first = lines[0]
        markdown = first.startswith("#")
        bare = len(lines) == 1 and len(first) <= 90 and not first.endswith((".", ":", "?", "!", ","))
        if markdown or bare:
            if body:
                sections.append((title, " ".join(body)))
            title, body = first.lstrip("#").strip() or "(untitled)", []
            lines = lines[1:]
        body.extend(lines)
    if body:
        sections.append((title, " ".join(body)))
    return sections


def read_material(paths):
    sections = []
    for path in paths:
        path = Path(path)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            sys.exit(f"{path}: PDF is not read directly. Save the text as .txt (or install pypdf and convert) first.")
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
        parts = split_html(raw) if suffix in {".html", ".htm"} else split_text(raw)
        for index, (title, text) in enumerate(parts, 1):
            sections.append({"id": f"{path.stem}#{index}", "file": path.name, "title": title, "text": text})
    return sections


def question_text(question):
    correct = next((o["text"] for o in question["options"] if o["id"] == question["correctOptionId"]), "")
    return " ".join([question["text"], correct, question.get("explanation", "")])


def tfidf(documents):
    """documents: list of stem lists. Returns (idf, vectors) with unit-length vectors."""
    df = Counter()
    for doc in documents:
        df.update(set(doc))
    n = len(documents)
    idf = {term: math.log((1 + n) / (1 + count)) + 1 for term, count in df.items()}
    return idf, [vector(doc, idf) for doc in documents]


def vector(doc, idf):
    counts = Counter(t for t in doc if t in idf)
    v = {t: (1 + math.log(c)) * idf[t] for t, c in counts.items()}
    norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {t: x / norm for t, x in v.items()}


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(t, 0.0) for t, x in a.items())


def match(sections, questions, language):
    idf, section_vectors = tfidf([stems(s["title"] + " " + s["text"], language) for s in sections])
    rows = []
    for q in questions:
        qv = vector(stems(question_text(q), language), idf)
        scored = sorted(((cosine(qv, sv), i) for i, sv in enumerate(section_vectors)), reverse=True)
        best = scored[0] if scored else (0.0, None)
        second = scored[1] if len(scored) > 1 else (0.0, None)
        status = "supported" if best[0] >= STRONG else "check" if best[0] >= WEAK else "not found"
        rows.append({"question": q, "best": best, "second": second, "status": status})
    return rows


def section_report(sections, rows):
    counts, best_scores = Counter(), defaultdict(float)
    for row in rows:
        score, index = row["best"]
        if index is not None and row["status"] != "not found":
            counts[index] += 1
            best_scores[index] = max(best_scores[index], score)
    report = []
    for i, s in enumerate(sections):
        words = len(s["text"].split())
        if words < THIN_SECTION_WORDS:
            status = "short (ignored)"
        elif counts[i] == 0:
            status = "gap"
        elif counts[i] < 2:
            status = "thin"
        else:
            status = "covered"
        report.append({"index": i, "section": s, "words": words, "questions": counts[i],
                       "best": best_scores[i], "status": status})
    return report


def write_outputs(sections, rows, report, language, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "question-map.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "topic", "status", "score", "best_section", "best_title", "second_section", "second_score", "question"])
        for row in sorted(rows, key=lambda r: (r["question"]["topicId"], r["best"][0])):
            q, (score, i), (score2, j) = row["question"], row["best"], row["second"]
            w.writerow([q["id"], q["topicId"], row["status"], f"{score:.3f}",
                        sections[i]["id"] if i is not None else "", sections[i]["title"] if i is not None else "",
                        sections[j]["id"] if j is not None else "", f"{score2:.3f}", q["text"]])
    with open(out_dir / "section-coverage.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["section_id", "file", "title", "words", "questions", "best_score", "status"])
        for r in report:
            s = r["section"]
            w.writerow([s["id"], s["file"], s["title"], r["words"], r["questions"], f"{r['best']:.3f}", r["status"]])
    (out_dir / "summary.md").write_text(summary_markdown(rows, report, language), encoding="utf-8")


def summary_markdown(rows, report, language):
    status = Counter(r["status"] for r in rows)
    sections = Counter(r["status"] for r in report)
    lines = [
        f"# Official material coverage ({language})", "",
        "Scores are TF-IDF hints for an editor, not decisions. Read the section before acting.", "",
        f"- Questions: {len(rows)} (supported {status['supported']}, check {status['check']}, not found {status['not found']})",
        f"- Sections: {len(report)} (covered {sections['covered']}, thin {sections['thin']}, gap {sections['gap']}, short {sections['short (ignored)']})",
        "", "## Gaps: sections with no matching question", "",
    ]
    gaps = [r for r in report if r["status"] == "gap"]
    lines += [f"- `{r['section']['id']}` {r['section']['title']} ({r['words']} words)" for r in gaps] or ["- none"]
    lines += ["", "## Thin sections: one matching question", ""]
    thin = [r for r in report if r["status"] == "thin"]
    lines += [f"- `{r['section']['id']}` {r['section']['title']}" for r in thin] or ["- none"]
    lines += ["", "## Questions not found in the material", ""]
    missing = [r for r in rows if r["status"] == "not found"]
    lines += [f"- `{r['question']['id']}` ({r['question']['topicId']}, {r['best'][0]:.2f}) {r['question']['text']}" for r in missing] or ["- none"]
    lines += ["", "## By topic", "", "| Topic | Questions | Supported | Check | Not found |", "|---|---|---|---|---|"]
    by_topic = defaultdict(Counter)
    for r in rows:
        by_topic[r["question"]["topicId"]][r["status"]] += 1
    for topic, c in sorted(by_topic.items()):
        lines.append(f"| {topic} | {sum(c.values())} | {c['supported']} | {c['check']} | {c['not found']} |")
    return "\n".join(lines) + "\n"


def load_questions(language):
    content = json.loads(CONTENT.read_text(encoding="utf-8"))
    return content, [q for q in content["questions"] if q["language"] == language]


def self_check(language):
    """Use the app's own lessons as stand-in material: each question should land in its own topic."""
    content, questions = load_questions(language)
    sections = []
    for topic in content["topics"]:
        lesson = topic.get("lessons", {}).get(language)
        for part in (lesson or {}).get("sections", []):
            sections.append({"id": f"{topic['id']}#{part['id']}", "file": topic["id"], "title": part["title"],
                             "text": part["body"] + " " + part.get("easyBody", "")})
    rows = match(sections, questions, language)
    hits = sum(1 for r in rows if r["best"][1] is not None and sections[r["best"][1]]["file"] == r["question"]["topicId"])
    rate = hits / len(rows)
    print(f"Self-check ({language}): {len(questions)} questions, {len(sections)} lesson sections; "
          f"{rate:.0%} land in their own topic; {sum(r['status'] == 'not found' for r in rows)} not found.")
    return rate


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("material", nargs="*", help="saved material pages (.html/.htm/.md/.txt)")
    parser.add_argument("--language", choices=["fi", "sv"], default="fi")
    parser.add_argument("--out", type=Path, default=None, help=f"output folder (default {OUT.relative_to(ROOT)}/<lang>)")
    parser.add_argument("--self-check", action="store_true", help="match against the app's own lessons instead")
    args = parser.parse_args(argv)
    if args.self_check:
        ok = all(self_check(lang) >= 0.7 for lang in ("fi", "sv"))
        return 0 if ok else 1
    if not args.material:
        parser.error("give the saved material files, or --self-check")
    sections = read_material(args.material)
    if not sections:
        sys.exit("No text sections found in the material.")
    _, questions = load_questions(args.language)
    rows = match(sections, questions, args.language)
    report = section_report(sections, rows)
    out_dir = args.out or OUT / args.language
    write_outputs(sections, rows, report, args.language, out_dir)
    print(summary_markdown(rows, report, args.language).split("## Gaps")[0].strip())
    print(f"Wrote {out_dir.relative_to(ROOT) if out_dir.is_relative_to(ROOT) else out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
