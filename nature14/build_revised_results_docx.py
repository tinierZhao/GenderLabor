"""Build the manuscript replacement sections and editable joint-regression tables."""
from csv import DictReader
from math import isclose
from pathlib import Path
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Revised_Empirical_Design_and_Results.docx"
SOURCE = ROOT / "Manuscript_Research Evaluation.docx"

INK = "171717"
HEADER = "D8D9DA"
STRIPE = "F0F0F0"
RULE = "A6A8A9"
ACCENT = "264680"
TYPEFACE = "Times New Roman"


def read_csv(name):
    with (HERE / name).open(newline="", encoding="utf-8-sig") as source:
        return list(DictReader(source))


def load_manuscript_data():
    terms = {
        (int(row["cohort"]), row["spec"], row["term"]): {
            key: float(row[key]) for key in ("estimate", "se", "p", "ci_low", "ci_high")
        }
        for row in read_csv("word_terms.csv")
    }
    models = {
        (int(row["cohort"]), row["spec"]): {"n": int(row["n"]), "r2": float(row["r2"])}
        for row in read_csv("word_models.csv")
    }
    support = {
        (int(row["cohort"]), row["spec"]): tuple(int(row[f"n{i}"]) for i in range(4))
        for row in read_csv("word_support.csv")
    }
    expected = {
        (int(row["cohort"]), row["term"]): float(row["estimate"])
        for row in read_csv("joint_results.csv") if row["outcome"] == "cit3"
    }
    roles = read_csv("role_map.csv")

    assert len(models) == 10
    assert len(roles) == 14 and len({r["role"] for r in roles}) == 14
    assert all(sum(support[key]) == model["n"] for key, model in models.items())
    for group in (1, 2):
        for term, simple in [("w_g01", "conceptual"), ("w_g02", "technical"), ("difference", "difference")]:
            assert isclose(terms[(group, "main", term)]["estimate"], expected[(group, simple)], abs_tol=1e-8)
    return terms, models, roles


def element(tag, **attrs):
    obj = OxmlElement(tag)
    for key, value in attrs.items():
        obj.set(qn(key.replace("_", ":")), str(value))
    return obj


def color(hex_value):
    return RGBColor.from_string(hex_value)


def set_font(style, size, bold=False):
    style.font.name = TYPEFACE
    fonts = style.element.get_or_add_rPr().rFonts
    for key in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn("w:" + key), None)
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn("w:" + key), TYPEFACE)
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color(INK)


def init_doc():
    source = Document(SOURCE).sections[0]
    doc = Document()
    doc.core_properties.title = "Empirical design and results"
    doc.core_properties.subject = "Task-specific cross-gender participation and three-year citation impact"
    doc.core_properties.author = ""
    section = doc.sections[0]
    section.page_width, section.page_height = source.page_width, source.page_height
    section.left_margin, section.right_margin = source.left_margin, source.right_margin
    section.top_margin = section.bottom_margin = Inches(0.88)
    section.footer_distance = Inches(0.44)

    normal = doc.styles["Normal"]
    set_font(normal, 11.5)
    normal.paragraph_format.line_spacing = 1.11
    normal.paragraph_format.space_after = Pt(6.5)
    for name, size, before, after in [
        ("Title", 18, 0, 9), ("Heading 1", 14.5, 8, 7), ("Heading 2", 12, 6, 3),
    ]:
        style = doc.styles[name]
        set_font(style, size, True)
        p = style.paragraph_format
        p.space_before, p.space_after = Pt(before), Pt(after)
        p.keep_with_next = True
        for border in style.element.xpath("./w:pPr/w:pBdr/w:bottom"):
            border.set(qn("w:val"), "nil")

    for name, size, before, after in [
        ("Regression Cell", 9.3, 0, 0),
        ("Table Label", 10.5, 6, 5),
        ("Table Note", 9.3, 4, 0),
        ("Source Entry", 10, 0, 4),
    ]:
        style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = normal
        set_font(style, size)
        p = style.paragraph_format
        p.line_spacing = 1.02 if name in {"Regression Cell", "Table Note"} else 1.05
        p.space_before, p.space_after = Pt(before), Pt(after)
        if name == "Table Label":
            p.keep_with_next = True
        if name == "Source Entry":
            p.left_indent, p.first_line_indent = Inches(.24), Inches(-.24)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = element("w:fldSimple", w_instr="PAGE")
    run = footer.add_run("1")
    run.font.name = TYPEFACE
    run.font.size = Pt(9)
    field.append(run._r)
    footer._p.append(field)
    return doc


