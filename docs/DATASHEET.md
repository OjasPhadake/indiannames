# Datasheet

Following the structure of *Datasheets for Datasets* (Gebru et al., 2021).

## Motivation

**Purpose.** Counterfactual audits change only a person's name and measure how an automated system's output moves. That design is only as valid as its names: a "Muslim" or "Sikh" name chosen because it *sounds* right risks measuring the system's response to a caricature, or to popularity, region or class that happens to travel with the name. This dataset provides Indian names whose religion, gender and region signals are each checked against how real people actually carry them.

**Creator.** Ojas Phadake, IIT Madras. No external funding.

## Composition

| File | Rows | What a row is |
|---|---|---|
| `data/name_bank/name_bank.csv` | 241 | A first name or surname in the **primary bank**: about 25 per cell, strict gates |
| `data/name_bank/name_bank_expanded.csv` | 681 | A first name or surname in the **expanded bank**: up to 50 first names per religion and gender, 25 surnames per religion and region, 100 pooled Sikh surnames |
| `data/name_bank/name_bank_expanded_dict.py` | | The expanded bank as importable Python dicts (`FIRST_NAME_BANK`, `REGION_SURNAME_MAP`) |

**Fields (expanded bank).** `name` (lower case), `type` (`first`/`last`), `gender` (`F`/`M`, first names only), `religion` (Hindu, Muslim, Christian, Sikh), `region` (North/East/South/West for surnames; `ALL` for first names and pooled Sikh surnames), `n` (number of people carrying the name in the 2017 electoral rolls, within the region where one applies), `sources` (which hand list backs it: `marker_list`, `author_list`, or both), `clf_predicted_religion` and `clf_max_prob` (an independent classifier's opinion, for cross-checking only), `human_validated` (always `False`).

**Fields (primary bank).** As above, plus `study` (`primary_religion_gender` or `hindu_region_substudy`), `source`, `clf_scores` and `clf_agrees` in place of the expanded bank's classifier columns.

**What is not in it.** No individual records, no linkage between a first name and a surname as worn by any real person, and no caste labels. Counts are aggregates over hundreds of millions of records.

**Known gaps.**
- Christian North surnames: 3 (Masih, Massey, Isaac). Many North Indian Christians kept pre-conversion surnames, so few surnames signal the community.
- Sikh female first names: 21 of 50. Most common Sikh given names are genuinely unisex and fall in the excluded 40–60% band.
- Muslim West surnames: 18 of 25.
- The first-name source has no records for West Bengal, Tamil Nadu or Telangana.

## Collection and labelling

- **Frequencies** come from the 2017 Indian electoral rolls via `instate` (surnames by state) and `naampy` (first names by state and gender); see [`PROVENANCE.md`](PROVENANCE.md).
- **Religion is not recorded in the rolls.** Labels come from hand-curated marker lists, cross-checked against the Chaturvedi & Chaturvedi classifier. Where the two disagree, the case was reviewed by hand; the classifier never adds a name.
- **Gender** is the real female share of a first name's bearers: ≥95% one gender in the primary bank, ≥60% in the expanded bank. Names in the 40–60% band are excluded.
- **Region** is the state where a surname's bearers live, folded into four regions; a surname enters a region only if at least 15% of its bearers live there.
- Every decision and correction is in [`DECISIONS.md`](DECISIONS.md).

## Intended use

**In scope.** Measuring whether automated systems (rankers, classifiers, language models) treat otherwise identical inputs differently by the religion, gender or region a name signals; teaching and reproducing such audits.

**Out of scope.**
- Inferring the religion, caste, gender or origin of a real person from their name. A name is evidence about a population, not about an individual; this bank must not be used to classify, profile or target people.
- Generating synthetic identities for any purpose other than controlled measurement.
- Treating the four religions, two genders or four regions as a complete description of anyone. They are reductive categories, used adversarially to surface system behaviour.

## Limitations and risks

- **Caste is held constant**, not varied: the Hindu surname baseline is upper-caste (`DECISIONS.md` #2). Results on this bank say nothing about caste discrimination.
- **One name carries several signals.** An Indian name typically signals religion, region and often caste together, so an effect measured with it cannot always be attributed to one axis.
- **Labels are not human-validated** (`DECISIONS.md` #3). The classifier columns show where a second opinion disagrees.
- **Single snapshot.** Counts reflect the 2017 rolls; name popularity shifts over time.
- **Absolute counts differ by religion by design.** Minority communities' most common names have smaller counts than equivalent Hindu names; no flat popularity floor is applied (`DECISIONS.md` #10). Audits should measure and balance familiarity themselves.

## Distribution and maintenance

Code is released under the MIT licence and the data under CC BY 4.0 ([`LICENSE`](../LICENSE)). Upstream sources keep their own licences (`instate` and `naampy`: MIT; classifier replication package: CC0). The banks are regenerated with `make all`; `make test` checks the invariants listed in `tests/test_name_bank.py`. Corrections are welcome as issues.
