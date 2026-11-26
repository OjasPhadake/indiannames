"""
Draws docs/figures/name_bank_overview.png, the summary figure in the README:
(a) how many names fill each cell of the expanded bank, and (b) how many
real people carry each name, by religion.

Reads only data/name_bank/name_bank_expanded.csv. Run: python src/make_figure.py
"""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN_PATH = os.path.join(REPO_ROOT, "data", "name_bank", "name_bank_expanded.csv")
OUT_PATH = os.path.join(REPO_ROOT, "docs", "figures", "name_bank_overview.png")

RELIGIONS = ["Hindu", "Muslim", "Christian", "Sikh"]
COLORS = {"Hindu": "#f47230", "Muslim": "#00b894", "Christian": "#257de0", "Sikh": "#f2a600"}
COLUMNS = [("first", "F", "First names\nfemale"), ("first", "M", "First names\nmale"),
           ("last", "North", "Surnames\nNorth"), ("last", "East", "Surnames\nEast"),
           ("last", "South", "Surnames\nSouth"), ("last", "West", "Surnames\nWest"),
           ("last", "ALL", "Surnames\npooled")]
TARGETS = {"first": 50, "last": 25}
INK, MUTED, GRID = "#1f2328", "#5b6472", "#e3e6ea"


def cell_counts(df: pd.DataFrame) -> np.ndarray:
    counts = np.full((len(RELIGIONS), len(COLUMNS)), np.nan)
    for i, rel in enumerate(RELIGIONS):
        for j, (typ, key, _) in enumerate(COLUMNS):
            if typ == "last" and (rel == "Sikh") != (key == "ALL"):
                continue  # Sikh surnames are pooled; the others are region-split
            sub = df[(df.religion == rel) & (df.type == typ)]
            sub = sub[sub.gender == key] if typ == "first" else sub[sub.region == key]
            counts[i, j] = len(sub)
    return counts


def main() -> None:
    df = pd.read_csv(IN_PATH)
    counts = cell_counts(df)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.25, 1]})

    # (a) fill of each cell relative to its target, as a one-hue table
    fill = np.zeros_like(counts)
    for j, (typ, key, _) in enumerate(COLUMNS):
        target = 100 if key == "ALL" else TARGETS[typ]
        fill[:, j] = counts[:, j] / target
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("blue", ["#eef5fd", "#9dc8f7", "#257de0"])
    masked = np.ma.masked_invalid(fill)
    ax_a.imshow(masked, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(RELIGIONS)):
        for j, (typ, key, _) in enumerate(COLUMNS):
            if np.isnan(counts[i, j]):
                ax_a.text(j, i, "n/a", ha="center", va="center", color=MUTED, fontsize=9)
                continue
            target = 100 if key == "ALL" else TARGETS[typ]
            ax_a.text(j, i, f"{int(counts[i, j])}", ha="center", va="center",
                      color="white" if fill[i, j] > 0.75 else INK, fontsize=11, fontweight="bold")
            ax_a.text(j, i + 0.28, f"of {target}", ha="center", va="center",
                      color="white" if fill[i, j] > 0.75 else MUTED, fontsize=7.5)
    ax_a.set_xticks(range(len(COLUMNS)), [c[2] for c in COLUMNS], fontsize=8.5)
    ax_a.set_yticks(range(len(RELIGIONS)), RELIGIONS, fontsize=10, color=INK)
    ax_a.tick_params(length=0)
    for side in ax_a.spines.values():
        side.set_visible(False)
    ax_a.set_xticks(np.arange(-0.5, len(COLUMNS)), minor=True)
    ax_a.set_yticks(np.arange(-0.5, len(RELIGIONS)), minor=True)
    ax_a.grid(which="minor", color="white", linewidth=2)
    ax_a.tick_params(which="minor", length=0)
    ax_a.set_title("(a) Names per cell, against the target", loc="left", fontsize=11.5, color=INK, pad=10)

    # (b) real electoral-roll count behind every name
    rng = np.random.default_rng(0)
    for i, rel in enumerate(RELIGIONS):
        n = df[df.religion == rel]["n"].dropna().to_numpy()
        y = i + rng.uniform(-0.28, 0.28, size=len(n))
        ax_b.scatter(n, y, s=11, color=COLORS[rel], alpha=0.75, linewidths=0)
        ax_b.plot([np.median(n)] * 2, [i - 0.38, i + 0.38], color=INK, linewidth=2)
    ax_b.set_xscale("log")
    ax_b.set_yticks(range(len(RELIGIONS)), RELIGIONS, fontsize=10, color=INK)
    ax_b.invert_yaxis()
    ax_b.set_xlabel("People with this name in the 2017 electoral rolls (log scale)")
    ax_b.axvline(30, color=MUTED, linewidth=1, linestyle=(0, (3, 3)))
    ax_b.text(33, 3.55, "floor: 30", color=MUTED, fontsize=8)
    ax_b.grid(axis="x", color=GRID, linewidth=0.8)
    ax_b.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax_b.spines[side].set_visible(False)
    ax_b.spines["bottom"].set_color(GRID)
    ax_b.tick_params(axis="y", length=0)
    ax_b.set_title("(b) Real count behind each name (bar = median)", loc="left", fontsize=11.5, color=INK, pad=10)

    fig.tight_layout(w_pad=3)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    fig.savefig(OUT_PATH, dpi=200, facecolor="white")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
