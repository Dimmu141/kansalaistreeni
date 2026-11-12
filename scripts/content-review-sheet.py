#!/usr/bin/env python3
"""Build a spreadsheet for a human review of the Finnish and Swedish study questions.

  content-review-sheet.py [--topic TOPIC]   write build/review-packets/kansalaistreeni-fi-sv-review.zip

All bundled questions are EDITORIAL: written for the app and source-checked by the assistant, but never
read by a person. The packet lets a reviewer (or two: one for facts and Finnish, one for Swedish) check
each Finnish question beside its Swedish twin, with the answer key, explanations, easy Finnish and the
official source pages. Lessons get their own sheet. The CSV files are UTF-8 with a byte-order mark, so
Excel and Google Sheets open them directly. Nothing in the content changes; apply the returned fixes by
hand, raising each changed question's revision (see docs/CONTENT-AUTHORING.md).
"""
import argparse
import csv
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "app/src/main/assets/demo-content.json"
OUT = ROOT / "build/review-packets"
VERDICTS = ["Fact OK / Fix", "Finnish OK / Fix", "Swedish OK / Fix", "Corrected text or comment"]

INSTRUCTIONS = """Kansalaistreeni – review of the Finnish and Swedish questions
==============================================================

Thank you for checking the questions. The app is an unofficial practice app for Finland's
citizenship test. Each row of questions.csv is one question in Finnish with its Swedish twin.

For every row, please check:
1. Fact: is the marked answer (*) correct according to the source page, and is no other
   option also correct? Is the explanation true and up to date?
2. Finnish: is the question, the options and the explanation clear and natural? Is the
   "easy Finnish" explanation really easy (short sentences, common words)?
3. Swedish: the same for the Swedish version, and does it teach the same fact?

Write OK or Fix in the three verdict columns. For Fix, write the corrected text or a short
comment in the last column. lessons.csv works the same way for the reading texts.

The answer is marked with * in the options column. True/false questions are statements;
their options are Oikein/Väärin (Rätt/Fel).

Return the CSV files by email. Questions: {contact}
"""


def options(question):
    return "\n".join(("* " if o["id"] == question["correctOptionId"] else "  ") + o["text"] for o in question["options"])


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--topic", help="Only this topic id, for a smaller first batch")
    parser.add_argument("--contact", default="dmitry.gurbanov@protonmail.com")
    args = parser.parse_args()
    content = json.loads(CONTENT.read_text(encoding="utf-8-sig"))
    topics = {t["id"]: t for t in content["topics"]}
    if args.topic and args.topic not in topics:
        raise SystemExit(f"Unknown topic {args.topic}; choose from {', '.join(topics)}")
    by_id = {q["id"]: q for q in content["questions"]}
    rows = []
    for fi in content["questions"]:
        if fi["language"] != "fi" or (args.topic and fi["topicId"] != args.topic):
            continue
        sv = by_id.get(fi["id"] + "-sv")
        rows.append([
            fi["id"], topics[fi["topicId"]]["title"], fi["difficulty"], fi.get("format", "SINGLE_CHOICE"), fi["revision"],
            fi["text"], options(fi), fi["explanation"], fi.get("easyExplanation", ""), fi["source"]["url"],
            sv["text"] if sv else "(missing)", options(sv) if sv else "", sv["explanation"] if sv else "",
            sv["source"]["url"] if sv else "", "", "", "", "",
        ])
    lesson_rows = []
    for topic in content["topics"]:
        if args.topic and topic["id"] != args.topic:
            continue
        lessons = topic.get("lessons", {})
        fi, sv = lessons.get("fi"), lessons.get("sv")
        if not fi:
            continue
        sv_sections = {s["id"]: s for s in (sv or {}).get("sections", [])}
        intro = [{"id": "introduction", "title": "", "body": fi.get("introduction", "")}] if fi.get("introduction") else []
        if sv and sv.get("introduction"):
            sv_sections["introduction"] = {"title": "", "body": sv["introduction"]}
        for section in intro + fi["sections"]:
            other = sv_sections.get(section["id"], {})
            lesson_rows.append([
                topic["id"], section["id"], section.get("title", ""), section.get("body", ""), section.get("easyBody", ""),
                other.get("title", ""), other.get("body", ""),
                " ".join(s.get("url", "") for s in section.get("sources", [])), "", "", "", "",
            ])
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"kansalaistreeni-fi-sv-review{'-' + args.topic if args.topic else ''}"
    work = OUT / name
    work.mkdir(exist_ok=True)
    write_csv(work / "questions.csv", ["ID", "Topic", "Difficulty", "Format", "Revision", "FI question", "FI options (* = answer)",
                                       "FI explanation", "FI easy explanation", "FI source", "SV question", "SV options (* = answer)",
                                       "SV explanation", "SV source", *VERDICTS], rows)
    write_csv(work / "lessons.csv", ["Topic", "Section", "FI title", "FI text", "FI easy text", "SV title", "SV text", "Sources",
                                     *VERDICTS], lesson_rows)
    (work / "README.txt").write_text(INSTRUCTIONS.format(contact=args.contact), encoding="utf-8")
    archive = OUT / f"{name}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as packet:
        for path in sorted(work.iterdir()):
            packet.write(path, path.name)
    print(f"{len(rows)} questions and {len(lesson_rows)} lesson sections -> {archive.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
