"""Independent pandas-vs-SQL expected/actual checks, including filtered exports."""

import io
import json
import math
import pandas as pd
from src.config import BINS, REPORTS
from src.database import Analytics
from src.metrics import pandas_kpis, filter_data, comparison_csv


def equivalent(a, b):
    if pd.isna(a) and pd.isna(b):
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-9)
    except (TypeError, ValueError):
        return a == b


def reconcile(frame):
    checks = []

    def check(scope, metric, expected, actual):
        checks.append(
            dict(
                scope=scope,
                metric=metric,
                expected=None if pd.isna(expected) else expected,
                actual=None if pd.isna(actual) else actual,
                passed=bool(equivalent(expected, actual)),
            )
        )

    scopes = {"combined": frame, "empty": frame.iloc[:0]}
    scopes.update({s: g for s, g in frame.groupby("source_id")})
    if len(frame):
        scopes["single_brand"] = filter_data(frame, brands=[frame.brand_id.iloc[0]])
        scopes["single_product"] = filter_data(
            frame, products=[frame.product_id.iloc[0]]
        )
        scopes["lightness_40_60"] = filter_data(
            frame, bounds=(40, 60), include_missing=False
        )
    for scope, subset in scopes.items():
        engine = Analytics(subset)
        actual = engine.query("kpis").iloc[0]
        for metric, expected in pandas_kpis(subset).items():
            check(scope, metric, expected, actual[metric])
        distribution = engine.query("shade_distribution")
        counts = subset.lightness_bin.value_counts().reindex(BINS, fill_value=0)
        for row in distribution.itertuples():
            check(scope, f"bin_count:{row.bin}", int(counts[row.bin]), row.shades)
            check(
                scope,
                f"bin_percent:{row.bin}",
                100 * counts[row.bin] / counts.sum() if counts.sum() else None,
                row.percent,
            )
        for row in engine.query("data_quality").itertuples():
            g = subset[subset.source_id.eq(row.source_id)]
            for metric, expected in [
                ("missing_word_names", g.shade_name.isna().sum()),
                ("unavailable_hex", g.hex.isna().sum()),
                ("missing_lightness", g.hsl_lightness.isna().sum()),
                ("exact_repeat_members", g.exact_repeat_flag.sum()),
                ("candidate_repeat_members", g.candidate_repeat_flag.sum()),
            ]:
                check(
                    scope,
                    f"{row.source_id}:{metric}",
                    int(expected),
                    getattr(row, metric),
                )
        naming = engine.query("naming_patterns")
        annotated = subset[
            (subset.collection_year == 2021)
            & subset.categories.notna()
            & subset.lightness_bin.notna()
        ]
        memberships = {}
        denominators = annotated.groupby("lightness_bin").size().to_dict()
        for record in annotated.itertuples():
            for category in set(part.strip() for part in record.categories.split(",")):
                key = (record.lightness_bin, category)
                memberships[key] = memberships.get(key, 0) + 1
        check(scope, "naming_group_count", len(memberships), len(naming))
        for row in naming.itertuples():
            expected = memberships[(row.lightness_bin, row.category)]
            check(
                scope,
                f"naming_count:{row.lightness_bin}:{row.category}",
                expected,
                row.memberships,
            )
            check(
                scope,
                f"naming_percent:{row.lightness_bin}:{row.category}",
                100 * expected / denominators[row.lightness_bin],
                row.percent_within_bin,
            )
        exported = pd.read_csv(
            io.BytesIO(comparison_csv(engine.query("product_comparison")))
        )
        for row in exported.itertuples():
            g = subset[subset.product_id.eq(row.product_id)]
            check(scope, f"export_shades:{row.product_id}", len(g), row.shades)
            check(
                scope,
                f"export_span:{row.product_id}",
                g.hsl_lightness.max() - g.hsl_lightness.min(),
                row.lightness_span,
            )
            expected = pandas_kpis(g)
            for metric in ["category_coverage", "balance"]:
                check(
                    scope,
                    f"export_{metric}:{row.product_id}",
                    expected[metric],
                    getattr(row, metric),
                )
        check(scope, "export_total", len(subset), int(exported.shades.sum()))
        engine.close()
    return pd.DataFrame(checks)


def write_reconciliation(frame, audits=None):
    report = reconcile(frame)
    if audits:
        report = pd.concat([report, pd.DataFrame(audits)], ignore_index=True)
    REPORTS.mkdir(exist_ok=True)
    report.to_csv(REPORTS / "reconciliation.csv", index=False)
    (REPORTS / "reconciliation_summary.json").write_text(
        json.dumps(
            dict(
                checks=len(report),
                passed=int(report.passed.sum()),
                failed=int((~report.passed).sum()),
            ),
            indent=2,
        )
    )
    return report
