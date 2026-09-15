"""
Interactive local explorer for data/processed/name_bank_expanded.csv.

Every number shown is read straight from that CSV -- this app does no
selection, ranking, or filtering logic of its own beyond what the user
picks in the sidebar. See DECISIONS.md for how the underlying numbers
were produced.

Run: streamlit run app/visualizer.py
"""
from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(REPO_ROOT, "data", "processed", "name_bank_expanded.csv")

RELIGION_COLORS = {
    "Hindu": "#e07a3d",
    "Muslim": "#3d8fe0",
    "Christian": "#5b9c5b",
    "Sikh": "#c9932f",
}

st.set_page_config(page_title="Indian Name Bank Explorer", layout="wide", page_icon="\U0001F1EE\U0001F1F3")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["name_title"] = df["name"].str.title()
    df["gender_display"] = df["gender"].fillna("—")
    df["region_display"] = df["region"].replace({"ALL": "Pooled (national)"})
    df["n_sources"] = df["sources"].fillna("").apply(lambda s: 0 if not s else len(s.split(";")))
    df["clf_agrees"] = df["clf_predicted_religion"] == df["religion"]
    df["has_clf_score"] = df["clf_max_prob"].notna()
    return df


df_all = load_data()

st.title("\U0001F1EE\U0001F1F3 Indian Name Bank Explorer")
st.caption(
    "Every name here is a real 2017 electoral-roll count, ranked and filtered by religion, gender, and region. "
    "See [DECISIONS.md](https://github.com/OjasPhadake/indiannames/blob/main/DECISIONS.md) for the full methodology."
)

with st.expander("What each field means (glossary)"):
    st.markdown(
        "- **Religion** — the assigned label: Hindu, Muslim, Christian, or Sikh. Set by hand-curated marker "
        "lists, not by the classifier.\n"
        "- **Type** — `first` (given name) or `last` (surname).\n"
        "- **Gender** — first names only. F/M from the real gender split in the electoral rolls (≥60% one "
        "gender to be labeled; names in between are excluded as genuinely ambiguous).\n"
        "- **Region** — surnames only. The cultural-origin bucket (North/East/South/West) the surname is "
        "filed under, based on where it's actually concentrated in the real data. Sikh surnames are pooled "
        "nationally instead, since no single Sikh surname dominates one region the way common Hindu surnames do.\n"
        "- **Real count (n)** — the actual number of people with this name in the 2017 electoral rolls. "
        "Not a model score — a real population count.\n"
        "- **Sources** — which hand-curated list(s) back this name: this project's own marker list, a "
        "user-provided list, or both. More sources backing a name is a stronger confidence signal.\n"
        "- **Classifier says / Confidence** — an independent religion-classification model's own guess and "
        "how confident it was, used only as a cross-check on the assigned religion, never to decide it. "
        "See DECISIONS.md #4 for the classifier's documented blind spots (e.g. it defaults to \"Hindu\" "
        "when unsure, and doesn't recognize this dataset's Sikh transliteration convention)."
    )

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Filters")

religions = sorted(df_all["religion"].unique())
sel_religions = st.sidebar.multiselect(
    "Religion", religions, default=religions,
    help="The religion each name is labeled as: Hindu, Muslim, Christian, or Sikh.",
)

type_choice = st.sidebar.radio(
    "Name type", ["Both", "First names", "Surnames"], horizontal=False,
    help="First names carry a gender label; surnames carry a region label instead.",
)

genders_available = sorted(df_all.loc[df_all["type"] == "first", "gender"].dropna().unique())
sel_genders = st.sidebar.multiselect(
    "Gender (first names only)", genders_available, default=genders_available,
    help="F/M assigned from the real gender split in the electoral rolls, not guessed.",
)

regions_available = sorted(df_all.loc[df_all["type"] == "last", "region_display"].dropna().unique())
sel_regions = st.sidebar.multiselect(
    "Region (surnames only)", regions_available, default=regions_available,
    help="North / East / South / West cultural-origin bucket, or 'Pooled (national)' for Sikh surnames, which aren't split by region. See DECISIONS.md #1 and #14 for how states map to regions.",
)