def heading(doc, title, level=1, new_page=False):
    p = doc.add_heading(title, level=level)
    if new_page:
        p.paragraph_format.page_break_before = True
        p.paragraph_format.space_before = Pt(0)
    return p


def caption(doc, number, title):
    p = doc.add_paragraph(style="Table Label")
    label = p.add_run(f"TABLE {number}  ")
    label.font.bold = True
    label.font.color.rgb = color("53575B")
    p.add_run(title).bold = True


def table_note(doc, body, stars=False):
    p = doc.add_paragraph(style="Table Note")
    p.add_run("Note. ").italic = True
    p.add_run(body)
    if stars:
        p.add_run(" *")
        p.add_run("p").italic = True
        p.add_run(" < .05, **")
        p.add_run("p").italic = True
        p.add_run(" < .01, ***")
        p.add_run("p").italic = True
        p.add_run(" < .001.")


def math_run(value, plain=False):
    r = element("m:r")
    if plain:
        r.append(element("m:rPr"))
        r[0].append(element("m:sty", m_val="p"))
    t = element("m:t")
    t.set(qn("xml:space"), "preserve")
    t.text = value
    r.append(t)
    return r


def sub(base, index, plain=False):
    s = element("m:sSub")
    b, i = element("m:e"), element("m:sub")
    b.append(math_run(base, plain))
    i.append(math_run(index))
    s.extend([b, i])
    return s


