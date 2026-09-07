"""
Generates NAME_AUDIT.md -- a name-by-name, real-data-grounded verdict for
every entry in Ojas's ORIGINAL hand-typed list
(data/mappings/user_provided_names_original_v0.py, the pre-QA snapshot),
explaining exactly why each name is present, moved, or absent from the
final data/processed/name_bank_expanded.csv.

Method, not opinion: for every name this script (a) computes its real
national/regional frequency and gender split from the same canonicalized
frequency tables src/expand_corpus.py itself ranks against, (b) recomputes
that name's exact rank within its real candidate pool (by re-running
expand_corpus.py's own selection functions with the target cutoff removed,
so every name gets a rank even past the actual cutoff), and (c) searches
DECISIONS.md for any sentence mentioning the name, quoting it verbatim
when a specific documented decision exists (e.g. a confirmed QA fix)
rather than re-deriving that reasoning from scratch.

Run: python src/generate_name_audit.py
"""
from __future__ import annotations

import ast
import os
import re
import sys

import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "src"))
import expand_corpus as ec  # noqa: E402

MAPPINGS_DIR = os.path.join(REPO_ROOT, "data", "mappings")
PROCESSED_DIR = os.path.join(REPO_ROOT, "data", "processed")
OUT_PATH = os.path.join(REPO_ROOT, "NAME_AUDIT.md")
DECISIONS_PATH = os.path.join(REPO_ROOT, "DECISIONS.md")

BIG_TARGET = 10_000_000  # effectively "no cutoff", so every candidate gets a rank


def load_dict_module(path: str) -> tuple[dict, dict]:
    with open(path) as f:
        tree = ast.parse(f.read())
    ns: dict = {}
    exec(compile(tree, path, "exec"), ns)
    return ns["FIRST_NAME_BANK"], ns["REGION_SURNAME_MAP"]


def excerpt_around_match(text: str, match: re.Match, window: int = 160) -> str:
    """A window of `text` centered on `match`, word-boundary-trimmed, with
    ellipses marking where content was cut on either side."""
    start = max(0, match.start() - window)
    end = min(len(text), match.end() + window)
    if start > 0:
        start = text.find(" ", start) + 1 or start
    if end < len(text):
        last_space = text.rfind(" ", 0, end)
        if last_space > match.end():
            end = last_space
    excerpt = text[start:end].strip()
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""
    return f"{prefix}{excerpt}{suffix}"


def decisions_mentions(name: str, decisions_text: str, max_lines: int = 2) -> list[str]:
    """Lines in DECISIONS.md that mention `name` as a whole word, case-insensitive,
    excerpted around the actual match (not just the start of a long line)."""
    pattern = re.compile(r"\b" + re.escape(name) + r"\b", re.IGNORECASE)
    hits = []
    for line in decisions_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = pattern.search(stripped)
        if m:
            hits.append(excerpt_around_match(stripped, m))
        if len(hits) >= max_lines:
            break
    return hits


