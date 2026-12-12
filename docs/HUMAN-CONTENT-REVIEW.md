# Human content review — questions reviewed

**Status (recorded 18 Nov 2026):** Dmitri Gurbanov has reviewed the Finnish and Swedish questions in package v18 (200 + 200). The material stays EDITORIAL: it is written for the app and is not official exam material. The per-pair table below is from package v5 and is kept only for history.

**Review packet (Nov 2026):** `python scripts/content-review-sheet.py` writes `build/review-packets/kansalaistreeni-fi-sv-review.zip` with every Finnish question beside its Swedish twin (answer key, explanations, easy Finnish, sources) and every lesson section, plus verdict columns for facts, Finnish and Swedish. `--topic democracy` gives a smaller first batch. The table below is from package v5 and is kept for history; the packet covers the current 200 concepts.

Originally prepared for demo package `fi-civics-demo`, version 5.

Use [CONTENT-REVIEW.md](CONTENT-REVIEW.md), the question and lesson fingerprints in `source-review.json`, and the actual JSON package. The ledger records assistant source checks dated 6 and 7 October 2026; it is not a substitute for independent review. Recheck the live official sources and current citizenship-test material status before writing any new coverage or exam claims.

## Review scope

Review each Finnish question together with its Swedish variant, easier-Finnish explanation, English support, vocabulary, wrong answers and exact source reference. Vocabulary contexts reuse question explanations. Standalone lessons now require separate review of all Finnish, Swedish and English sections, easy-Finnish wording and source references.

For every pair, record the reviewer, date and question fingerprint; exact source section and current evidence; whether the key is correct and unambiguous; whether distractors could also be correct; whether wording is natural and understandable; whether FI/SV/EN variants teach the same fact; whether vocabulary meanings are accurate in context; and the reuse/attribution decision. Keep factual, language, easy-language and publication decisions separate.

| Finnish ID | Swedish ID | Factual review | Language review | Publication decision |
|---|---|---|---|---|
| demo-parliament | demo-parliament-sv | Pending | Pending | Pending |
| demo-members | demo-members-sv | Pending | Pending | Pending |
| demo-equality | demo-equality-sv | Pending | Pending | Pending |
| demo-religion | demo-religion-sv | Pending | Pending | Pending |
| demo-independence | demo-independence-sv | Pending | Pending | Pending |
| demo-eu | demo-eu-sv | Pending | Pending | Pending |
| demo-contract | demo-contract-sv | Pending | Pending | Pending |
| demo-safety | demo-safety-sv | Pending | Pending | Pending |
| demo-emergency | demo-emergency-sv | Pending | Pending | Pending |
| demo-library | demo-library-sv | Pending | Pending | Pending |
| demo-languages | demo-languages-sv | Pending | Pending | Pending |
| demo-expression | demo-expression-sv | Pending | Pending | Pending |
| demo-term | demo-term-sv | Pending | Pending | Pending |
| demo-voting | demo-voting-sv | Pending | Pending | Pending |
| demo-courts | demo-courts-sv | Pending | Pending | Pending |
| demo-privacy | demo-privacy-sv | Pending | Pending | Pending |
| demo-basic-education | demo-basic-education-sv | Pending | Pending | Pending |
| demo-follow-law | demo-follow-law-sv | Pending | Pending | Pending |
| demo-sweden | demo-sweden-sv | Pending | Pending | Pending |
| demo-autonomy | demo-autonomy-sv | Pending | Pending | Pending |
| demo-suffrage | demo-suffrage-sv | Pending | Pending | Pending |
| demo-oral-contract | demo-oral-contract-sv | Pending | Pending | Pending |
| demo-orientation | demo-orientation-sv | Pending | Pending | Pending |
| demo-protective-equipment | demo-protective-equipment-sv | Pending | Pending | Pending |
| demo-emergency-call | demo-emergency-call-sv | Pending | Pending | Pending |
| demo-library-fee | demo-library-fee-sv | Pending | Pending | Pending |
| demo-library-return | demo-library-return-sv | Pending | Pending | Pending |
| demo-assembly | demo-assembly-sv | Pending | Pending | Pending |
| demo-association | demo-association-sv | Pending | Pending | Pending |
| demo-sami | demo-sami-sv | Pending | Pending | Pending |

## Recording a decision

For each pair, add a dated record with: question IDs/fingerprints; reviewer and role; exact evidence and source date; factual decision; FI/SV/EN/easier-Finnish decisions; reuse decision; proposed correction with reason; and publication decision. Do not mark approval merely because machine validation passes. Store only reviewer information they agree to share.

Corrections follow [CONTENT-AUTHORING.md](CONTENT-AUTHORING.md): increment package version; increment question revision when practised content changes; translation-only edits may retain the revision. Refresh source-review fingerprints after actual review and run the complete verification gate. Review the changed reading lesson, vocabulary and backup/restore journey as well as the question itself.

Official source links do not turn app-authored questions into official exam questions. Keep DEMO status until a separate editorial/publication decision supports a change. Authentic official material requires reviewed origin and reuse rights.

Standalone lesson review is pending for every topic: democracy, rights, history, work, everyday and culture. Review all three language variants together using `lessonReviews` in the ledger. No human testing was performed in v0.15; it remains deferred at the product owner’s request.
