# Data provenance

Exactly where each input comes from, how it is fetched, and the traps found on the way. Raw downloads live in `data/raw/` and the full frequency tables in `data/processed/freq_*.csv`; both are git-ignored because of their size and are rebuilt by `make frequencies`.

## Surnames → `data/processed/freq_surnames.csv`

- **Source:** `instate_unique_ln_state_prop_v2.parquet` (1,915,898 surnames × 34 states/UTs; each column is a surname's share of its `total_n` in that state), from the 2017 electoral rolls (Sood & Dhingra, 2023).
- **URL:** `https://huggingface.co/gojiberries/instate/resolve/main/instate_unique_ln_state_prop_v2.parquet`, the maintainers' pinned distribution point.
- **Why not `pip install instate`:** the PyPI release (0.1.7) hard-codes a GitHub URL that has returned 404 since the project's v3.0.0 rewrite. The table was first taken from the `v2.0.0` git tag and later switched to the Hugging Face copy after confirming the two are identical (shape 1,915,898 × 36, `total_n` sum 699,893,539, values identical in every row checked).
- **Memory:** melting 1.9M surnames × 34 states to long form needs more than 8 GB, so states are summed into the four regions while the table is still wide.

## First names → `data/processed/freq_firstnames.csv`

- **Source:** `naampy` v2 (first names with at least 100 occurrences; columns `state, birth_year, first_name, n_female, n_male, n_third_gender`), downloaded at run time from Harvard Dataverse (`10.7910/DVN/ZXMVTJ`) by `naampy.in_rolls_fn.InRollsFnData.load_naampy_data()`.
- **Outage:** Dataverse returned HTTP 504 on every endpoint on 2026-09-05 and recovered on 2026-09-06. `phase1_frequency_base.py` handles the failure by writing the surname table and skipping first names, rather than inventing placeholder data.
- **State aliases:** `naampy` uses short or misspelt state names (`up`, `mp`, `jk`, `andhra`, `maharastra`, and others). Ten states were silently missing from the region totals until aliases were added to `data/mappings/state_region_mapping.csv`.
- **Coverage gap:** `naampy` v2 has no records for West Bengal, Tamil Nadu or Telangana, so first-name totals for the East and South undercount relative to surnames.
- **Transliteration:** Punjab records keep Gurmukhi's implicit vowels (`harpreet` → `harapreeth`, `kuldeep` → `kuladeep`). Sikh first-name markers are matched against these real spellings; `sikh_firstname_markers.csv` records the standard spelling beside each.
- **Memory:** the 23.8M-row file is aggregated in chunks of 2M rows.

## Religion classifier → `data/processed/chaturvedi_predictions.csv`

- **Source:** Chaturvedi & Chaturvedi's replication package, Harvard Dataverse DOI `10.7910/DVN/JOEVPN`, file `its_all_in_the_name.zip` (1.4 GB, CC0). Files used: `model_multiclass_lr_concat_False.sav`, `vectorizer_multiclass_lr_concat_False.sav` and `non_neural_label_encoding_multiclass.pkl`, cached in `~/.chaturvedi/models/` (not committed).
- **Version trap:** the pickles were made with scikit-learn 1.0.2 (LR) and 0.22.2.post1 (SVM). Under a modern scikit-learn they load without error but predict "Hindu" for almost everything. Run `src/chaturvedi_classify.py` in its own environment:

```bash
python3.8 -m venv .venv-chaturvedi-lr
source .venv-chaturvedi-lr/bin/activate
pip install numpy==1.21.6 scipy==1.7.3 scikit-learn==1.0.2 pandas
```

- **Training balance:** 84.5% Hindu, 9.1% Muslim, 3.2% Sikh, 2.45% Christian (saved in `data/mappings/chaturvedi_train_class_prior.csv`; the package's name fields are anonymised, so held-out accuracy on real names cannot be checked).
- **Known weaknesses**, reproduced in the correct environment: `fernandes` → Hindu; `ayesha` is a coin flip between Muslim and Christian (0.509); most Sikh given names → Hindu because of the transliteration above; several Muslim names → Sikh (`DECISIONS.md` #4, #6).
