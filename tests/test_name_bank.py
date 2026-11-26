"""Invariants the released name banks must satisfy.

These run on the committed CSVs only, so they need no network access and none
of the large upstream frequency tables. Each test corresponds to a rule in
docs/DECISIONS.md.
"""
from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
BANK_DIR = ROOT / "data" / "name_bank"
MAPPINGS = ROOT / "data" / "mappings"

RELIGIONS = {"Hindu", "Muslim", "Christian", "Sikh"}
REGIONS = {"North", "East", "South", "West"}
ACCEPTED_CROSS_RELIGION = {("singh", "last")}  # DECISIONS.md #7


@pytest.fixture(scope="module")
def primary() -> pd.DataFrame:
    return pd.read_csv(BANK_DIR / "name_bank.csv")


@pytest.fixture(scope="module")
def expanded() -> pd.DataFrame:
    return pd.read_csv(BANK_DIR / "name_bank_expanded.csv")


# ---------------------------------------------------------------- schema

def test_primary_schema(primary):
    assert list(primary.columns) == [
        "name", "type", "gender", "religion", "region", "study", "n",
        "source", "clf_scores", "clf_agrees", "human_validated",
    ]


def test_expanded_schema(expanded):
    assert list(expanded.columns) == [
        "name", "type", "gender", "religion", "region", "n", "sources",
        "clf_predicted_religion", "clf_max_prob", "human_validated",
    ]


@pytest.mark.parametrize("bank", ["primary", "expanded"])
def test_basic_values(bank, request):
    df = request.getfixturevalue(bank)
    assert df["name"].notna().all() and (df["name"] == df["name"].str.lower()).all()
    assert set(df["type"]) == {"first", "last"}
    assert set(df["religion"]) == RELIGIONS
    assert set(df["region"]) <= REGIONS | {"ALL"}
    assert (df["n"] > 0).all()
    assert not df.duplicated(["name", "type", "religion", "region", "gender"]).any()
    # No row is claimed as human-validated (DECISIONS.md #3).
    assert not df["human_validated"].any()


@pytest.mark.parametrize("bank", ["primary", "expanded"])
def test_gender_only_on_first_names(bank, request):
    df = request.getfixturevalue(bank)
    first, last = df[df.type == "first"], df[df.type == "last"]
    assert set(first["gender"]) <= {"F", "M"}
    # Singh (M) and Kaur (F) are gendered Sikh surnames; every other surname is ungendered.
    gendered = last[last["gender"].notna()]
    assert set(zip(gendered.name, gendered.gender)) <= {("singh", "M"), ("kaur", "F")}


# ---------------------------------------------------------------- design rules

@pytest.mark.parametrize("bank", ["primary", "expanded"])
def test_one_religion_per_name(bank, request):
    """A name claimed by two religions cannot mark either (DECISIONS.md #9)."""
    df = request.getfixturevalue(bank)
    n_religions = df.groupby(["name", "type"])["religion"].nunique()
    conflicts = set(n_religions[n_religions > 1].index) - ACCEPTED_CROSS_RELIGION
    assert not conflicts, f"names claimed by more than one religion: {sorted(conflicts)}"


def test_first_name_has_one_gender(expanded):
    first = expanded[expanded.type == "first"]
    n_genders = first.groupby(["name", "religion"])["gender"].nunique()
    assert (n_genders == 1).all(), n_genders[n_genders > 1]


def test_expanded_frequency_floor(expanded):
    """Every name in the expanded bank is carried by at least 30 real people (DECISIONS.md #5)."""
    assert expanded["n"].min() >= 30


def test_expanded_cell_targets(expanded):
    """Cells never exceed their targets: 50 per gender, 25 per region, 100 pooled Sikh surnames."""
    first = expanded[expanded.type == "first"].groupby(["religion", "gender"]).size()
    assert first.max() <= 50
    last = expanded[expanded.type == "last"]
    assert last[last.religion != "Sikh"].groupby(["religion", "region"]).size().max() <= 25
    assert (last.religion == "Sikh").sum() <= 100


def test_sikh_surnames_pooled_others_regional(expanded):
    last = expanded[expanded.type == "last"]
    assert set(last[last.religion == "Sikh"]["region"]) == {"ALL"}
    assert set(last[last.religion != "Sikh"]["region"]) <= REGIONS


def test_sikh_surname_floor(expanded):
    """Thin Sikh surnames were replaced; the pooled floor is above 100 people (DECISIONS.md #11)."""
    sikh = expanded[(expanded.type == "last") & (expanded.religion == "Sikh")]
    assert sikh["n"].min() > 100


def test_no_classifier_only_names(expanded):
    """Every name is backed by a hand list; the classifier never adds names (DECISIONS.md #5, #6)."""
    tags = expanded["sources"].str.split(";").explode()
    assert set(tags) <= {"author_list", "marker_list"}
    assert expanded["sources"].notna().all()


def test_classifier_columns_are_probabilities(expanded, primary):
    assert expanded["clf_max_prob"].dropna().between(0, 1).all()
    assert primary["clf_scores"].dropna().between(0, 1).all()


def test_removed_names_stay_removed(expanded):
    """Spot checks on decisions that removed or moved a name."""
    def has(name, religion, typ):
        return ((expanded.name == name) & (expanded.religion == religion) & (expanded.type == typ)).any()

    assert not has("anita", "Christian", "first")      # #9
    assert not has("patel", "Muslim", "last")           # #9
    assert not has("momin", "Christian", "last")        # #10
    assert not has("pasha", "Muslim", "last")           # #14
    assert not has("sharma", "Hindu", "last") or not (
        (expanded.name == "sharma") & (expanded.region == "South")).any()  # #12
    assert has("sana", "Muslim", "first") and expanded[
        (expanded.name == "sana") & (expanded.type == "first")]["gender"].eq("M").all()  # #5, #7


# ---------------------------------------------------------------- generated files stay in sync

def _load_dict_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.FIRST_NAME_BANK, module.REGION_SURNAME_MAP


def test_dict_export_matches_csv(expanded):
    first_bank, surname_map = _load_dict_module(BANK_DIR / "name_bank_expanded_dict.py")
    first = expanded[expanded.type == "first"]
    for (religion, gender), group in first.groupby(["religion", "gender"]):
        key = f"{religion}_{'Female' if gender == 'F' else 'Male'}"
        assert {n.lower() for n in first_bank[key]} == set(group["name"]), key
    last = expanded[expanded.type == "last"]
    for (religion, region), group in last.groupby(["religion", "region"]):
        key = religion if region == "ALL" else f"{religion}_{region}"
        assert {n.lower() for n in surname_map[key]} == set(group["name"]), key


def test_reference_table_row_count(expanded):
    table = (ROOT / "docs" / "reports" / "FINAL_NAME_BANK.md").read_text()
    assert f"{len(expanded)} rows" in table or str(len(expanded)) in table


@pytest.mark.parametrize("fname", ["author_hand_list.py", "author_hand_list_v0.py"])
def test_hand_lists_parse(fname):
    tree = ast.parse((MAPPINGS / fname).read_text())
    names = {t.id for node in tree.body if isinstance(node, ast.Assign) for t in node.targets}
    assert {"FIRST_NAME_BANK", "REGION_SURNAME_MAP"} <= names


def test_region_mapping_complete():
    mapping = pd.read_csv(MAPPINGS / "state_region_mapping.csv")
    assert set(mapping["region"]) == REGIONS
    assert not mapping["state"].duplicated().any()
    assert mapping.loc[mapping.state == "Bihar", "region"].item() == "North"  # #14
