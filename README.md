# Reproducing the LIGO O2 comparison

This package reproduces the six source tables and Figure 1 accompanying *What Scientific Success Can Justify*. It associates published candidate times with released search outputs and preserves each search's reported statistics. It does not analyze detector strain, rerun a search, or estimate detection efficiency.

## Run

With Python and the dependencies installed, run these commands from the directory containing this README:

```text
python -m pip install -r requirements.txt
python reproduce.py --output results
```

The supplied input files are sufficient; no network download is required for the analysis. The scripts use paths relative to their own location or explicit command-line arguments. Existing nonempty output directories are rejected. Choose a new output directory for a repeat run.

The checked environment was Python 3.12.14, NumPy 2.5.3, h5py 3.16.0 and Matplotlib 3.11.2. The requirements file records those library versions. The figure uses Arial, with DejaVu Sans as a fallback; font availability can affect image rendering across systems.

## Inputs and sources

The four HDF5 files in `inputs/` are unchanged copies of the O2 and special GW170608 search outputs from the [GWTC-1 search-output release](https://dcc.ligo.org/LIGO-P1900392/public), credited to the LIGO Scientific Collaboration and Virgo Collaboration (2020). `input_manifest.json` gives their sizes and SHA-256 checksums. Checksums are verified before analysis. The O1 files from that release are not used here.

Published numerical entries are transcribed in `analyse_o2.py`. Their sources have distinct roles:

| Source | Input and use |
| --- | --- |
| [Abbott et al. (2019), GWTC-1](https://doi.org/10.1103/PhysRevX.9.031040), Table I | Eight O2 events, dates, times and PyCBC/GstLAL FARs; 15 nonmissing FAR entries are checked against the released files. |
| GWTC-1, Table II | Eleven O2 marginal triggers, dates, times and the printed FAR of the reporting search; these supply the other 11 FAR checks. |
| GWTC-1, Table IV, Astrophysical columns | Published PyCBC and GstLAL probabilities for the six cataloged events also assessed by the external search. |
| [Venumadhav et al. (2020)](https://doi.org/10.1103/PhysRevD.101.083030), Tables I–III | All 20 external reference times, probabilities and bounds; Table I supplies the six shared-event entries, Table II six additional candidates, and Table III eight subthreshold candidates. |
| Four released HDF5 files | Search-specific FARs, detector times and other output fields used in the declared time-window associations. |

The 26 FAR comparisons comprise 15 printed point values and 11 upper bounds. Each row of `published_value_crosscheck.csv` includes `source_table`, identifying GWTC-1 Table I or Table II. In Table I, the `pipeline` field selects the PyCBC or GstLAL FAR column. Table II has one FAR column and a separate Search column naming the pipeline. For a point value, agreement means a difference no greater than half a unit in its last printed digit. For an upper bound, the released value must not exceed the printed endpoint plus that rounding allowance. Upper bounds are checked one-sidedly. Rerunning the code checks the calculations against the declared transcriptions; it does not independently read or verify the source PDFs.

## Outputs and checks

`results/source_data/` contains the six CSV tables and an analysis summary. `results/figures/` contains PNG, PDF and SVG versions of Figure 1 and its plotting metadata. `results/reproduction_checks.json` reports the row counts and checks every field and the row order against the reference tables supplied in [source_data/](source_data/README.md). The version of [Figure 1](figures/figure1_o2_candidate_assessments.png) used in the manuscript is included for comparison.

| Table | Rows |
| --- | ---: |
| `candidate_inventory.csv` | 33 |
| `figure1_source.csv` | 20 |
| `previously_catalogued_probability_comparison.csv` | 6 |
| `published_value_crosscheck.csv` | 26 |
| `association_window_check.csv` | 200 |
| `raw_file_inventory.csv` | 4 |

The analysis checks unique associations in the declared windows, all 26 FAR comparisons, and the stability of entry-presence counts for the external candidates across five windows. The tables distinguish an entry absent from a search output, a probability not reported in the catalog and a probability the external search could not reliably estimate. The original source products remain read-only.

To use an alternative location for the same checked inputs or reference tables:

```text
python reproduce.py --raw-dir path/to/inputs --reference-dir path/to/reference_tables --output another_results
```

An unavailable reference directory is reported as such; it is not counted as a passed reference comparison. Input checksums and the internal analysis checks still run. The [source-data guide](source_data/README.md) explains the time windows and the statistics and gives the [published probabilities for the six shared events](source_data/previously_catalogued_probability_comparison.csv).

## Data provenance

The numerical analysis uses public GWTC-1 trigger products prepared by the LIGO Scientific Collaboration and Virgo Collaboration and distributed through the [LIGO Document Control Center, release P1900392](https://dcc.ligo.org/LIGO-P1900392/public). Cite the 2020 release documentation and [the GWTC-1 catalog](https://doi.org/10.1103/PhysRevX.9.031040) when using these inputs.

The manuscript also discusses the public O1/O2 strain release documented by [Abbott et al. (2021)](https://doi.org/10.1016/j.softx.2021.100658). GWOSC provides [acknowledgement guidance for use of its resources](https://gwosc.org/acknowledgement/). The inputs processed by this package are the DCC search outputs identified above; the package does not process strain data or reproduce the upstream searches.
