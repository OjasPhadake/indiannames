# Sources

Every external paper, dataset and tool the name bank draws on, what was taken from each, and where it is used. How the data was pulled (URLs, versions, outages) is in [`PROVENANCE.md`](PROVENANCE.md); why choices were made is in [`DECISIONS.md`](DECISIONS.md).

## Data

**Sood, G. & Dhingra, A. (2023). *Instate: Predicting the State of Residence From Last Name.* arXiv:2303.06823.**
The underlying population: about 438 million records from the 2017 Indian electoral rolls. Every count in this repository traces back to this corpus. Surname counts come from the `instate` table (`instate_unique_ln_state_prop_v2.parquet`, 1,915,898 surnames × 34 states/UTs; MIT licence) and first-name counts from `naampy` (v2, first names with at least 100 occurrences). Used in `src/phase1_frequency_base.py`.

**Chaturvedi, R. & Chaturvedi, S. (2023). *It's All in the Name: A Character Based Approach to Infer Religion.* arXiv:2010.14479.**
The multiclass religion classifier (Hindu, Muslim, Christian, Sikh, Jain, Buddhist), loaded from the paper's official CC0 replication package on Harvard Dataverse (DOI `10.7910/DVN/JOEVPN`). Used only as an independent cross-check, never to assign a label (`DECISIONS.md` #4). Used in `src/chaturvedi_classify.py` and as the subject of the experiments in `src/experiments/`.

## Method

**Thorat, S. & Attewell, P. (2007). *The Legacy of Social Exclusion: A Correspondence Study of Job Discrimination in India.* Economic and Political Weekly, 42(41).**
The name-swap correspondence design (4,808 applications with upper-caste Hindu, Dalit or Muslim names), and the upper-caste Hindu baseline behind holding caste constant (`DECISIONS.md` #2). Their name list was not available and was not copied.

**Banerjee, A., Bertrand, M., Datta, S. & Mullainathan, S. (2009). *Labor Market Discrimination in Delhi: Evidence from a Field Experiment.* Journal of Comparative Economics, 37(1).**
The same design with named caste-marker surnames; motivates controlling caste within the Hindu cell (`DECISIONS.md` #2).

**Saerens, M., Latinne, P. & Decaestecker, C. (2002). *Adjusting the Outputs of a Classifier to New a Priori Probabilities.* Neural Computation, 14(1).**
The prior-correction method tested and rejected in `src/experiments/prior_correct.py` (`DECISIONS.md` #6).

## Related work

**Rao, P. S. B., Nagarajan Venkatesan, L., Cherubini, M. & Jayagopi, D. B. (2025). *Invisible Filters: Cultural Bias in Hiring Evaluations Using Large Language Models.* Proceedings of AIES, 8(3), 2164–2176. doi:10.1609/aies.v8i3.36703.**
A name-substitution audit (gender, caste, region) of LLM scoring of Indian interview transcripts; the closest prior use of Indian names for this purpose.

**Susewind, R. (2015). *What's in a Name? Probabilistic Inference of Religious Community from South Asian Names.* Field Methods, 27(4).**
Considered and not used: dictionary matching cannot classify names or spellings missing from its master list.

**Vahini, K. et al. (2022). *Decoding Demographic un-fairness from Indian Names.* arXiv:2209.03089.**
Not used: covers gender and caste but not religion, and releases code but not data. Its code-not-raw-data release posture is the precedent for this repository's.

## Hand-curated content (not from any source)

- **Marker lists** (`data/mappings/*_markers.csv`, `hindu_upper_caste_surnames.csv`, `sikh_surname_candidates.csv`): typed by hand from general knowledge of Indian name–community associations, following the method of the correspondence studies above but not their lists.
- **The author's hand list** (`data/mappings/author_hand_list.py`): a second hand-typed list of about 40–90 names per cell, used as a candidate source for the expanded bank (`DECISIONS.md` #5). `author_hand_list_v0.py` is the untouched original, kept as the baseline for `docs/reports/NAME_AUDIT.md`.

Names from either list enter the bank only if real electoral-roll frequency supports them.

## Checked and not used

| Source | Why not |
|---|---|
| Internet Archive "India Names Dataset" (2015) | Described as all-India, but only ever contained Andhra Pradesh |
| `census.name` Indian Name Database | Paid, mixes government data with scraped social-media profiles, no regional breakdown |
| Kaggle Indian-name datasets | No regional breakdown or documented sourcing; possibly re-derived from `naampy`/`instate` |
| `RochanaChaturvedi/it-is-all-in-the-name` (GitHub) | No usable trained weights; the Dataverse package is used instead |
| `pranaam` (Muslim/non-Muslim classifier) | Released package could not load its current weights |
| `gojiberries/naampy` bulk file (Hugging Face) | National totals only, no state column |
| SVM variant of the Chaturvedi classifier | Less accurate in spot checks and gives margins, not probabilities |