def add_equation(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(2), Pt(6)
    math = element("m:oMath")
    for item in [
        math_run("ln(1 + ", True), sub("C3", "i", True), math_run(") = ", True),
        math_run("α"), math_run(" + ", True), sub("β", "A"), sub("A", "i"),
        math_run(" + ", True), sub("β", "B"), sub("B", "i"),
        math_run(" + ", True), sub("X", "i"), math_run("′γ"),
        math_run(" + ", True), sub("F", "i"), math_run(" + ", True), sub("ε", "i"),
    ]:
        math.append(item)
    p._p.append(math)


def setup_table(doc, widths):
    table = doc.add_table(rows=0, cols=len(widths))
    table.autofit = False
    for col, width in zip(table.columns, widths):
        col.width = Inches(width)

    pr = table._tbl.tblPr
    borders = element("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(element(f"w:{edge}", w_val="nil"))
    pr.append(borders)
    margins = element("w:tblCellMar")
    for edge, width in [("top", 27), ("bottom", 27), ("left", 58), ("right", 58)]:
        margins.append(element(f"w:{edge}", w_w=width, w_type="dxa"))
    pr.append(margins)
    return table


def fresh_row(table, repeat=False):
    row = table.add_row()
    pr = row._tr.get_or_add_trPr()
    pr.append(element("w:cantSplit"))
    if repeat:
        pr.append(element("w:tblHeader", w_val="true"))
    return row


def shade(cell, fill="FFFFFF", rule=False):
    pr = cell._tc.get_or_add_tcPr()
    pr.append(element("w:shd", w_val="clear", w_fill=fill))
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if rule:
        b = element("w:tcBorders")
        b.append(element("w:bottom", w_val="single", w_sz="5", w_color=RULE))
        pr.append(b)


def text_cell(cell, value="", *, align=WD_ALIGN_PARAGRAPH.LEFT,
              bold=False, fill="FFFFFF", rule=False, italic=False):
    p = cell.paragraphs[0]
    p.style = "Regression Cell"
    p.alignment = align
    run = p.add_run(str(value))
    run.bold = bold
    run.italic = italic
    shade(cell, fill, rule)
    return p


def star_count(p):
    return "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else ""


def pretty_number(value, places=4):
    return f"{value:.{places}f}".replace("-", "−")


def stats_cell(cell, row, fill, emphasis=False, numeric_size=9.0):
    if row is None:
        text_cell(cell, "—", align=WD_ALIGN_PARAGRAPH.CENTER, fill=fill)
        return
    p = text_cell(cell, pretty_number(row["estimate"]), align=WD_ALIGN_PARAGRAPH.CENTER, fill=fill)
    p.runs[0].font.size = Pt(numeric_size)
    margins = element("w:tcMar")
    for edge in ("left", "right"):
        margins.append(element(f"w:{edge}", w_w=24, w_type="dxa"))
    cell._tc.get_or_add_tcPr().append(margins)
    stars = star_count(row["p"])
    if stars:
        r = p.add_run(stars)
        r.font.superscript = True
        r.font.color.rgb = color(ACCENT)
        r.font.size = Pt(7.0)
        r.bold = emphasis
    p.add_run().add_break()
    p.add_run(f'({pretty_number(row["se"])})')


def p_value(v):
    return "< .001" if v < .001 else f"{v:.3f}"


def model_header(table, sublabels=()):
    center = WD_ALIGN_PARAGRAPH.CENTER
    top = fresh_row(table, repeat=True)
    text_cell(top.cells[0], "Sample", bold=True, fill=HEADER)
    text_cell(top.cells[1].merge(top.cells[3]), "PLOS ONE", align=center, bold=True, fill=HEADER)
    text_cell(top.cells[4].merge(top.cells[6]), "Nature and Science", align=center, bold=True, fill=HEADER)
    header = fresh_row(table, repeat=True)
    text_cell(header.cells[0], "Models", bold=True, fill=HEADER)
    for col in range(1, 7):
        text_cell(header.cells[col], f"({col})", align=center, bold=True, fill=HEADER)
    if sublabels:
        settings = fresh_row(table, repeat=True)
        text_cell(settings.cells[0], "Specification", bold=True, fill=HEADER)
        for col, val in enumerate(sublabels * 2, start=1):
            text_cell(settings.cells[col], val, align=center, fill=HEADER)
    dep = fresh_row(table, repeat=True)
    text_cell(dep.cells[0], "Dependent variable", bold=True, fill=HEADER, rule=True)
    text_cell(dep.cells[1].merge(dep.cells[6]), "ln(1 + three-year citations)", align=center,
              bold=True, fill=HEADER, rule=True)


def add_regression_table(doc, number, title, specs, terms, models, sensitivity=False):
    caption(doc, number, title)
    stub = 2.26
    width = (5.766 - stub) / 6
    table = setup_table(doc, [stub] + [width] * 6)
    model_header(table, ("Main", "Common years", "Category shares") if sensitivity else ())
    keys = [(g, spec) for g in (1, 2) for spec in specs]
    coeffs = [
        ("w_g01", "Category A  Joint participation"),
        ("w_g02", "Category B  Joint participation"),
    ]
    if not sensitivity:
        coeffs += [
            ("team_share", "Team proportion of women"),
            ("c.team_share#c.team_share", "Team proportion of women squared"),
            ("log_team", "ln(Team size)"),
            ("log_inst", "ln(1 + Institutions)"),
        ]
    for pos, (term, label) in enumerate(coeffs):
        row = fresh_row(table)
        fill = STRIPE if pos % 2 == 0 else "FFFFFF"
        text_cell(row.cells[0], label, fill=fill)
        for col, key in enumerate(keys, start=1):
            stats_cell(row.cells[col], terms.get((*key, term)), fill, pos < 2)

    meta = [("p-value for Category A = Category B", [p_value(terms[(*key, "difference")]["p"]) for key in keys])]
    if sensitivity:
        meta += [
            ("Publication years", ["2018–20" if s == "common" else "2016–20" for _, s in keys]),
            ("Category gender-share controls", ["Yes" if s == "category_shares" else "No" for _, s in keys]),
        ]
    else:
        meta += [
            ("Category contributor-count fixed effects", ["No" if s == "baseline" else "Yes" for _, s in keys]),
            ("Component-role count fixed effects", ["No" if s == "baseline" else "Yes" for _, s in keys]),
            ("Separate year fixed effects", ["No" if s == "field_year" else "Yes" for _, s in keys]),
            ("Separate field fixed effects", ["No" if s == "field_year" else "Yes" for _, s in keys]),
            ("Field × year fixed effects", ["Yes" if s == "field_year" else "No" for _, s in keys]),
            ("Journal fixed effects", ["Yes" if g == 2 else "—" for g, _ in keys]),
        ]
    meta += [
        ("Observations", [f"{models[key]['n']:,}" for key in keys]),
        ("R²", [f"{models[key]['r2']:.3f}" for key in keys]),
    ]
    for j, (label, values) in enumerate(meta):
        row = fresh_row(table)
        fill = STRIPE if (len(coeffs) + j) % 2 == 0 else "FFFFFF"
        bottom = j == len(meta) - 1
        text_cell(row.cells[0], label, fill=fill, rule=bottom, italic=label == "R²")
        for col, value in enumerate(values, start=1):
            text_cell(row.cells[col], value, align=WD_ALIGN_PARAGRAPH.CENTER, fill=fill, rule=bottom)


def role_table(doc, roles):
    caption(doc, 2, "Functional grouping of the 14 CRediT roles")
    table = setup_table(doc, [1.65, 4.116])
    row = fresh_row(table, repeat=True)
    text_cell(row.cells[0], "Task category", bold=True, fill=HEADER, rule=True)
    text_cell(row.cells[1], "Component roles", bold=True, fill=HEADER, rule=True)
    for i, (code, label, group_roles) in enumerate([
        ("g01", "A  Conceptualization, coordination and communication",
         "Conceptualization, Methodology, Supervision, Project administration, Writing – original draft, Writing – review & editing, Visualization"),
        ("g02", "B  Execution, analysis and resource support",
         "Investigation, Formal analysis, Data curation, Software, Validation, Funding acquisition, Resources"),
    ]):
        assert sum(row["group_id"] == code for row in roles) == 7
        row = fresh_row(table)
        fill = STRIPE if i == 0 else "FFFFFF"
        text_cell(row.cells[0], label, bold=True, fill=fill, rule=i == 1)
        text_cell(row.cells[1], group_roles, fill=fill, rule=i == 1)


def main():
    terms, models, roles = load_manuscript_data()
    doc = init_doc()
    doc.add_paragraph("Revised empirical design and results", style="Title")
    heading(doc, "3.4  Empirical design")
    doc.add_paragraph(
        "We examine whether papers in which men and women jointly contribute to the same research activity "
        "receive more citations within three years of publication. We link author contribution "
        "records from PLOS ONE, Nature and Science to SciSciNet v2 by DOI (Z. Lin et al., 2023) and use the database’s three-year "
        "citation count (C3). The outcome is ln(1 + C3). We restrict the joint regression to articles with a "
        "unique match, an available primary field and institution count, and publication between 2016 and 2020 "
        "to leave time for the citation window."
    )
    heading(doc, "Task categories and comparison groups", 2)
    doc.add_paragraph(
        "We extend the distinction between conceptual and technical work in Y. Lin et al. (2023) to all "
        "14 Contributor Roles Taxonomy (CRediT) roles (Table 2). Each role belongs to one category. We count "
        "each contributor once per category, even when they appear in multiple component roles. The same "
        "contributor can appear in both categories."
    )
    role_table(doc, roles)
    post_table = doc.add_paragraph(
        "The joint analysis includes papers with usable inferred gender labels for the team and the contributors "
        "to both categories. Each category must include men and women and at least two recorded component roles. "
        "The indicator A or B equals one if at least one component role in that category lists both men and women. "
        "The reference group within a category comprises papers in which men and women contribute to different "
        "component roles."
    )
    post_table.paragraph_format.space_before = Pt(4)
    heading(doc, "Joint regression", 2)
    doc.add_paragraph(
        "We jointly estimate the two indicators by ordinary least squares, separately for PLOS ONE and for the "
        "combined Nature and Science sample."
    )
    add_equation(doc)
    doc.add_paragraph(
        "The control vector includes team size (log), institution count (log of one plus the count), "
        "the team proportion of women and its square, and separate categorical controls "
        "for contributor count and the number of active component roles in each category. Contributor counts of ten "
        "or more share one bin. The two active-role counts sum to the total number of recorded CRediT roles. "
        "The main model includes year and primary-field fixed effects. The combined Nature "
        "and Science sample also includes journal fixed effects. We use heteroskedasticity-robust standard errors and "
        "test equality of the two category coefficients within each sample."
    )

    heading(doc, "4.2  Joint task participation and early citation impact", new_page=True)
    doc.add_paragraph(
        "The joint regression included 47,818 PLOS ONE articles and 1,491 Nature and Science articles "
        "(1,267 from Nature and 224 from Science). PLOS ONE and Nature papers were published in 2016–2020, "
        "and the Science papers were published in 2018–2020. Both categories showed joint participation "
        "on 44,370 PLOS ONE papers and 1,442 Nature and Science papers."
    )
    doc.add_paragraph(
        "In the fully adjusted main models, joint participation within Category A was positively associated "
        "with three-year citations in both samples (Table 3, Models 2 and 5). The estimated coefficients were "
        "0.0626 (p = .019) for PLOS ONE and 0.2556 (p = .039) for Nature and Science. For Category B, the "
        "coefficients were 0.0218 (p = .223) and −0.0174 (p = .900), respectively."
    )
    doc.add_paragraph(
        "The estimated differences between the Category A and Category B coefficients were 0.0408 for PLOS ONE "
        "(p = .233) and 0.2730 for Nature and Science (p = .176)."
    )
    add_regression_table(doc, 3, "Joint task participation and three-year citation impact",
                         ("baseline", "main", "field_year"), terms, models)
    table_note(
        doc,
        "OLS estimates with heteroskedasticity-robust standard errors in parentheses. Models (2) and (5) are "
        "the main specifications. Models (3) and (6) absorb field-by-year fixed effects in place of separate year "
        "and field effects. Journal fixed effects apply to the combined Nature and Science sample.",
        stars=True,
    )

    heading(doc, "4.3  Sensitivity analyses", new_page=True)
    doc.add_paragraph(
        "With field-by-year fixed effects, the Category A estimate remained positive in PLOS ONE "
        "(0.0610, p = .022) and in Nature and Science (0.2099, p = .058). The estimates remained positive when "
        "we added the proportion of women and its square separately for each task category (Table 4, Models 3 and 6)."
    )
    doc.add_paragraph(
        "In the common 2018–2020 publication period, the Category A estimate was 0.0379 (p = .240) for PLOS ONE "
        "and 0.3553 (p = .026) for Nature and Science. Thus, the positive direction was consistent across samples, "
        "while statistical precision varied across specifications and publication periods. The estimates describe "
        "associations with early citation impact within the observed samples."
    )
    add_regression_table(doc, 4, "Sensitivity to publication period and category gender composition",
                         ("main", "common", "category_shares"), terms, models, sensitivity=True)
    table_note(
        doc,
        "All models include the full controls and separate year and field fixed effects. The combined Nature and "
        "Science models also include journal fixed effects. The common-period specification restricts both samples "
        "to 2018–2020. The category-share specification adds the proportion of women and its square for each category. "
        "Heteroskedasticity-robust "
        "standard errors are reported in parentheses.",
        stars=True,
    )
    heading(doc, "References for the revised sections", 2)
    doc.add_paragraph(
        "Lin, Y., Frey, C. B., & Wu, L. (2023). Remote collaboration fuses fewer breakthrough ideas. "
        "Nature, 623, 987–991. https://doi.org/10.1038/s41586-023-06767-1",
        style="Source Entry",
    )
    doc.add_paragraph(
        "Lin, Z., Yin, Y., Liu, L., & Wang, D. (2023). SciSciNet: A large-scale open data lake for the science "
        "of science research. Scientific Data, 10, 315. https://doi.org/10.1038/s41597-023-02198-9",
        style="Source Entry",
    )
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
