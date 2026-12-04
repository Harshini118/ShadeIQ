# Stakeholder requirements

These three stakeholders are **hypothetical portfolio personas**, not clients. No stakeholder interview, deployment adoption or commercial impact is claimed.

## Beauty retailer assortment manager

Objective: review assortment breadth before selecting lines for closer evaluation. Questions: which lines have many shades, and do those counts extend across the spectrum? Decisions: shortlist lines for a current inventory audit, customer research and wear testing. Required data: source-scoped product observations, valid hex, brand, market and provenance; sales/demand would be needed for buying decisions. KPIs: all six, emphasizing shades/line, coverage and balance. Dashboard: global filters, comparable product table, downloadable CSV and clear denominators. Visuals: product bars, swatch spectra and count-versus-span scatter. Potential action: investigate sparse bins in shortlisted lines. Limitations: historical swatches and incomplete samples cannot justify purchasing quantities or demand claims.

## Product strategy analyst

Objective: distinguish assortment size from digital breadth in competitor benchmarking. Questions: do equally sized lines have different spans, and which categories are concentrated? Decisions: choose competitor products for formulation, undertone and naming review. Required data: product identity within source, swatches, naming categories and collection date; actual formulation and user tests are absent. KPIs: N, P, N/P, coverage, balance. Dashboard: selected brands/lines, spans, sparse/absent bins and report export. Visuals: scatterplot, selected-line bars, naming heatmap. Potential action: audit naming consistency and current undertone representation. Limitations: arbitrary bin boundaries, manually interpreted categories, no causal conclusions.

## Global market research manager

Objective: understand differences in the sampled international assortments without treating a convenience sample as a national market census. Questions: how do the May 2018 samples differ, and what further evidence is required? Decisions: prioritize future country-specific assortment research and localized stakeholder questions. Required data: 2018 group-to-market mapping, source methods, product scope, data-quality evidence; representative local inventory/customer data would be needed for market sizing. KPIs: N, B, P, coverage, balance, with sample sizes shown. Dashboard: 2018 market table/chart, source selection and methodology. Visuals: market mean HSL chart with full sample table; product spectra for follow-up. Potential action: design a comparable multi-market research plan. Limitations: no population inference, no translation/localization performance measures, no direct 2018-to-2021 trend.

## Requirements traceability

Test names below refer to real pytest functions; related parameterized cases expand the executed count. SQL names map directly to files in sql/.

| Business question | KPI / diagnostic | SQL | Dashboard | Validation |
|---|---|---|---|---|
| 1. Largest shade ranges | N, N/P, per-line sizes | brand_rankings; product_comparison; brand_product_leaders | Overview ranking, Competitive bars/leader table | test_manual_six_kpis; test_comparison_export_known_values |
| 2. Size versus breadth | Span, coverage, balance | product_comparison | Competitive scatter and selected lines | test_single_product_known_metrics; test_comparison_export_known_values |
| 3. Distribution | Coverage, balance, bin shares | shade_distribution; kpis | Overview bars, Spectrum histogram | test_manual_bin_percentages; test_bin_boundaries |
| 4. Narrow lines | Span, >=5 valid minimum | narrow_products | Competitive expander | test_all_analytical_sql_runs_on_empty; test_comparison_export_known_values; reconciliation export_span checks |
| 5. International samples | N, B, P and mean HSL | market_comparison; source_summary; retailer_summary | 2018 market table/chart, provenance | test_actual_source_counts; test_dataset_filter_reset_and_empty; pipeline source audits |
| 6. Sparse portions | Per-line bin count/share | sparse_bins | Competitive investigation table | test_sparse_bin_denominators; test_filtered_total |
| 7. Naming differences | Within-bin annotated share | naming_patterns | Spectrum naming heatmap | test_category_join_aggregates_repeated_swatch; reconciliation naming_count/naming_percent checks |
| 8. Retail assortment follow-up | All six + source quality | kpis; data_quality; product_comparison | Evidence into decisions, Quality page | test_fixture_reconciliation; test_relational_join_integrity; test_real_reconciliation_report_passes |

Acceptance: four functioning pages; consistent global filters and reset; truthful empty states; six documented KPIs; at least ten meaningful SQL files powering views; original attribution; raw/clean audit; independent reconciliation; hand-known tests; reproducible Mac setup; no fabricated impact, demand, screenshots or manual user verification.
