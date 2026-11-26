# Rebuild the name banks from the 2017 electoral-roll sources.
#
# Two Python environments are needed (see README):
#   PYTHON      the main environment (requirements.txt)
#   CLF_PYTHON  a Python 3.8 environment with scikit-learn 1.0.2 for the religion classifier
PYTHON     ?= python
CLF_PYTHON ?= .venv-chaturvedi-lr/bin/python

.PHONY: all frequencies primary expanded reports figure test lint app clean-raw

all: frequencies primary expanded reports

## Phase 1-2: download the source tables and clean them (needs network; about 1 GB)
frequencies:
	$(PYTHON) src/phase1_frequency_base.py
	$(PYTHON) src/phase2_clean_filter.py

## Phase 3: the primary bank (data/name_bank/name_bank.csv)
primary:
	$(CLF_PYTHON) src/chaturvedi_classify.py
	$(PYTHON) src/phase3_religion_labeling.py

## The expanded bank (data/name_bank/name_bank_expanded.csv)
expanded:
	$(PYTHON) src/expand_corpus.py prepare
	$(CLF_PYTHON) src/chaturvedi_classify.py data/processed/expand_corpus_names_to_classify.txt data/processed/expand_corpus_predictions.csv
	$(PYTHON) src/expand_corpus.py finalize

## Reports in docs/reports/, the dict export and the README figure
reports: figure
	$(PYTHON) src/generate_dict_export.py
	$(PYTHON) src/generate_final_table.py
	$(PYTHON) src/generate_review_audit.py
	$(PYTHON) src/generate_name_audit.py

figure:
	$(PYTHON) src/make_figure.py

test:
	$(PYTHON) -m pytest -q

lint:
	ruff check src app tests

app:
	streamlit run app/visualizer.py

clean-raw:
	rm -rf data/raw data/processed/freq_firstnames.csv data/processed/freq_surnames.csv
