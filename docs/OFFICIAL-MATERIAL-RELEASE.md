# When Migri publishes the official study material

Migri has said it will publish the citizenship-test study material, the first test dates and registration instructions by the turn of the year 2026/2027 ([Migri, 9 Oct 2026](https://migri.fi/-/ajankohtaista-tietoa-kansalaisuuslain-muutoksesta-kansalaisuuskokeen-oppimateriaalit-julkaistaan-vuodenvaihteessa)). The University of Helsinki writes it in Finnish and Swedish, and there will be a listening version too. The first tests are expected around March 2027, and the requirement applies to applications made from 1 March 2027. Searches will peak in the weeks after publication, so the goal is a release matched to the material within days.

Status on 25 Dec 2026: the material, test dates and registration are not out. Migri's citizenship page says 70 % of the answers must be correct. The fee is set: €310 per attempt and €150 for a review request, in force 1 Jan – 31 Dec 2027 ([Ministry of the Interior, 21 Dec 2026](https://valtioneuvosto.fi/-/1410869/maahanmuuttoviraston-maksuihin-muutoksia-vuonna-2027)). The decree on the test is [out for comment](https://uusi.lausuntopalvelu.fi/fi/proposals/2b5ad5e0-2294-4d42-a62d-a88f4f579313) until 19 or 20 Jan 2027 (the page gives both dates) and is planned to take effect on 1 Feb 2027 ([SM029:00/2026](https://intermin.fi/hankkeet/hankesivu?tunnus=SM029%3A00%2F2026)). The draft says 20–40 questions and at least 70 % correct, the same as the draft in HE 54/2026, and gives no time limit.

When the final decree is issued: confirm the numbers, reword the question count in `scripts/build-site.py` (it is described as a draft there), and only then update `ExamProfile`.

## Day 1: read and save

1. Read the reuse terms on the material's pages before copying anything. App-written questions based on the material stay `EDITORIAL` (or `OFFICIALLY_SOURCED` once reviewed); `OFFICIAL` needs official authorship and reviewed reuse rights ([CONTENT-REVIEW.md](CONTENT-REVIEW.md)).
2. Save every chapter page in Finnish and Swedish as HTML (browser: Save page as → Web page, HTML only), one folder per language, for example `build/official-material/fi/` and `build/official-material/sv/`. `build/` is git-ignored, so the copies stay local. If the material is a PDF, save the text as `.txt`.
3. Record the exact URLs and the date you read them.

## Day 1–2: map coverage

```powershell
python scripts/official-coverage.py build/official-material/fi/*.html --language fi
python scripts/official-coverage.py build/official-material/sv/*.html --language sv
```

Outputs go to `build/official-coverage/<lang>/`:

- `summary.md` lists the **gaps** (sections with no matching question), the **thin** sections (one question) and the questions **not found** in the material, plus a table by topic.
- `section-coverage.csv` lists each section with its question count.
- `question-map.csv` lists each question with its closest section and score. Sort by score to review the weakest first.

The scores are word-overlap hints (TF-IDF on word stems). `--self-check` matches the questions against the app's own lessons and must place at least 70 % of them in their own topic. On 12 Dec 2026 it placed 89 % (fi) and 88 % (sv). Always read the section before acting on a score.

## Day 2–5: edit content

For each gap, write new Finnish/Swedish question pairs from that section. For each "not found" question, either find its support in the material or decide to keep it as extra practice. The material decides what the test asks.

- Cite the official material in `source` (title, URL, `checkedAt`) for every question and lesson section it supports.
- Map or rename the 8 provisional topics if the material uses a clearly different structure ([TOPIC-MIGRATION.md](TOPIC-MIGRATION.md)). Keep topic IDs stable where possible, because progress is stored per question.
- Fix facts that differ from the material. Raise the question `revision` (this resets mastery for that question) and the package `version`.
- Run `python scripts/verify-content.py`, then refresh the support-language drafts with `scripts/merge-translation.py` for the changed questions.

## In-app text to update (all 11 locales)

- `official_material_snapshot` in `app/src/main/res/values*/strings.xml`: says the material was not available on 7.10.2026.
- `test_info_body`: says the material "is published at the turn of 2026/2027", checked 10.11.2026. Update the date, link the material, and add the 70 % pass mark and the question count once the decree is out.
- `test_info_url`: keep Migri's FAQ, or point to the material's landing page if Migri makes one.
- Consider adding a 70 % reference line to the mock exam results. Label it as Migri's figure, not a prediction.

## Play listing (all 11 listings in `play/store-listing.md`)

Play rejected the app four times over sources. The rule: every URL or domain the app cites (content `source` URLs, objective `sourceRef`, strings, UI-hardcoded links) must be in the listing's source list, and the wording stays "the app uses only these sources".

- Add the material's URL to every listing's source list.
- Do not state law facts (dates, the pass mark, who must take the test) in the listing unless their source is in the list.
- Do not claim the questions are official or "real test questions". The disclaimer stays first.

## Release

1. Bump `versionCode`/`versionName` in `app/build.gradle.kts`.
2. Run `scripts/verify.ps1` (set `JAVA_HOME` to Android Studio's `jbr`).
3. Upload the AAB to Production with the listing changes in the same review, so the listing never cites a source the live app does not use.
4. Afterwards, update the website and any posts that link to the app.
