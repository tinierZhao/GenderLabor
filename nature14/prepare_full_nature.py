"""Extend the two functional categories to all fourteen CRediT roles."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from define_groups import ROLE_ORDER, make_counts


ROLE_NAMES = {
    "concept": "研究构思",
    "method": "研究方法",
    "supervise": "监督",
    "admin": "项目管理",
    "draft": "初稿写作",
    "review": "审阅与编辑",
    "visual": "可视化",
    "invest": "调查与实验",
    "analysis": "正式分析",
    "curation": "数据整理",
    "software": "软件",
    "validate": "验证",
    "funding": "经费获取",
    "resources": "资源提供",
}
GROUPS = {
    "g01": ("构思、统筹与表达", [
        "concept", "method", "supervise", "admin", "draft", "review", "visual",
    ]),
    "g02": ("执行、分析与资源支持", [
        "invest", "analysis", "curation", "software", "validate", "funding", "resources",
    ]),
}
CONTROLS = [
    "journal_id", "year", "field_id", "institution_count", "team_n", "team_f", "team_m",
    "roles_n", "novelty", "disruption", "network_valid", "hit10", "C3", "C5",
]


def main():
    mapped = [role for _, roles in GROUPS.values() for role in roles]
    assert sorted(mapped) == sorted(ROLE_ORDER)
    a = pd.read_stata(HERE.parent.parent / "analysis.dta", convert_categoricals=False).set_index("doi")
    a = a.loc[
        a.doi_matches.eq(1) & a.article.eq(1) & a.retracted.eq(0)
        & a.year.between(2016, 2024) & a.field_id.notna()
        & a.institution_count.notna() & a.roles_n.gt(0)
    ]
    assert a.index.is_unique
    records = pd.read_parquet(HERE.parent / "author_role_patterns.parquet")
    fields = {}
    mapping = []
    for group_id, (group_name, roles) in GROUPS.items():
        assigned, female, male, parts, within_mix = make_counts(a, records, roles)
        assert assigned.le(a[[f"n_{role}" for role in roles]].sum(axis=1)).all()
        assert (parts.to_numpy() <= len(roles)).all()
        assert (~within_mix | (female.gt(0) & male.gt(0)).to_numpy()).all()
        for prefix, values in zip(("n", "f", "m", "r", "w"),
                                  (assigned, female, male, parts, within_mix)):
            fields[f"{prefix}_{group_id}"] = np.asarray(values, dtype=np.int16)
        mapping.extend(
            {"group_id": group_id, "group": group_name, "role": role, "credit_role": ROLE_NAMES[role]}
            for role in roles
        )
    pd.DataFrame(mapping).to_csv(HERE / "role_map.csv", index=False, encoding="utf-8-sig")
    input_data = pd.concat([a[CONTROLS], pd.DataFrame(fields, index=a.index)], axis=1)
    input_data.to_stata(HERE / "grouped_input.dta", write_index=False, version=118)
    print(f"{len(input_data):,} eligible articles, all 14 roles mapped to two author-deduplicated groups.")


if __name__ == "__main__":
    main()
