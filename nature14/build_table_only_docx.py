"""Build the standalone eight-column Word regression table."""
from math import isfinite

from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from build_revised_results_docx import (
    ROOT, HEADER, STRIPE, caption, fresh_row, init_doc, p_value,
    read_csv, setup_table, stats_cell, table_note, text_cell,
)

OUT = ROOT / "Three_Year_Citation_Regression_Table_Revised.docx"
KEYS = [(cohort, model) for cohort in (1, 2) for model in range(1, 5)]
COEFFICIENTS = [
    ("w_g01", "Same-role participation in conceptualization, coordination and communication"),
    ("w_g02", "Same-role participation in execution, analysis and resource support"),
    ("log_team", "ln(1 + Team size)"),
    ("log_inst", "ln(1 + Linked institution count)"),
    ("team_share", "Team proportion of women"),
    ("c.team_share#c.team_share", "Team proportion of women squared"),
    ("share_g01", "Category A proportion of women"),
    ("c.share_g01#c.share_g01", "Category A proportion of women squared"),
    ("share_g02", "Category B proportion of women"),
    ("c.share_g02#c.share_g02", "Category B proportion of women squared"),
]


def main():
    raw = read_csv("table_only_terms.csv")
    stats = {
        (int(row["cohort"]), int(row["model"]), row["term"]): {
            name: float(row[name]) for name in ("estimate", "se", "p")
        }
        for row in raw
    }
    models = {
        (int(row["cohort"]), int(row["model"])): (int(row["observations"]), float(row["r2"]))
        for row in read_csv("table_only_models.csv")
    }
    assert len(stats) == len(raw)
    assert set(models) == set(KEYS)
    assert all(isfinite(value) for row in stats.values() for value in row.values())
    assert {models[key][0] for key in KEYS if key[0] == 1} == {47818}
    assert {models[key][0] for key in KEYS if key[0] == 2} == {1491}

    d = init_doc()
    d.core_properties.title = "Joint task participation and three-year citation impact"
    section = d.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.left_margin = section.right_margin = Inches(.75)
    section.top_margin, section.bottom_margin = Inches(.4), Inches(.55)
    section.footer.paragraphs[0].clear()
    d.styles["Regression Cell"].font.size = Pt(10)
    page_width = section.page_width.inches - section.left_margin.inches - section.right_margin.inches
    stub = 2.95
    caption(d, 3, "Joint task participation and three-year citation impact")
    table = setup_table(d, [stub] + [(page_width - stub) / 8] * 8)
    center = WD_ALIGN_PARAGRAPH.CENTER

    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Sample", bold=True, fill=HEADER)
    text_cell(row.cells[1].merge(row.cells[4]), "PLOS ONE", align=center, bold=True, fill=HEADER)
    text_cell(row.cells[5].merge(row.cells[8]), "Nature and Science", align=center, bold=True, fill=HEADER)
    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Models", bold=True, fill=HEADER)
    for j in range(1, 9):
        text_cell(row.cells[j], f"({j})", align=center, bold=True, fill=HEADER)
    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Dependent variable", bold=True, fill=HEADER, rule=True)
    text_cell(row.cells[1].merge(row.cells[8]), "ln(1 + three-year citations)",
              align=center, bold=True, fill=HEADER, rule=True)

    for i, (variable, label) in enumerate(COEFFICIENTS):
        row = fresh_row(table)
        fill = STRIPE if i % 2 == 0 else "FFFFFF"
        text_cell(row.cells[0], label, fill=fill)
        for j, key in enumerate(KEYS, start=1):
            stats_cell(row.cells[j], stats.get((*key, variable)), fill, i < 2, numeric_size=10)

    effects = ["Yes" if model >= 2 else "No" for _, model in KEYS]
    metadata = [
        ("Category contributor-count controls", effects),
        ("Component-role count controls", effects),
        ("p-value for equality of category coefficients",
         [p_value(stats[(*key, "difference")]["p"]) for key in KEYS]),
        ("Year FE", ["Yes"] * 8),
        ("Field FE", ["Yes"] * 8),
        ("Observations", [f"{models[key][0]:,}" for key in KEYS]),
        ("R²", [f"{models[key][1]:.3f}" for key in KEYS]),
    ]
    for i, (label, values) in enumerate(metadata):
        row = fresh_row(table)
        fill = STRIPE if i % 2 == 0 else "FFFFFF"
        bottom = i == len(metadata) - 1
        text_cell(row.cells[0], label, fill=fill, italic=bottom, rule=bottom)
        for j, value in enumerate(values, start=1):
            text_cell(row.cells[j], value, align=center, fill=fill, rule=bottom)

    table_note(
        d, "Category A covers conceptualization, coordination and communication. Category B covers execution, "
        "analysis and resource support. Each category includes men and women and at least two recorded roles. "
        "Same-role participation equals 1 when at least one CRediT role lists contributors inferred to be men "
        "and women, and 0 when the two groups appear in separate roles. The sample covers 2016–2020. "
        "Heteroskedasticity-robust standard errors are in parentheses.", stars=True,
    )
    d.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