st.sidebar.markdown("---")
n_min, n_max = int(df_all["n"].min()), int(df_all["n"].max())
log_freq = st.sidebar.checkbox(
    "Use log scale for the frequency slider", value=True,
    help="Real counts span from tens of people to tens of millions, so a linear slider is unusable — log scale keeps both ends adjustable.",
)
if log_freq:
    import math
    lo, hi = st.sidebar.slider(
        "Real people behind the name (log$_{10}$ scale)",
        min_value=math.floor(math.log10(n_min)),
        max_value=math.ceil(math.log10(n_max)),
        value=(math.floor(math.log10(n_min)), math.ceil(math.log10(n_max))),
        help="Filters on the 'n' column — the actual number of real people in the 2017 electoral rolls who carry this name.",
    )
    freq_range = (10 ** lo, 10 ** hi)
else:
    freq_range = st.sidebar.slider(
        "Real people behind the name", n_min, n_max, (n_min, n_max),
        help="Filters on the 'n' column — the actual number of real people in the 2017 electoral rolls who carry this name.",
    )

st.sidebar.markdown("---")
st.sidebar.markdown("**Classifier confidence** (independent cross-check, not the primary label)")
st.sidebar.caption(
    "The classifier (Chaturvedi & Chaturvedi, arXiv:2010.14479) never decides a name's religion here — "
    "it only cross-checks the hand-curated label after the fact."
)
conf_range = st.sidebar.slider(
    "Classifier confidence range", 0.0, 1.0, (0.0, 1.0), step=0.01,
    help="How confident the classifier was in its own top pick, 0-100%. Independent of whether that pick agrees with the assigned religion.",
)
include_no_score = st.sidebar.checkbox(
    "Include names with no classifier score", value=True,
    help="Some names were never run through the classifier (e.g. added after the last classification pass). Uncheck to see only classifier-scored names.",
)
agreement_filter = st.sidebar.selectbox(
    "Classifier vs. assigned label",
    ["All", "Classifier agrees", "Classifier disagrees", "No classifier score"],
    help="'Disagrees' means the classifier's own top guess differs from this name's assigned religion — worth a look, but not automatically wrong (the classifier has known blind spots, e.g. it defaults to Hindu when unsure).",
)

st.sidebar.markdown("---")
min_sources = st.sidebar.select_slider(
    "Minimum independent hand-list sources backing the name", options=[0, 1, 2], value=0,
    help="0 = classifier-only names allowed (there are none in this corpus by design); 1 = backed by one hand-curated list; 2 = independently backed by both this project's marker list and the user-provided list — the strongest confidence signal available.",
)

st.sidebar.markdown("---")
search_query = st.sidebar.text_input(
    "Search a name (substring, case-insensitive)",
    help="Matches anywhere in the name, e.g. 'preet' finds every Sikh '-preet' name.",
)

# ---------------------------------------------------------------- filtering
df = df_all[df_all["religion"].isin(sel_religions)].copy()

if type_choice == "First names":
    df = df[df["type"] == "first"]
elif type_choice == "Surnames":
    df = df[df["type"] == "last"]

if type_choice != "Surnames":
    df = df[(df["type"] != "first") | (df["gender"].isin(sel_genders))]
if type_choice != "First names":
    df = df[(df["type"] != "last") | (df["region_display"].isin(sel_regions))]

df = df[(df["n"] >= freq_range[0]) & (df["n"] <= freq_range[1])]

conf_mask = df["clf_max_prob"].between(conf_range[0], conf_range[1])
if include_no_score:
    conf_mask = conf_mask | df["clf_max_prob"].isna()
df = df[conf_mask]

if agreement_filter == "Classifier agrees":
    df = df[df["clf_agrees"] & df["has_clf_score"]]
elif agreement_filter == "Classifier disagrees":
    df = df[~df["clf_agrees"] & df["has_clf_score"]]
elif agreement_filter == "No classifier score":
    df = df[~df["has_clf_score"]]

df = df[df["n_sources"] >= min_sources]

if search_query.strip():
    df = df[df["name_title"].str.contains(search_query.strip(), case=False, na=False)]

