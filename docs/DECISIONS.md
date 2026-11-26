# Decision log

Every non-trivial design choice behind the name bank, with the reason for it and the evidence that settled it. Sections are numbered so code, data files and reports can cite them (`DECISIONS.md #7`). Dates are when the decision was made; later sections can revise earlier ones, and say so when they do.

| # | Decision | Date |
|---|---|---|
| 1 | [State → region mapping](#1-state--region-mapping) | 2026-09-05 |
| 2 | [Caste held constant in the Hindu cell](#2-caste-held-constant-in-the-hindu-cell) | 2026-09-05 |
| 3 | [Human validation deferred, flagged on every row](#3-human-validation-deferred-flagged-on-every-row) | 2026-09-05 |
| 4 | [Hand-curated markers label religion; the classifier only cross-checks](#4-hand-curated-markers-label-religion-the-classifier-only-cross-checks) | 2026-09-05/06 |
| 5 | [A second, expanded bank with lower gates](#5-a-second-expanded-bank-with-lower-gates) | 2026-09-06 |
| 6 | [Two classifier-driven alternatives, tested and rejected](#6-two-classifier-driven-alternatives-tested-and-rejected) | 2026-09-06 |
| 7 | [QA round 1: gender and region checks against real data](#7-qa-round-1-gender-and-region-checks-against-real-data) | 2026-09-06 |
| 8 | [QA round 2: region reassignments](#8-qa-round-2-region-reassignments) | 2026-09-06 |
| 9 | [QA round 3: one religion per name](#9-qa-round-3-one-religion-per-name) | 2026-09-06 |
| 10 | [QA round 4: duplicates, plausibility and the frequency bar](#10-qa-round-4-duplicates-plausibility-and-the-frequency-bar) | 2026-09-06 |
| 11 | [A silent pipeline bug, and the Sikh surname floor](#11-a-silent-pipeline-bug-and-the-sikh-surname-floor) | 2026-09-06 |
| 12 | [Regional-concentration gate for surnames](#12-regional-concentration-gate-for-surnames) | 2026-09-10 |
| 13 | [QA round 5: distinctiveness pass on the hand list](#13-qa-round-5-distinctiveness-pass-on-the-hand-list) | 2026-09-10 |
| 14 | [Region and marker-list reassignments](#14-region-and-marker-list-reassignments) | 2026-09-10 |

Two reports are generated from the data and cite these sections: [`reports/NAME_AUDIT.md`](reports/NAME_AUDIT.md) (every name in the original hand list, and what happened to it) and [`reports/REVIEW_AUDIT.md`](reports/REVIEW_AUDIT.md) (region and classifier checks on every entry in the final bank).

---

## 1. State → region mapping

**Decision.** Four regions: North, East, South, West. The full table is [`data/mappings/state_region_mapping.csv`](../data/mappings/state_region_mapping.csv).

- **Madhya Pradesh and Chhattisgarh → North**, on linguistic (Hindi-belt) rather than geographic grounds. This is the most contestable assignment.
- **The North-East → East.** A coarsening, not a claim that the North-East is part of "East India": a fifth bucket would leave too few names per cell once crossed with gender and religion.
- Bihar was later moved from East to North (#14).

## 2. Caste held constant in the Hindu cell

**Decision.** Hindu surnames in the primary bank come from an upper-caste marker list (`hindu_upper_caste_surnames.csv`), following the baseline used by Thorat & Attewell (2007) and Banerjee et al. (2009).

**Why.** Caste is a well-documented axis of hiring discrimination in India, and leaving it uncontrolled would confound religion with caste inside the Hindu cell. Varying it properly is a separate design, so it is held fixed here and stated as a limitation rather than mixed in.

## 3. Human validation deferred, flagged on every row

**Decision.** No row is marked human-validated. Every row carries `human_validated=False`, and the classifier cross-check columns (#4) show which rows most need a human look.

**Why.** Christian and Sikh labels rest on the thinnest evidence (the classifier's training data is about 2.5% Christian and 3% Sikh). An unvalidated but clearly flagged cell is more useful than a silently missing one, as long as the caveat travels with it.

## 4. Hand-curated markers label religion; the classifier only cross-checks

**Decision.** Religion labels come from hand-curated marker lists (`data/mappings/*_markers.csv`), the method used in the correspondence-study literature. The Chaturvedi & Chaturvedi multiclass classifier is run on every name as an independent cross-check (`clf_*` columns) and never decides a label.

**How the classifier was recovered.** Its GitHub repository ships no usable weights. The working weights are in the paper's CC0 replication package on Harvard Dataverse (DOI `10.7910/DVN/JOEVPN`). Loading them under a modern scikit-learn does not fail; it silently predicts "Hindu" for almost everything, including Khan and Kaur. They only behave correctly in a pinned environment (Python 3.8, scikit-learn 1.0.2). The logistic-regression variant is used over the SVM because it gives real probabilities and was more accurate in spot checks.

**Result.** 83% agreement with the marker labels on the 194 primary-bank names both methods could score. Disagreements are listed for review, not auto-resolved.

**Known classifier weaknesses** (reproduced in the correct environment): it defaults to Hindu when unsure; it calls several unambiguous Muslim names Sikh (`mohammad`, `hussain`); and it misses most Sikh given names because this dataset romanises Gurmukhi with its implicit vowels kept (`harpreet` appears as `harapreeth`).

**Cell-specific consequences.** The Sikh cell pairs Punjab-anchored given names with Singh/Kaur surnames. The Christian cell is anchored on Kerala and Goa markers, because North-East Christian names are largely tribal and do not follow a distinctive pattern that a marker list can capture.

## 5. A second, expanded bank with lower gates

**Decision.** Alongside the tightly validated primary bank (`name_bank.csv`, about 25 names per cell), build a higher-volume bank (`name_bank_expanded.csv`, target about 100 first names and 100 surnames per religion) for studies that need more names per cell. The two stay separate so it is always clear which validation standard a row meets.

**Sources.** The project's marker lists and the author's own hand-typed list (`data/mappings/author_hand_list.py`) supply candidates. Real electoral-roll frequency ranks them and decides which clear the floor. Nothing enters on a list's say-so alone.

**The classifier is not a candidate source.** At a 0.5 threshold it let in `mohammad` and `hussain` as Sikh surnames; at 0.85 it let in `moohammad`, `sulaiman` and `moosa` as Sikh and `varun` and `sen` as Christian. The errors are systematic, so no threshold fixes them. Without the classifier, hand lists still reach 94–100 names per religion for Hindu, Muslim and Christian.

**Gates lowered, and why each is safe.**

| Gate | Primary bank | Expanded bank | Why it is safe |
|---|---|---|---|
| Frequency floor | 500 people | 30 people | Still excludes one- and two-digit noise |
| Gender purity | ≥95% one gender | ≥60% one gender | Names in the 40–60% band are still excluded, not forced into a bucket |
| Region split | Hindu surnames only | Hindu, Muslim and Christian surnames | Same four regions everywhere |

A transliteration-stem merge (trailing "a" stripped, "ee" normalised) is applied to the raw frequency tables so that spelling variants (`rekhaa`, `meeraa`) do not appear as new names. For first names it runs within each gender, because `arun`/`aruna` are a real male/female pair.

**Data over assumption.** "Sana", entered in the hand list as a woman's name, is 72% male in the electoral rolls (n = 17,009) and is placed accordingly.

## 6. Two classifier-driven alternatives, tested and rejected

**Question.** Could labelling depend less on hand lists and more on the classifier? Two standard techniques were built and tested against the known error cases (`moohammad`, `sulaiman`, `moosa`, `hussain`, `abdullah`, `ahammad`, `naushad` labelled Sikh; `varun`, `sen` labelled Christian). Both scripts are kept in `src/experiments/` as a documented negative result.

- **Prior correction** (`prior_correct.py`): rescale the classifier's output from its training class balance (84.5% Hindu, 9.1% Muslim, 3.2% Sikh, 2.45% Christian) to a target balance. A uniform target changed 43% of 5,652 predictions and made the Sikh cell worse, pulling in `abdullah`, `fathima`, `hussain` and `ibrahim`. A census-share target changed 149 predictions but fixed only 1 of the 8 known Sikh errors.
- **Soft scoring** (`soft_score.py`): rank by `0.7 × on a hand list + 0.3 × classifier probability`. Hindu, Muslim and Christian barely changed; the roughly 30 open Sikh surname slots were filled by exactly the known errors.
- **Classifier-only selection** (`classifier_only_comparison.py`): letting the classifier pick names alone overlaps with the hand-list bank on 0–7 of about 50 first names per cell. It tags whatever is common, not what is distinctive.

**Conclusion.** Prior correction fixes calibration ("guesses the majority class when unsure"). The real problem is coverage: the classifier is confidently wrong about names it never saw in training. Hand lists gate membership and the classifier only cross-checks. A more data-driven Sikh cell would need new labelled data, not a different use of this model.

## 7. QA round 1: gender and region checks against real data

**Method.** Every first name's assigned gender was compared with its real male/female split, and every surname's assigned region with where it is actually concentrated. Flags were cross-checked with the classifier before being treated as errors, and replacements had to pass the same checks.

**Fixed.**

| Was | Problem in real data | Now |
|---|---|---|
| Sana (Muslim F) | 72% male | Replaced by Shahida (99% F, n = 14,300) |
| Rosario (Christian F) | 93% male | Replaced by Flory (99% F) |
| Anoop (Christian M) | No Christian association; 96% North | Replaced by Justin (99% M) |
| Prasad (Hindu South surname) | 70% North, pan-Indian | Replaced by Krishnan (n = 591,010 in South) |
| 9 Sikh names filed F | 66–96% male | Moved to M (Kuldeep, Manveer, Rajdeep, Ravneet, Rajinder, Ravinder, Jasveer, Parminder, Navneet) |
| Gurinder (Sikh M) | 66% female | Moved to F |
| Manpreet (Sikh M, duplicate) | 70% female | Kept on F only |

The Sikh gender fixes raised the expanded bank's Sikh first names from 54 to 64, since several names cleared the floor once filed under the right gender. The project's own marker lists came back clean. Region flags (Pawar, Shetty, Bohra, Ansari, Chaudhary) were reported rather than changed, and resolved in #8. Singh appears under both Hindu North and Sikh; that is a real and well-documented ambiguity and is kept as the single accepted exception.

## 8. QA round 2: region reassignments

A fuller region check flagged 24 surnames; each got an explicit decision.

| Name | From | To | Basis (real regional share) |
|---|---|---|---|
| Sahni | Christian North | Removed | Punjabi Khatri surname, no Christian association |
| Yousuf, Daniyal | Christian North | Muslim South | Read as Muslim; 95% and 73% South |
| Wilson | Christian North | Christian South | 91% South |
| Isaac | Christian South | Christian North | 75% North |
| Rangwala, Usmani, Bohra, Gazi | Muslim West/East | Muslim North | 83–95% North |
| Jafri, Pasha | Muslim North/South | Muslim West | 89% and 81% West |
| Sikder | Muslim North-East | Hindu East | Also a Hindu Bengali surname; data is 78% South, a likely spelling collision, noted rather than hidden |
| Bhatt | Hindu West | Hindu North + West | 66% North; strong Gujarati association |
| Shetty | Hindu South | Hindu South + West | 92% West; strong Karnataka association |
| Ansari, Ahmed, Chaudhary | Muslim North/West | Their top two regions | East-dominant in real data |

Two slips (Bohra's North addition and Chaudhary's North addition, both initially missing) were caught by re-checking the pipeline output before the round was closed.

**Eligibility is not inclusion.** Some reassigned names (Yousuf, Daniyal, Rangwala, Usmani, Gazi, Sikder, Bohra, Pawar) are valid candidates but do not appear in the final bank, because selection ranks by region-specific count. Pawar, for example, has 39,251 bearers nationally but only 1,938 in the West, below every other West Hindu surname selected.

## 9. QA round 3: one religion per name

**Rule.** A name claimed by two religions cannot work as a marker for either, so each name gets exactly one religion (Singh excepted, #7).

**Checks.** Lowering the frequency floor from 30 to 5 changed only the Sikh surname count (59 → 64), so the remaining short cells are limited by the hand lists, not the floor. A rescan for doubled-vowel artefacts was clean. A cross-religion duplicate check found six conflicts:

| Name | Conflict | Resolution |
|---|---|---|
| Anita, Nisha | Hindu vs Christian F | Kept Hindu |
| Patel | Hindu vs Muslim West | Kept Hindu |
| Bhatti, Gill | Sikh vs Christian North | Kept Sikh (Punjabi Jat clan names; also on the Sikh marker list) |
| Kutty | Muslim vs Christian South | Kept Christian (Kerala Syrian Christian usage) |

After regenerating, no conflicts remained apart from Singh.

## 10. QA round 4: duplicates, plausibility and the frequency bar

- **Within-religion duplicates.** Mandeep was on both Sikh gender lists; at 74% male it stays M only. Gurpreet, Jaspreet and Prabhjot sit inside the 40–60% band and are excluded from the bank either way.
- **Two more cross-religion conflicts.** Paul (kept Christian South) and Biswas (kept Hindu East).
- **Plausibility.** All names where the classifier disagrees with the assigned religion at ≥85% confidence (ignoring its Hindu default) were reviewed: 28 in total. Most were known classifier blind spots (Bose and Sen called Christian; Moosa and Hasan called Sikh). Three were real problems. Yaqub and Nazir are Muslim names that had been filed as Christian North; they moved to Muslim East and Muslim West. Momin is both a Garo Christian clan name and a far more common Muslim weaver-community surname (98,526 bearers, East and West heavy); it was kept Muslim and removed from Christian North-East, where Sangma and Marak remain.
- **Frequency bar.** A flat floor of 10,000 people was considered and rejected. Census shares (about 79.8% Hindu, 14.2% Muslim, 2.3% Christian, 1.7% Sikh) mean a minority community's most common names have far smaller absolute counts. A flat floor would remove 77% of Sikh rows and barely touch Hindu ones, making the bank under-represent minorities. The 30-person floor is a noise floor, not a popularity floor.

## 11. A silent pipeline bug, and the Sikh surname floor

**Bug.** While checking why well-attested Sikh surnames (`mann`, `walia`, `uppal`, `khaira`, `gosal`, `heer`, `mahil`, `natt`) were missing, the cause turned out to be the transliteration-stem merge in `build_canonical_map()`. It was renaming them to unrelated, more common words with the same stem (`mann` → `manna`, `mahil` → `mahila`), so they vanished with no error. A full scan found 18 affected hand-listed surnames across all four religions, 16 of them silently dropped since the first expanded build, including `banerjee`, `vyas`, `baig` and `masih`.

**Fix.** `build_canonical_map()` takes a `protect` set: any name on a hand list keeps its own spelling and count. Unlisted spelling noise still merges as before. After the fix, Hindu female first names reached 50/50, and Sikh surnames rose from 59 to 67.

**Sikh surname floor.** The six thinnest Sikh surnames (`klair`, `khangura`, `jawanda`, `aujla`, `purewal`, `sanghera`; 30–85 people each) were then removed in favour of the recovered names. Final pooled Sikh surnames: 61, with the floor raised from 30 to 106 people (`nagra`). Reaching 100 would need new labelled data or manual research in Punjabi clan-name sources.

## 12. Regional-concentration gate for surnames

**Decision.** A surname enters region X's cell only if at least 15% of its national bearers live in X (`REGION_CONCENTRATION_MIN = 0.15` in `src/expand_corpus.py`). This does not apply to the pooled Sikh cell.

**Why.** The upper-caste marker list applies to every region, so pan-Indian surnames such as Sharma, Gupta and Tiwari were filling Hindu South slots on a diaspora tail (0–3% real presence in the South). The threshold is loose on purpose: a genuinely bi-regional name like Mishra (North 45%, East 48%) stays in both.

## 13. QA round 5: distinctiveness pass on the hand list

**Rule.** A name earns a place only if it signals its community distinctively, not merely because it is common.

- **Christian female names removed:** Preethi, Bindu, Seema, Beena, Sonia, Reena. These are pan-Indian names; the classifier calls most of them Hindu at 71–99%.
- **Christian North shrunk.** Lal, Chand, Prakash, Chandra, Sagar, Anand, Bhatia, Barkat and Khokhar are generic North Indian surnames. Many North Indian Christians kept their pre-conversion surnames, so the only distinctive signals left are Masih, Massey and Isaac. This is the weakest cell in the bank and is kept deliberately small (3 surnames).
- **Duplicates and collisions.** "Ahmed" removed as a duplicate spelling of "Ahmad" (2.37M vs 103k bearers). "Samuel" removed as a surname because it is also a Christian male first name. "Choudhury" removed from Muslim entirely: it is widely used by Hindu and Muslim Bengalis alike, and the classifier calls it Hindu at 98.9%.
- **Hindu South and Hindu West rebuilt** from distinctively regional surnames, each checked for real regional concentration and classifier agreement. Mane, Salunkhe and Shirke were kept despite softer classifier scores (55–76% Hindu) because they are unambiguous Maratha clan names, 92–100% West.

## 14. Region and marker-list reassignments

- **Bihar moved from East to North.** Bihari Hindi-belt surnames (Yadav, Singh, Sharma) were leaking into the Bengali-dominated East cells. Jharkhand stays East, since its Chhotanagpur tribal Christian surnames are culturally East.
- **Pan-Indian markers pinned to regions.** Patel, Joshi and Desai are pinned to West only (41%, 55% and 82% West). Mehta is pinned to North and West (54% North). Chaudhary, at 91% North after the Bihar change, is filed Hindu North.
- **Shared Bengali title surnames moved from Muslim East to Hindu East:** Mondal, Pramanik, Munshi, Sardar, Talukdar, Bhuiyan, Sarkar and Halder. The classifier calls them Hindu at 82–98%, so they do not work as Muslim markers.
- **Pasha dropped:** zero records under that exact spelling in the electoral rolls.
- **Elias and Yohanan moved from Christian North to Christian South:** 52–73% South in the data.