def main() -> None:
    orig_fn, orig_sn = load_dict_module(os.path.join(MAPPINGS_DIR, "user_provided_names_original_v0.py"))
    current_fn, current_sn = load_dict_module(os.path.join(MAPPINGS_DIR, "user_provided_names_raw.py"))

    with open(DECISIONS_PATH) as f:
        decisions_text = f.read()

    final = pd.read_csv(os.path.join(PROCESSED_DIR, "name_bank_expanded.csv"))
    final["name"] = final["name"].str.lower()

    user_fn, user_sn = ec.load_user_lists()
    our_fn, our_sn = ec.load_our_marker_lists()
    protected = set()
    for d in (user_sn, our_sn):
        for names in d.values():
            protected |= names
    fn_freq, sn_freq = ec.load_freq_tables(protected_surnames=protected)
    clf = ec.load_combined_clf()

    # --- Full (uncapped) rankings for every first-name cell -----------------
    fn_full_rank: dict[tuple[str, str], pd.DataFrame] = {}
    orig_target_fn = ec.TARGET_FIRSTNAME_PER_GENDER
    ec.TARGET_FIRSTNAME_PER_GENDER = BIG_TARGET
    try:
        for religion in ["Muslim", "Hindu", "Christian", "Sikh"]:
            for gender in ["F", "M"]:
                df = ec.select_firstnames(religion, gender, user_fn, our_fn, fn_freq, clf)
                df = df.sort_values("n", ascending=False).reset_index(drop=True)
                df["rank"] = df.index + 1
                fn_full_rank[(religion, gender)] = df
    finally:
        ec.TARGET_FIRSTNAME_PER_GENDER = orig_target_fn

    # --- Full (uncapped) rankings for every surname cell --------------------
    sn_full_rank: dict[tuple[str, str], pd.DataFrame] = {}
    for religion in ["Muslim", "Hindu", "Christian"]:
        for region in ec.REGIONS:
            hand_names = set()
            for key, names in user_sn.items():
                if key == (religion, region):
                    hand_names |= names
            for key, names in our_sn.items():
                if key[0] == religion and key[1] in (region, "ALL"):
                    hand_names |= names
            df = ec.select_surnames_region(religion, region, hand_names, sn_freq, clf, BIG_TARGET, user_sn, our_sn)
            df = df.sort_values("n", ascending=False).reset_index(drop=True)
            df["rank"] = df.index + 1
            sn_full_rank[(religion, region)] = df

    hand_names = set()
    for key, names in user_sn.items():
        if key[0] == "Sikh":
            hand_names |= names
    for key, names in our_sn.items():
        if key[0] == "Sikh":
            hand_names |= names
    df = ec.select_surnames_region("Sikh", "ALL", hand_names, sn_freq, clf, BIG_TARGET, user_sn, our_sn)
    df = df.sort_values("n", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    sn_full_rank[("Sikh", "ALL")] = df

    fn_national = fn_freq.groupby("first_name").agg(
        n_total=("n_total", "sum"), n_female=("n_female", "sum"), n_male=("n_male", "sum")
    )
    fn_national["prop_female"] = fn_national["n_female"] / fn_national["n_total"]

    TARGET_FN = orig_target_fn
    TARGET_SN = ec.TARGET_SURNAME_PER_REGION
    TARGET_SIKH_SN = ec.TARGET_SIKH_SURNAME_POOLED

    # ------------------------------------------------------------------ report
    lines = []
    lines.append("# Name-by-Name Audit: Original List vs. Final Corpus\n")
    lines.append(
        "Every name Ojas originally hand-typed "
        "(`data/mappings/user_provided_names_original_v0.py`, the pre-QA snapshot), checked one by one "
        "against real 2017 electoral-roll data and the final `data/processed/name_bank_expanded.csv`. "
        "Generated by `src/generate_name_audit.py` -- rerun it after any pipeline change to keep this current.\n"
    )
    lines.append(
        "**How to read a verdict:**\n\n"
        "- **Included** -- the name is in the final corpus, in the religion/gender/region shown.\n"
        "- **Included (moved)** -- in the final corpus, but under a different religion, gender, or region than originally typed; the real data or documented decision behind the move is quoted.\n"
        "- **Excluded -- outranked** -- the name is a real, still-current candidate (clears every gate), but real frequency data ranks it below the cutoff for its cell; its exact rank and the cutoff are given.\n"
        "- **Excluded -- below floor** -- real national count is under 30, this project's noise floor.\n"
        "- **Excluded -- ambiguous gender** -- real gender split falls in the 40-60% band, excluded rather than forced into a bucket.\n"
        "- **Excluded -- removed during QA** -- no longer a candidate at all in the current source list; the specific reason is quoted from `DECISIONS.md` where one is on record.\n"
        "- **Excluded -- not found in electoral-roll data** -- this exact spelling has zero real records in the source frequency tables.\n"
    )
    lines.append("---\n")

    summary_rows = []

    def render_firstname_section(section: str, religion: str, gender: str, names: list[str]):
        lines.append(f"## {section}\n")
        lines.append("| Name | Verdict | Real data | Explanation |")
        lines.append("|---|---|---|---|")
        n_included, n_excluded = 0, 0
        for raw_name in names:
            name = raw_name.lower()
            nat = fn_national.loc[name] if name in fn_national.index else None
            real_str = (
                f"n={int(nat['n_total']):,}, {nat['prop_female']:.0%} female"
                if nat is not None else "not in frequency table"
            )

            final_hit = final[(final.name == name) & (final.type == "first")]
            cited = decisions_mentions(raw_name, decisions_text)
            cite_str = f" *(DECISIONS.md: \"{cited[0]}\")*" if cited else ""

            if len(final_hit) and religion in final_hit["religion"].values:
                row = final_hit[final_hit.religion == religion].iloc[0]
                if row["gender"] == gender:
                    verdict = "**Included**"
                    expl = f"Matches original placement.{cite_str}"
                    n_included += 1
                else:
                    verdict = "**Included (moved)**"
                    expl = f"Real data is {nat['prop_female']:.0%} female -- placed as {row['gender']}, not {gender} as originally typed.{cite_str}"
                    n_included += 1
            elif len(final_hit):
                other_rel = final_hit.iloc[0]["religion"]
                verdict = "**Included (moved)**"
                expl = f"Not included under {religion}; appears instead under {other_rel} in the final corpus.{cite_str or ' Real regional/frequency data or an explicit cross-religion-conflict decision favored that side -- see DECISIONS.md.'}"
                n_included += 1
            else:
                n_excluded += 1
                if nat is None:
                    verdict = "Excluded -- not found in electoral-roll data"
                    expl = f"No real record under this exact spelling in the source frequency tables.{cite_str}"
                elif nat["n_total"] < ec.FREQ_FLOOR:
                    verdict = "Excluded -- below floor"
                    expl = f"Real national count is {int(nat['n_total'])}, below this project's {ec.FREQ_FLOOR}-person floor.{cite_str}"
                elif ec.GENDER_LOW < nat["prop_female"] < ec.GENDER_HIGH:
                    verdict = "Excluded -- ambiguous gender"
                    expl = f"Real gender split is {nat['prop_female']:.0%} female -- inside the 40-60% ambiguous band, excluded rather than forced into a bucket.{cite_str}"
                else:
                    pool = fn_full_rank.get((religion, gender))
                    match = pool[pool["name"] == name] if pool is not None else pd.DataFrame()
                    if len(match):
                        rank = int(match.iloc[0]["rank"])
                        pool_size = len(pool)
                        verdict = "Excluded -- outranked"
                        expl = (
                            f"Still a real candidate (clears the floor, gender matches) -- ranked #{rank} of "
                            f"{pool_size} real {religion} {gender} candidates, outside the top {TARGET_FN} cutoff.{cite_str}"
                        )
                    else:
                        verdict = "Excluded -- removed during QA"
                        expl = (
                            f"No longer a candidate for {religion} {gender} in the current source list."
                            + (cite_str if cite_str else " Reason not individually on record in DECISIONS.md; see the round covering this category.")
                        )
            lines.append(f"| {raw_name} | {verdict} | {real_str} | {expl} |")
        lines.append("")
        summary_rows.append((section, len(names), n_included, n_excluded))

    for section, (religion, gender) in [
        ("Hindu — Female first names", ("Hindu", "F")),
        ("Hindu — Male first names", ("Hindu", "M")),
        ("Muslim — Female first names", ("Muslim", "F")),
        ("Muslim — Male first names", ("Muslim", "M")),
        ("Sikh — Female first names", ("Sikh", "F")),
        ("Sikh — Male first names", ("Sikh", "M")),
        ("Christian — Female first names", ("Christian", "F")),
        ("Christian — Male first names", ("Christian", "M")),
    ]:
        key = {"Hindu — Female first names": "Hindu_Female", "Hindu — Male first names": "Hindu_Male",
               "Muslim — Female first names": "Muslim_Female", "Muslim — Male first names": "Muslim_Male",
               "Sikh — Female first names": "Sikh_Female", "Sikh — Male first names": "Sikh_Male",
               "Christian — Female first names": "Christian_Female", "Christian — Male first names": "Christian_Male"}[section]
        render_firstname_section(section, religion, gender, orig_fn[key])

    def render_surname_section(section: str, religion: str, region: str, names: list[str], target: int, pooled: bool):
        lines.append(f"## {section}\n")
        lines.append("| Name | Verdict | Real data | Explanation |")
        lines.append("|---|---|---|---|")
        n_included, n_excluded = 0, 0
        national_totals = sn_freq.groupby("surname")["n_total"].sum()
        for raw_name in names:
            name = raw_name.lower().replace("'", "")
            if pooled:
                real_str = f"n={int(national_totals.get(name, 0)):,} (national)" if name in national_totals.index else "not in frequency table"
            else:
                region_row = sn_freq[(sn_freq.surname == name) & (sn_freq.region == region)]
                real_str = f"n={int(region_row['n_total'].iloc[0]):,} in {region}" if len(region_row) else (
                    f"n={int(national_totals.get(name, 0)):,} nationally, 0 in {region}" if name in national_totals.index else "not in frequency table"
                )

            final_hit = final[(final.name == name) & (final.type == "last")]
            cited = decisions_mentions(raw_name, decisions_text)
            cite_str = f" *(DECISIONS.md: \"{cited[0]}\")*" if cited else ""

            in_target_cell = final_hit[(final_hit.religion == religion) & (final_hit.region == region)] if not pooled else final_hit[final_hit.religion == religion]

            if len(in_target_cell):
                verdict = "**Included**"
                expl = f"Matches original placement.{cite_str}"
                n_included += 1
            elif len(final_hit):
                other = final_hit.iloc[0]
                verdict = "**Included (moved)**"
                expl = f"Not included under {religion}/{region}; appears instead under {other['religion']}/{other['region']} in the final corpus.{cite_str or ' See DECISIONS.md for the region/religion reassignment rounds.'}"
                n_included += 1
            else:
                n_excluded += 1
                pool_key = ("Sikh", "ALL") if pooled else (religion, region)
                pool = sn_full_rank.get(pool_key)
                match = pool[pool["name"] == name] if pool is not None else pd.DataFrame()
                if match.empty and name not in national_totals.index:
                    verdict = "Excluded -- not found in electoral-roll data"
                    expl = f"No real record under this exact spelling in the source frequency tables.{cite_str}"
                elif not match.empty:
                    rank = int(match.iloc[0]["rank"])
                    pool_size = len(pool)
                    real_n = match.iloc[0]["n"]
                    if real_n < ec.FREQ_FLOOR:
                        verdict = "Excluded -- below floor"
                        expl = f"Real count is {int(real_n)}, below this project's {ec.FREQ_FLOOR}-person floor.{cite_str}"
                    else:
                        verdict = "Excluded -- outranked"
                        expl = (
                            f"Still a real candidate -- ranked #{rank} of {pool_size} real candidates for "
                            f"{'pooled Sikh surnames' if pooled else f'{religion}/{region}'}, outside the top {target} cutoff.{cite_str}"
                        )
                else:
                    verdict = "Excluded -- removed during QA"
                    expl = (
                        f"No longer a candidate for {religion}"
                        + ("" if pooled else f"/{region}")
                        + " in the current source list."
                        + (cite_str if cite_str else " Reason not individually on record in DECISIONS.md; see the round covering this category.")
                    )
            lines.append(f"| {raw_name} | {verdict} | {real_str} | {expl} |")
        lines.append("")
        summary_rows.append((section, len(names), n_included, n_excluded))

    region_map_sections = [
        ("Hindu — North surnames", "Hindu", "North", "Hindu_North", False),
        ("Hindu — South surnames", "Hindu", "South", "Hindu_South", False),
        ("Hindu — West surnames", "Hindu", "West", "Hindu_West", False),
        ("Hindu — East surnames", "Hindu", "East", "Hindu_East", False),
        ("Hindu — Northeast surnames (folds into East)", "Hindu", "East", "Hindu_Northeast", False),
        ("Muslim — North surnames", "Muslim", "North", "Muslim_North", False),
        ("Muslim — South surnames", "Muslim", "South", "Muslim_South", False),
        ("Muslim — West surnames", "Muslim", "West", "Muslim_West", False),
        ("Muslim — East surnames", "Muslim", "East", "Muslim_East", False),
        ("Muslim — Northeast surnames (folds into East)", "Muslim", "East", "Muslim_Northeast", False),
        ("Sikh surnames (pooled nationally)", "Sikh", "ALL", "Sikh", True),
        ("Christian — South surnames", "Christian", "South", "Christian_South", False),
        ("Christian — West surnames", "Christian", "West", "Christian_West", False),
        ("Christian — North surnames", "Christian", "North", "Christian_North", False),
        ("Christian — East surnames", "Christian", "East", "Christian_East", False),
        ("Christian — Northeast surnames (folds into East)", "Christian", "East", "Christian_Northeast", False),
    ]
    for section, religion, region, orig_key, pooled in region_map_sections:
        target = TARGET_SIKH_SN if pooled else TARGET_SN
        render_surname_section(section, religion, region, orig_sn[orig_key], target, pooled)

    # ------------------------------------------------------------------ summary (prepended)
    summary = ["## Summary\n", "| Category | Original names | Included (as-is or moved) | Excluded |", "|---|---|---|---|"]
    tot_o, tot_i, tot_e = 0, 0, 0
    for section, total, inc, exc in summary_rows:
        summary.append(f"| {section} | {total} | {inc} | {exc} |")
        tot_o += total; tot_i += inc; tot_e += exc
    summary.append(f"| **Total** | **{tot_o}** | **{tot_i}** | **{tot_e}** |")
    summary.append("")

    header, body = lines[:3], lines[3:]
    full = header + summary + ["---\n"] + body

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(full))
    print(f"Wrote {OUT_PATH}: {tot_o} original names, {tot_i} included, {tot_e} excluded")


if __name__ == "__main__":
    main()
