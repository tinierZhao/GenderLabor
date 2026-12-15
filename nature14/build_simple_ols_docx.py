"""Build separate journal tables for single-indicator OLS with fixed effects."""
from math import isfinite

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

from build_revised_results_docx import (
    ROOT, HEADER, STRIPE, caption, fresh_row, init_doc, read_csv,
    setup_table, stats_cell, table_note, text_cell,
)

OUT = ROOT / "Three_Year_Citation_Simple_OLS_FE_Baseline.docx"
LABELS = {
    "g01": "Conception, coordination and communication",
    "g02": "Execution, analysis and resource support",
}
SPECS = {
    "fe_only": "Baseline",
    "adjusted": "With controls",
}
TERMS = [
    ("same_role", "Men and women listed in the same role"),
    ("log_team", "ln(1 + Team size)"),
    ("log_inst", "ln(1 + Linked institution count)"),
    ("team_share", "Team proportion of women"),
    ("log_category_size", "ln(1 + Category contributor count)"),
    ("role_count", "Recorded roles in the category"),
]


def main():
    estimates = {
        (int(row["cohort"]), row["category"], row["spec"], row["term"]): {
            field: float(row[field]) for field in ("estimate", "se", "p")
        }
        for row in read_csv("simple_ols_terms.csv") if row["spec"] in SPECS
    }
    models = {
        (int(row["cohort"]), row["category"], row["spec"]): {
            "n": int(row["observations"]), "n0": int(row["n_zero"]),
            "n1": int(row["n_one"]), "r2": float(row["r2"]),
        }
        for row in read_csv("simple_ols_models.csv") if row["spec"] in SPECS
    }
    keys = {(g, category, spec) for g in (1, 2) for category in LABELS for spec in SPECS}
    assert set(estimates) == {
        (*key, term) for key in keys for term, _ in TERMS
        if key[2] == "adjusted" or term == "same_role"
    }
    assert set(models) == keys
    assert all(isfinite(v) for values in estimates.values() for v in values.values())
    assert all(row["n"] == row["n0"] + row["n1"] and min(row["n0"], row["n1"]) > 0
               for row in models.values())
    for g in (1, 2):
        for category in LABELS:
            for count in ("n", "n0", "n1"):
                assert models[(g, category, "fe_only")][count] == models[(g, category, "adjusted")][count]

    d = init_doc()
    d.core_properties.title = "Same-role participation and three-year citation impact"
    section = d.sections[0]
    section.left_margin = section.right_margin = Inches(1.0)
    section.top_margin = Inches(.85)
    section.footer.paragraphs[0].clear()
    usable = section.page_width.inches - section.left_margin.inches - section.right_margin.inches
    add_cohort_table(d, usable, 1, "PLOS ONE", estimates, models)
    add_cohort_table(d, usable, 2, "Nature and Science", estimates, models)
    d.save(OUT)
    print(OUT)


def add_cohort_table(d, usable, cohort, cohort_name, estimates, models):
    stub = 2.55
    caption(d, cohort + 2, f"Same-role participation and three-year citations in {cohort_name}")
    if cohort == 2:
        d.paragraphs[-1].paragraph_format.page_break_before = True
    keys = [(cohort, category, spec) for category in LABELS for spec in SPECS]
    table = setup_table(d, [stub] + [(usable - stub) / len(keys)] * len(keys))
    center = WD_ALIGN_PARAGRAPH.CENTER

    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Models", bold=True, fill=HEADER)
    for j, label in enumerate(LABELS.values()):
        group_cell = row.cells[2 * j + 1].merge(row.cells[2 * j + 2])
        text_cell(group_cell, label, align=center, bold=True, fill=HEADER)
    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], fill=HEADER)
    for j, (_, _, spec) in enumerate(keys, start=1):
        text_cell(row.cells[j], f"({j})\n{SPECS[spec]}", align=center, bold=True, fill=HEADER)
    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Dependent variable", bold=True, fill=HEADER, rule=True)
    text_cell(row.cells[1].merge(row.cells[-1]), "ln(1 + three-year citations)", align=center,
              bold=True, fill=HEADER, rule=True)

    for i, (term, label) in enumerate(TERMS):
        row = fresh_row(table)
        fill = "FFFFFF" if i % 2 == 0 else STRIPE
        text_cell(row.cells[0], label, fill=fill)
        for j, key in enumerate(keys, start=1):
            if (*key, term) in estimates:
                stats_cell(row.cells[j], estimates[(*key, term)], fill, True)
            else:
                text_cell(row.cells[j], fill=fill)

    for i, (label, values) in enumerate([
        ("Year and field FE", ["Yes"] * len(keys)),
        ("Observations", [f"{models[key]['n']:,}" for key in keys]),
        ("R²", [f"{models[key]['r2']:.3f}" for key in keys]),
    ]):
        row = fresh_row(table)
        fill = "FFFFFF" if i % 2 == 0 else STRIPE
        bottom = label == "R²"
        text_cell(row.cells[0], label, fill=fill, italic=bottom, rule=bottom)
        for j, value in enumerate(values, start=1):
            text_cell(row.cells[j], value, align=center, fill=fill, rule=bottom)

    table_note(
        d,
        "Within each category, both models use the same papers. Each paper has at least two recorded roles "
        "and participation by both men and women in that category. Same-role participation equals 1 when at "
        "least one role lists both men and women, and 0 when they appear only in separate roles. All models "
        "include separate year and field fixed effects. Heteroskedasticity-robust standard errors are in parentheses.",
        stars=True,
    )


if __name__ == "__main__":
    main()
