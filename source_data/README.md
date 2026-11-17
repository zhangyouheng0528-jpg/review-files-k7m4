# Source data for the O2 candidate comparison

This is a secondary comparison of published candidate assessments and released trigger records. It does not reanalyse detector strain or estimate population detection efficiency.

## Sources and scope

- Abbott et al. (2019), GWTC-1, O2 entries in Tables I–II and published probabilities in Table IV: [original catalogue](https://doi.org/10.1103/PhysRevX.9.031040).
- Venumadhav et al. (2020), Tables I–III: [external analysis](https://doi.org/10.1103/PhysRevD.101.083030).
- LIGO Scientific Collaboration and Virgo Collaboration (2020), trigger files and documentation: [public release](https://dcc.ligo.org/LIGO-P1900392/public).

The union contains 33 candidates: 19 official O2 catalogue rows and 20 external rows, with six shared names. The figure displays all 20 external rows. The other 13 remain in the inventory with reporting or coverage statuses.

## Files

| File | Contents |
|---|---|
| candidate_inventory.csv | All 33 candidates, publication values, operational associations, raw file names and zero-based row indices |
| figure1_source.csv | The complete 20-row external series used in Figure 1 |
| association_window_check.csv | Counts of public output entries within each of five windows around each external reference time, for each pipeline |
| published_value_crosscheck.csv | All 26 available official FAR values or upper bounds, corresponding file values and exact rounding allowances |
| previously_catalogued_probability_comparison.csv | Published probabilities for the six events in Table 1, including bounds and missing-value states |
| raw_file_inventory.csv | Names, trigger counts, sizes and SHA-256 checksums for the four input files |
| analysis_summary.json | Inventory counts, group counts, window stability, software versions and analysis limits |

Fields prefixed `pycbc_` or `gstlal_` identify the source pipeline. `published_far` and `published_pastro` are transcribed publication values; `false_alarm_rate` is a value from the released output. FAR units are years⁻¹. `external_pastro` retains reported values, lower bounds and the explicit unestimated status. External detector SNRs are square roots of the squared SNR values printed in the external tables. Template masses in released records describe search templates, not posterior estimates of source parameters. Empty numeric fields are not zeros.

## Association and verification

External reference times are Hanford linear-free template times. A released entry is associated by a Hanford end time within 0.05 seconds; Livingston is used if Hanford is absent. Catalogue-only UTC times, rounded to 0.1 seconds, use a 0.15-second window after conversion to GPS time. Every observed association is unique. The five external-series checks use 0.02, 0.05, 0.1, 0.5 and 1 second, and return unchanged presence/absence counts. These associations identify nearby released records, not independent detections.

Publication checks use half a unit in the last printed digit as the rounding allowance. A point value must agree within that allowance; a bound is checked at its printed endpoint plus the allowance. All 26 checks pass. Bounds remain bounds, rather than being replaced with point estimates.

Raw inputs are supplied in `../inputs/`. The [input manifest](../input_manifest.json) gives their sizes and SHA-256 checksums. Run the [reproduction instructions](../README.md) to verify the inputs and regenerate the tables and figure. The special GW170608 outputs are retained for the complete official inventory; that event has no external-series assessment.

## Reading the figure

Panel a plots released FAR values. Values below 0.00001 per year use left-facing markers; unmodified values remain in the CSV. P and G indicate no output entry within the association window. Panel b plots external published probabilities; right-facing markers retain the >0.99 bounds. S1–S8 follow Table III order. The two panels use method-dependent quantities with different meanings. The comparisons are descriptive and do not provide a common measure of search performance.