# ---------------------------------------------------------------- KPI row
st.markdown("### Filtered selection")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Names shown", f"{len(df):,}", help="Rows matching every filter currently set in the sidebar.")
k2.metric("Unique spellings", f"{df['name'].nunique():,}", help="Some names appear more than once (e.g. Singh is both Hindu and Sikh) — this counts distinct spellings, not rows.")
k3.metric("Real people represented", f"{int(df['n'].sum()):,}", help="Sum of the 'n' (real count) column across every row currently shown.")
k4.metric("Median real count", f"{int(df['n'].median()):,}" if len(df) else "—", help="The middle value of 'n' across shown rows — less skewed by a few huge outliers (e.g. Singh at ~30M) than the average would be.")
agree_pct = (
    f"{100 * df.loc[df['has_clf_score'], 'clf_agrees'].mean():.0f}%"
    if df["has_clf_score"].any()
    else "—"
)
k5.metric("Classifier agreement", agree_pct, help="Share of classifier-scored rows where the model's own top pick matches the assigned religion.")

if search_query.strip():
    if len(df) == 0:
        st.warning(f"No name matching “{search_query}” found in the current filter selection.")
    else:
        st.markdown(f"#### Search results for “{search_query}”")
        for _, row in df.sort_values("n", ascending=False).iterrows():
            region_label = row["region_display"]
            gender_label = f", {row['gender_display']}" if row["type"] == "first" else ""
            conf_label = f"{row['clf_max_prob']:.0%}" if pd.notna(row["clf_max_prob"]) else "n/a"
            st.markdown(
                f"**{row['name_title']}** — {row['religion']} {row['type']}{gender_label}, "
                f"{region_label} · **{int(row['n']):,} real people** · "
                f"classifier says *{row['clf_predicted_religion'] or 'n/a'}* ({conf_label}) · "
                f"{row['n_sources']} independent source(s)"
            )
        st.markdown("---")

st.markdown("---")

tab_overview, tab_dist, tab_confidence, tab_table = st.tabs(
    ["\U0001F4CA Overview", "\U0001F4C8 Frequency distribution", "\U0001F3AF Classifier confidence", "\U0001F4CB Data table"]
)

