"""Draw paper-weighted gender composition for the 14 CRediT roles."""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter


HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
COHORTS = [((1,), "PLOS ONE", "fig3_plos_one"),
           ((2, 3), "Nature and Science", "fig4_nature_science")]
CATEGORIES = {
    "g01": "Conceptual design and presentation",
    "g02": "Technical execution and support",
}
ROLE_LABELS = {
    "concept": "Conceptualization",
    "method": "Methodology",
    "supervise": "Supervision",
    "admin": "Project administration",
    "draft": "Writing – original draft",
    "review": "Writing – review & editing",
    "visual": "Visualization",
    "invest": "Investigation",
    "analysis": "Formal analysis",
    "curation": "Data curation",
    "software": "Software",
    "validate": "Validation",
    "funding": "Funding acquisition",
    "resources": "Resources",
}
MEN, WOMEN = "#78A9CB", "#E5B676"
INK, GRID = "#000000", "#D8E0E5"


def composition(frame, key):
    known = frame[f"m_{key}"] + frame[f"f_{key}"]
    available = known.gt(0)
    women = (frame.loc[available, f"f_{key}"] / known[available]).mean()
    recorded = int(frame[f"n_{key}"].gt(0).sum())
    return {"base_n": len(frame), "recorded_n": recorded,
            "classified_n": int(available.sum()), "coverage": recorded / len(frame),
            "women_share": women, "men_share": 1 - women}


def load_data():
    mapping = pd.read_csv(HERE / "role_map.csv", encoding="utf-8-sig")
    assert len(mapping) == len(ROLE_LABELS)
    assert set(mapping["role"]) == set(ROLE_LABELS)
    assert set(mapping["group_id"]) == set(CATEGORIES)
    a = pd.read_stata(HERE.parents[1] / "analysis.dta", convert_categoricals=False)
    a = a.loc[
        a.doi_matches.eq(1) & a.article.eq(1) & a.retracted.eq(0)
        & a.year.between(2016, 2020) & a.field_id.notna()
        & a.institution_count.notna() & a.roles_n.gt(0) & a.C3.notna()
    ]
    outputs = []
    for journal_ids, journal, stem in COHORTS:
        roles = a[a.journal_id.isin(journal_ids)]
        raw_rows = [
            {"journal": journal, "panel": "a", "category": CATEGORIES[group],
             "role": ROLE_LABELS[role], **composition(roles, role)}
            for group, role in mapping[["group_id", "role"]].itertuples(index=False, name=None)
        ]
        outputs.append((stem, raw_rows))
    return outputs


def set_style():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 7.5,
        "text.color": INK,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.linewidth": 0.55,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })


def plot_composition(ax, row, y):
    men, women = row["men_share"], row["women_share"]
    ax.barh(y, men, height=.68, color=MEN)
    ax.barh(y, women, left=men, height=.68, color=WOMEN)
    ax.text(men / 2, y, f"{men:.1%}", ha="center", va="center", fontsize=7)
    ax.text(men + women / 2, y, f"{women:.1%}", ha="center", va="center", fontsize=7)
    ax.text(-.028, y, row["role"], ha="right", va="center", fontsize=7.5)
    ax.text(1.205, y, f"{row['classified_n']:,}", ha="center", va="center", fontsize=7)


def make_figure(raw_rows):
    fig = plt.figure(figsize=(7.2, 4))
    ax = fig.add_axes([0.335, .106, 0.47, .79])
    ax.legend(
        handles=[Patch(facecolor=MEN, label="Men"), Patch(facecolor=WOMEN, label="Women")],
        loc="center", bbox_to_anchor=(.5, 1.073), ncol=2, frameon=False,
        handlelength=1.65, handletextpad=.55, columnspacing=1.65, borderaxespad=0,
    )
    ax.set_xlim(0, 1)
    ax.set_ylim(.38, 16.28)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, linewidth=0.43)
    for side in ("left", "top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="x", labelsize=6.8, length=0, pad=3)
    plt.setp(ax.get_xticklabels(), fontweight="bold")
    ax.set_xlabel("Mean share of contributors per paper", labelpad=3, fontsize=6.5, weight="bold")
    ax.text(1.205, 1.018, "Papers", transform=ax.transAxes, ha="center", va="bottom",
            fontsize=6.6)
    positions = list(range(15, 8, -1)) + list(range(7, 0, -1))
    ax.axhline(8, color=GRID, lw=.55)
    for y, row in zip(positions, raw_rows):
        plot_composition(ax, row, y)
    for y, category in zip((16.12, 8.40), CATEGORIES.values()):
        ax.text(-.61, y, category, va="center", fontsize=7.2, weight="bold", clip_on=False)

    return fig


def main():
    set_style()
    OUT.mkdir(exist_ok=True)
    source = []
    for stem, raw in load_data():
        source.extend(raw)
        fig = make_figure(raw)
        for suffix in ("pdf", "svg", "png"):
            fig.savefig(OUT / f"{stem}.{suffix}", dpi=600)
        plt.close(fig)
    pd.DataFrame(source).to_csv(OUT / "role_distribution_source.csv", index=False,
                                encoding="utf-8-sig", float_format="%.8f")


if __name__ == "__main__":
    main()
