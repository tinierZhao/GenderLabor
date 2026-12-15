"""Place the full two-group Stata estimates side by side."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def main():
    rows = pd.concat([pd.read_csv(HERE / f"grouped_{g}.csv", na_values=".") for g in (1, 2)])
    keys = ["group_id", "outcome", "exposure", "spec"]
    assert len(rows) == 48 and not rows.duplicated([*keys, "cohort"]).any()
    fields = ["n", "n_low", "n_high", "estimate", "se", "ci_low", "ci_high", "p"]
    combined = rows.pivot(index=keys, columns="cohort", values=fields)
    combined.columns = [f"{'plos' if g == 1 else 'ns'}_{field}" for field, g in combined.columns]
    result = combined.reset_index()
    labels = pd.read_csv(HERE / "role_map.csv").set_index("group_id").groupby(level=0).group.first()
    result.insert(1, "task_group", result.group_id.map(labels))
    result["same_sign"] = result.plos_estimate * result.ns_estimate > 0
    result["both_nominal_sig"] = result.plos_p.lt(.05) & result.ns_p.lt(.05)
    result.to_csv(HERE / "nature14_results.csv", index=False, encoding="utf-8-sig")
    print(result[["task_group", "outcome", "spec", "plos_n", "plos_n_low", "plos_estimate",
                  "plos_p", "ns_n", "ns_n_low", "ns_estimate", "ns_p"]].to_string(
        index=False, float_format=lambda x: f"{x:.5g}"
    ))


if __name__ == "__main__":
    main()