# ---------------------------------------------------------------- overview
with tab_overview:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("First names by religion and gender")
        st.caption("Count of distinct first names in the current filter, split by gender.")
        fn = df[df["type"] == "first"]
        if len(fn):
            counts = fn.groupby(["religion", "gender_display"]).size().reset_index(name="count")
            fig = px.bar(
                counts, x="religion", y="count", color="gender_display", barmode="group",
                color_discrete_map={"F": "#d6604d", "M": "#4393c3"},
                labels={"religion": "Religion", "count": "Number of names", "gender_display": "Gender"},
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No first names in the current filter selection.")

    with c2:
        st.subheader("Surnames by religion and region")
        st.caption("Count of distinct surnames in the current filter, split by region of cultural origin.")
        sn = df[df["type"] == "last"]
        if len(sn):
            counts = sn.groupby(["religion", "region_display"]).size().reset_index(name="count")
            fig = px.bar(
                counts, x="religion", y="count", color="region_display", barmode="group",
                labels={"religion": "Religion", "count": "Number of names", "region_display": "Region"},
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No surnames in the current filter selection.")

    st.subheader("Where every name sits: religion vs. real frequency")
    st.caption("Every row in the current filter, one dot each. Vertical position is its real count (log scale) — hover a dot for details.")
    if len(df):
        fig = px.strip(
            df, x="religion", y="n", color="religion", color_discrete_map=RELIGION_COLORS,
            hover_data=["name_title", "type", "region_display", "gender_display"],
            log_y=True, stripmode="overlay",
        )
        fig.update_traces(jitter=0.4, marker=dict(size=6, opacity=0.6))
        fig.update_layout(
            yaxis_title="Real people (log scale)", xaxis_title="Religion", showlegend=False, height=450
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------- distribution
with tab_dist:
    st.subheader("Frequency distribution by religion")
    st.caption(
        "Box shows the median and quartiles; whiskers and points show the full spread, including the thin tail. "
        "Log scale — this data spans from tens of people to tens of millions."
    )
    if len(df):
        fig = px.box(
            df, x="religion", y="n", color="religion", color_discrete_map=RELIGION_COLORS,
            points="all", hover_data=["name_title", "type"], log_y=True,
        )
        fig.update_layout(yaxis_title="Real people (log scale)", xaxis_title="Religion", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Summary statistics (current filter)")
        st.caption("count = number of names; min/median/mean/max = the real-count ('n') distribution within each religion.")
        stats = (
            df.groupby("religion")["n"]
            .agg(count="count", min="min", median="median", mean="mean", max="max")
            .round(0)
            .astype("Int64")
        )
        st.dataframe(stats, use_container_width=True)

        st.subheader("Histogram of real counts")
        fig2 = px.histogram(
            df, x="n", color="religion", color_discrete_map=RELIGION_COLORS,
            log_x=True, nbins=40, barmode="overlay", opacity=0.65,
            labels={"n": "Real people (log scale)"},
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No names in the current filter selection.")

# ---------------------------------------------------------------- confidence
with tab_confidence:
    st.subheader("Classifier confidence vs. real frequency")
    st.caption(
        "The classifier (Chaturvedi & Chaturvedi) is used only as an independent cross-check, never as the "
        "primary label — see DECISIONS.md #4/#6/#9 for why. Points where it disagrees with the assigned "
        "religion are flagged in red; check these first if auditing label quality."
    )
    scoreable = df[df["has_clf_score"]]
    if len(scoreable):
        fig = px.scatter(
            scoreable, x="n", y="clf_max_prob", color="clf_agrees",
            color_discrete_map={True: "#4393c3", False: "#d6604d"},
            hover_data=["name_title", "religion", "clf_predicted_religion", "type"],
            log_x=True,
            labels={
                "n": "Real people (log scale)", "clf_max_prob": "Classifier confidence",
                "clf_agrees": "Classifier agrees with assigned religion",
            },
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

        n_disagree = int((~scoreable["clf_agrees"]).sum())
        st.metric(
            "Names where the classifier disagrees", f"{n_disagree} / {len(scoreable)}",
            help="A disagreement flags a name worth a second look, not a confirmed error — see the glossary above for the classifier's known blind spots.",
        )

        if n_disagree:
            with st.expander("Show disagreements"):
                st.dataframe(
                    scoreable.loc[~scoreable["clf_agrees"], [
                        "name_title", "type", "religion", "region_display",
                        "clf_predicted_religion", "clf_max_prob", "n",
                    ]].sort_values("clf_max_prob", ascending=False).rename(columns={
                        "name_title": "Name", "type": "Type", "religion": "Assigned religion",
                        "region_display": "Region", "clf_predicted_religion": "Classifier says",
                        "clf_max_prob": "Confidence", "n": "Real count",
                    }),
                    use_container_width=True,
                )
    else:
        st.info("No classifier-scored names in the current filter selection.")

# ---------------------------------------------------------------- data table
with tab_table:
    st.subheader(f"Full data ({len(df):,} rows)")
    st.caption("Every row matching the current filters. Click a column header to sort; see the glossary above for what each column means.")
    display_cols = {
        "name_title": "Name", "type": "Type", "gender_display": "Gender", "religion": "Religion",
        "region_display": "Region", "n": "Real count", "n_sources": "Sources",
        "clf_predicted_religion": "Classifier says", "clf_max_prob": "Confidence",
    }
    table = df[list(display_cols.keys())].rename(columns=display_cols).sort_values("Real count", ascending=False)
    st.dataframe(table, use_container_width=True, height=500)

    csv = table.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered selection as CSV", csv, "name_bank_filtered.csv", "text/csv")

st.markdown("---")
st.caption(
    "Source: data/processed/name_bank_expanded.csv, built from 2017 Indian electoral-roll frequency data "
    "(Sood & Dhingra 2023). Full methodology, quality-assurance history, and known limitations: "
    "DECISIONS.md and docs/paper/paper.pdf in this repository."
)
