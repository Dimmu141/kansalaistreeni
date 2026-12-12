"""Checks for scripts/official-coverage.py. Run with Python 3.10+."""
import runpy
import tempfile
import unittest
from pathlib import Path

module = runpy.run_path(str(Path(__file__).with_name("official-coverage.py")))
split_html, split_text, read_material = module["split_html"], module["split_text"], module["read_material"]
match, section_report, summary_markdown = module["match"], module["section_report"], module["summary_markdown"]

FILLER = " Tämä kappale kertoo aiheesta lisää, jotta osio on tarpeeksi pitkä." * 6

PAGE = f"""<html><head><style>h2 {{color: red}}</style><script>var eduskunta = 1;</script></head>
<body><nav><h2>Valikko</h2><a>Etusivu</a></nav>
<h1>Kansalaisuuskokeen oppimateriaali</h1>
<h2>Eduskunta ja lait</h2><p>Eduskunta säätää lait. Kansanedustajat valitaan eduskuntavaaleissa neljän vuoden välein.{FILLER}</p>
<h2>Hätänumero</h2><p>Hätänumero on 112. Soita hätänumeroon, kun henki tai terveys on vaarassa.{FILLER}</p>
<h2>Saamelaiset</h2><p>Saamelaiset ovat Euroopan unionin ainoa alkuperäiskansa. Saamen kieliä puhutaan Lapissa.{FILLER}</p>
<footer><h3>Ota yhteyttä</h3></footer></body></html>"""


def question(qid, topic, text, correct, explanation):
    return {"id": qid, "topicId": topic, "text": text, "language": "fi", "correctOptionId": "a",
            "options": [{"id": "a", "text": correct}, {"id": "b", "text": "Jokin muu"}], "explanation": explanation}


QUESTIONS = [
    question("q-parl", "democracy", "Kuka säätää Suomen lait?", "Eduskunta", "Eduskunta säätää lait."),
    question("q-112", "safety", "Mikä on hätänumero?", "112", "Hätänumeroon soitetaan, kun terveys on vaarassa."),
    question("q-sauna", "culture", "Montako saunaa Suomessa on?", "Noin kolme miljoonaa", "Saunoja on paljon."),
]


class SplitTest(unittest.TestCase):
    def test_html_skips_chrome_and_splits_by_heading(self):
        titles = [title for title, _ in split_html(PAGE)]
        self.assertEqual(titles, ["Eduskunta ja lait", "Hätänumero", "Saamelaiset"])
        self.assertNotIn("var eduskunta", " ".join(text for _, text in split_html(PAGE)))

    def test_text_headings(self):
        raw = "# Luku 1\nEnsimmäinen kappale.\n\nToinen kappale.\n\nLuku 2 Oikeudet\n\nKaikki ovat yhdenvertaisia."
        self.assertEqual([t for t, _ in split_text(raw)], ["Luku 1", "Luku 2 Oikeudet"])

    def test_pdf_is_refused_with_a_hint(self):
        with tempfile.TemporaryDirectory() as folder:
            pdf = Path(folder, "material.pdf")
            pdf.write_bytes(b"%PDF-1.7")
            with self.assertRaises(SystemExit) as raised:
                read_material([pdf])
            self.assertIn("Save the text as .txt", str(raised.exception))


class MatchTest(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder, "luku1.html")
            page.write_text(PAGE, encoding="utf-8")
            self.sections = read_material([page])
        self.rows = {r["question"]["id"]: r for r in match(self.sections, QUESTIONS, "fi")}
        self.report = section_report(self.sections, list(self.rows.values()))

    def title(self, qid):
        return self.sections[self.rows[qid]["best"][1]]["title"]

    def test_questions_land_in_their_section(self):
        self.assertEqual(self.title("q-parl"), "Eduskunta ja lait")
        self.assertEqual(self.title("q-112"), "Hätänumero")
        self.assertEqual(self.rows["q-parl"]["status"], "supported")

    def test_unrelated_question_is_not_found_and_section_is_a_gap(self):
        self.assertEqual(self.rows["q-sauna"]["status"], "not found")
        statuses = {r["section"]["title"]: r["status"] for r in self.report}
        self.assertEqual(statuses["Saamelaiset"], "gap")
        summary = summary_markdown(list(self.rows.values()), self.report, "fi")
        self.assertIn("Saamelaiset", summary.split("## Thin")[0])
        self.assertIn("`q-sauna`", summary)


if __name__ == "__main__":
    unittest.main()
