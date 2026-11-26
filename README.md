# A Religion × Gender × Region Name Bank for India

[![checks](https://github.com/OjasPhadake/indiannames/actions/workflows/ci.yml/badge.svg)](https://github.com/OjasPhadake/indiannames/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](LICENSE)

Indian first names and surnames labelled by **religion** (Hindu, Muslim, Christian, Sikh), **gender** and **region**, for counterfactual name-swap audits of automated decision systems. Every name is grounded in how many real people carry it in the **2017 Indian electoral rolls** (about 438 million records), not in what a name sounds like. Every judgement call is recorded in a [decision log](docs/DECISIONS.md).

**Technical report:** [`docs/paper/paper.pdf`](docs/paper/paper.pdf) · **Datasheet:** [`docs/DATASHEET.md`](docs/DATASHEET.md)

## Why

A counterfactual audit holds an application fixed and changes only the name. Its conclusions are only as good as its names. A "Muslim" or "Sikh" name picked by intuition may measure a system's reaction to a caricature, or to popularity, region or class that happens to come with the name. Western name lists do not transfer to India, where one name usually signals religion, region and often caste at once. This repository builds Indian names whose signals are each checked against real data.

## At a glance

![Names per cell, and the real electoral-roll count behind each name](docs/figures/name_bank_overview.png)

| | Primary bank | Expanded bank |
|---|---|---|
| File | [`name_bank.csv`](data/name_bank/name_bank.csv) | [`name_bank_expanded.csv`](data/name_bank/name_bank_expanded.csv) |
| Rows | 241 | 681 |
| Gender purity | ≥95% one gender | ≥60% one gender (40–60% excluded) |
| Frequency floor | 500 people per region (two Christian surnames lower) | 30 people |
| Classifier agreement | 83% (161 of 194) | 53%, expected (see [#5](docs/DECISIONS.md#5-a-second-expanded-bank-with-lower-gates)) |
| Use it for | A small, strictly gated reference set | Audits that need many names per cell (**recommended**) |

The expanded bank is also available as Python dicts in [`name_bank_expanded_dict.py`](data/name_bank/name_bank_expanded_dict.py), and as a browsable table in [`docs/reports/FINAL_NAME_BANK.md`](docs/reports/FINAL_NAME_BANK.md).

## Quick start

```python
import pandas as pd

bank = pd.read_csv("data/name_bank/name_bank_expanded.csv")

# 50 Muslim women's first names and 25 South Indian Christian surnames
first = bank.query("type == 'first' and religion == 'Muslim' and gender == 'F'").name
last = bank.query("type == 'last' and religion == 'Christian' and region == 'South'").name
```

| Column | Meaning |
|---|---|
| `name`, `type` | Lower-case name; `first` or `last` |
| `gender` | `F` / `M` for first names |
| `religion` | Hindu, Muslim, Christian, Sikh |
| `region` | North / East / South / West for surnames; `ALL` for first names and pooled Sikh surnames |
| `n` | People carrying the name in the 2017 electoral rolls (within the region, where one applies) |
| `sources` | Hand list(s) backing the name: `marker_list`, `author_list` or both |
| `clf_predicted_religion`, `clf_max_prob` | An independent classifier's opinion, for cross-checking only |

## How it is built

1. **Frequencies.** Surname counts by state (`instate`) and first-name counts by state and gender (`naampy`) from the 2017 rolls, folded into four regions ([#1](docs/DECISIONS.md#1-state--region-mapping)).
2. **Cleaning.** Relational and honorific artefacts dropped; two deterministic transliteration rules merge spelling variants. Generic edit-distance clustering is avoided because it merges real, distinct names.
3. **Religion labels.** Hand-curated marker lists decide religion, following the correspondence-study literature. The Chaturvedi & Chaturvedi classifier is run on every name as an independent cross-check and never adds a name ([#4](docs/DECISIONS.md#4-hand-curated-markers-label-religion-the-classifier-only-cross-checks)).
4. **Selection.** Within each cell, candidates are ranked by real frequency. Gender purity, a frequency floor and a regional-concentration gate apply ([#5](docs/DECISIONS.md#5-a-second-expanded-bank-with-lower-gates), [#12](docs/DECISIONS.md#12-regional-concentration-gate-for-surnames)).
5. **Quality assurance.** Repeated rounds of checks against real data ([#7–#14](docs/DECISIONS.md#7-qa-round-1-gender-and-region-checks-against-real-data)).

### What the checks found

- **Data over intuition.** "Sana", entered as a woman's name, is 72% male in the rolls (n = 17,009) and is filed accordingly.
- **One religion per name.** Every name claimed by two religions (Anita, Patel, Gill, Kutty, Momin and others) was resolved to one; Singh (Hindu and Sikh) is the single documented exception.
- **A silent pipeline bug.** The spelling-merge step was renaming curated surnames to unrelated, more common words (`mann` → `manna`, `mahil` → `mahila`), dropping 16 real names, including Banerjee and Vyas, without any error. It was found, fixed and quantified ([#11](docs/DECISIONS.md#11-a-silent-pipeline-bug-and-the-sikh-surname-floor)).
- **Negative results kept.** Prior correction and soft scoring, two standard ways to lean more on the classifier, were tested against known errors and rejected; the code is in [`src/experiments/`](src/experiments) ([#6](docs/DECISIONS.md#6-two-classifier-driven-alternatives-tested-and-rejected)).

## Repository layout

```
data/
  name_bank/       the released banks (CSV + Python dict export)
  mappings/        state → region table, hand-curated marker lists, the author's hand list
  processed/       pipeline intermediates (cleaned names, classifier predictions)
  experiments/     outputs of the rejected methods in src/experiments/
  validation/      near-duplicate pairs flagged for review
src/               pipeline: phase1 → phase2 → phase3, expand_corpus, report generators
src/experiments/   prior correction, soft scoring, classifier-only comparison
app/visualizer.py  Streamlit explorer for the expanded bank
tests/             invariants every release must satisfy
docs/              decision log, datasheet, sources, provenance, reports, technical report
```

## Reproducing

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install 'setuptools<81' -r requirements.txt -r requirements-dev.txt

make test        # check the committed banks (no downloads needed)
make figure      # redraw docs/figures/name_bank_overview.png
make all         # full rebuild: download sources, build both banks, regenerate reports
```

The religion classifier must run in its own Python 3.8 environment with scikit-learn 1.0.2. Under a newer scikit-learn its weights load without error but predict "Hindu" for almost everything. Setup and model download are in [`docs/PROVENANCE.md`](docs/PROVENANCE.md#religion-classifier--dataprocessedchaturvedi_predictionscsv); point `make` at it with `CLF_PYTHON=path/to/python`.

To explore the expanded bank interactively: `pip install -r app/requirements.txt && make app`.

## Intended use and limitations

The bank is for **measuring** how automated systems respond to names. It must not be used to infer the religion, caste, gender or origin of a real person, or to classify, profile or target people.

- **Caste is held constant**: the Hindu surname baseline is upper-caste, so results say nothing about caste discrimination ([#2](docs/DECISIONS.md#2-caste-held-constant-in-the-hindu-cell)).
- **Religion is not recorded in the rolls.** Labels come from marker lists and are not human-validated; the classifier columns show where a second opinion disagrees.
- **Some cells are thin by nature**, not by omission: Christian North surnames (3), Sikh female first names (21 of 50).
- **Counts are a single 2017 snapshot**, and minority communities' most common names have smaller absolute counts than Hindu ones. Audits should control for name familiarity themselves.

Full details are in the [datasheet](docs/DATASHEET.md).

## Documentation

| Document | Contents |
|---|---|
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Every design decision and correction, numbered and dated |
| [`docs/DATASHEET.md`](docs/DATASHEET.md) | Composition, collection, intended use, limitations |
| [`docs/CITATIONS.md`](docs/CITATIONS.md) | Every source used, what was taken from it, and sources rejected |
| [`docs/PROVENANCE.md`](docs/PROVENANCE.md) | Exact URLs, versions and pitfalls for each input |
| [`docs/reports/NAME_AUDIT.md`](docs/reports/NAME_AUDIT.md) | Every name in the original hand list and what happened to it |
| [`docs/reports/REVIEW_AUDIT.md`](docs/reports/REVIEW_AUDIT.md) | Region and classifier checks on every entry in the final bank |

## Citation

```bibtex
@misc{phadake2026namebank,
  author = {Phadake, Ojas},
  title  = {A Statistically-Grounded Religion--Gender--Region Name Bank for Counterfactual Auditing in India},
  year   = {2026},
  howpublished = {\url{https://github.com/OjasPhadake/indiannames}}
}
```

Please also cite the upstream data: Sood & Dhingra (2023), *Instate*, arXiv:2303.06823; and Chaturvedi & Chaturvedi (2023), *It's All in the Name*, arXiv:2010.14479.

## Licence

Code: [MIT](LICENSE). Data in `data/name_bank/` and `data/mappings/`: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), subject to the intended-use statement above. Upstream sources keep their own licences (`instate`, `naampy`: MIT; classifier replication package: CC0).
