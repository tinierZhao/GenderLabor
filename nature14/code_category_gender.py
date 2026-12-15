"""Code gender composition of two functional groups using deduplicated contributors."""
from pathlib import Path

import pandas as pd


HERE = Path(__file__).resolve().parent


def load_papers():
    # Recover the DOI key omitted from grouped_input.dta and verify the row order.
    papers = pd.read_stata(HERE.parents[1] / "analysis.dta", convert_categoricals=False)
    papers = papers.loc[
        papers.doi_matches.eq(1) & papers.article.eq(1) & papers.retracted.eq(0)
        & papers.year.between(2016, 2024) & papers.field_id.notna()
        & papers.institution_count.notna() & papers.roles_n.gt(0)
    ].reset_index(drop=True)
    grouped = pd.read_stata(HERE / "grouped_input.dta", convert_categoricals=False)
    common = grouped.columns.intersection(papers.columns)
    pd.testing.assert_frame_equal(grouped[common], papers[common])
    assert papers.doi.is_unique
    grouped.insert(0, "doi", papers.doi)
    grouped["cohort"] = grouped.journal_id.map({1: "PLOS ONE", 2: "Nature + Science", 3: "Nature + Science"})
    assert grouped.cohort.notna().all()
    return grouped.loc[
        grouped.year.between(2016, 2020) & grouped.C3.notna()
        & (grouped.team_m + grouped.team_f).ge(2)
    ].copy()


def main():
    papers = load_papers()
    for group, label in [("g01", "conceptual"), ("g02", "technical")]:
        men, women = papers[f"m_{group}"], papers[f"f_{group}"]
        known = men + women
        papers[f"unknown_{label}"] = papers[f"n_{group}"] - known
        assert papers[f"unknown_{label}"].ge(0).all()
        composition = pd.Series("", index=papers.index)
        composition.loc[men.gt(0) & women.eq(0)] = "M"
        composition.loc[men.eq(0) & women.gt(0)] = "F"
        composition.loc[men.gt(0) & women.gt(0)] = "X"
        papers[f"type_{label}"] = composition
        papers[f"mixed_{label}"] = composition.map({"M": 0, "F": 0, "X": 1})
        assert papers[f"mixed_{label}"].isna().equals(known.eq(0))
        assert (papers.loc[papers[f"w_{group}"].eq(1), f"mixed_{label}"] == 1).all()

    papers["eligible_pair"] = papers.mixed_conceptual.notna() & papers.mixed_technical.notna()
    papers["pair9"] = (papers.type_conceptual + "-" + papers.type_technical).where(papers.eligible_pair, "")
    papers["pair4"] = papers.pair9.str.replace("[MF]", "0", regex=True).str.replace("X", "1", regex=False)
    papers["complete_labels"] = (
        papers.team_n.eq(papers.team_m + papers.team_f)
        & papers.unknown_conceptual.eq(0) & papers.unknown_technical.eq(0)
    )
    columns = [
        "doi", "cohort", "journal_id", "year", "field_id", "C3", "institution_count",
        "team_n", "team_m", "team_f", "n_g01", "m_g01", "f_g01", "r_g01",
        "n_g02", "m_g02", "f_g02", "r_g02", "unknown_conceptual", "unknown_technical",
        "type_conceptual", "type_technical", "mixed_conceptual", "mixed_technical",
        "pair9", "pair4", "eligible_pair", "complete_labels",
    ]
    papers[columns].to_stata(
        HERE / "category_gender.dta", write_index=False, version=118,
        variable_labels={
            "type_conceptual": "Conceptual group: M men only, F women only, X mixed, empty unknown",
            "type_technical": "Technical group: M men only, F women only, X mixed, empty unknown",
            "mixed_conceptual": "Conceptual group: 1 both genders, 0 one gender, missing no known contributor",
            "mixed_technical": "Technical group: 1 both genders, 0 one gender, missing no known contributor",
            "pair9": "Conceptual-technical gender composition, M/F/X",
            "pair4": "Conceptual-technical gender mix, 1 mixed, 0 single gender",
            "eligible_pair": "At least one gender-classified contributor in each group",
            "complete_labels": "Complete inferred gender labels for team and both groups",
        },
    )
    valid = papers.loc[papers.eligible_pair]
    for key in ["pair9", "pair4"]:
        print(pd.crosstab(valid.cohort, valid[key], margins=True).to_string())
    print("Complete-label subset")
    print(pd.crosstab(valid.cohort, valid.complete_labels).to_string())


if __name__ == "__main__":
    main()
