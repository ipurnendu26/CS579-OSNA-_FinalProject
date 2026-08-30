OSNA Final Project (CS 579) — Chicago Community Area Network Analysis

This repo builds a citywide similarity network of Chicago block groups, assigns Community Areas (CAs), and produces clustering, mapping, temporal change, and reporting outputs.

## Quick Start
- Install Python 3.10+ and required packages (pandas, geopandas, numpy, matplotlib, seaborn, scikit-learn, networkx).
- Place inputs:
	- Decennial CSVs in `data/decennial/`
	- ACS 2019 5-year tables in `data/ACS/`
	- CA shapefile components in `data/shapefiles/chicago_community_areas.*`
	- Blockgroup→CA crosswalk (or generate via script) in `data/crosswalks/blockgroup_to_ca_crosswalk.csv`
- Run the full pipeline: `python main.py`
	- Options: `--skip-crosswalk`, `--start-from N`, `--only N`

## Pipeline (code/)
0. `00_create_blockgroup_ca_crosswalk.py` — build blockgroup→CA crosswalk (uses decennial data heuristic or shapefile join if available).
1. `01_load_and_prep_citywide_data.py` — load decennial + ACS, assign CAs, create blockgroup and CA-level aggregates.
2. `02_network_analysis_citywide.py` — compute similarity matrix, build graph (threshold=0.82), centralities, community detection, readable exports.
3. `03_geographic_mapping.py` — CA-level mapping visuals.
4. `04_alternative_clustering.py` — hierarchical/MST clustering comparisons.
5. `05_temporal_analysis.py` — 2010 vs 2020 change analysis.
6. `06_generate_final_report.py` — aggregate results into a report.
7. `main.py` — orchestrates all steps above.

## Data Layout
- `data/ACS/` — ACS 2019 5-year CSVs (income, poverty, education, employment, race/ethnicity, housing).
- `data/decennial/` — 2010/2020 decennial CSVs (P1, P2, SF1 P5).
- `data/shapefiles/` — CA shapefile (`chicago_community_areas.shp` and sidecars).
- `data/crosswalks/` — `blockgroup_to_ca_crosswalk.csv` (columns: `GEO_ID,CA_Number,CA_Name`).

## Outputs
- `output/data_processed/citywide/` — blockgroup and CA aggregates.
- `output/data_processed/network/` — similarity matrices, graph exports (CSV/GraphML/GEXF), community assignments, centralities.
- `output/visualizations/` — network and map PNGs.
- `output/analysis/` — clustering comparisons, reports.

## Notes
- Large generated artifacts in `output/` are git-ignored; re-run the pipeline to regenerate.
- Louvain communities require `python-louvain`; otherwise connected components are used.
- Similarity threshold is fixed at 0.82 (per latest run).

## Running individual steps
- Any step: `python code/0X_script_name.py`
- Full run with options: `python main.py --help`

## Repo URL
`https://github.com/ipurnendu26/CS579-OSNA-_FinalProject.git`


## Portfolio relevance

This project demonstrates an analytical workflow beyond a single notebook:

- Multi-source census and geospatial data preparation
- Reproducible command-line pipeline orchestration
- Similarity-network construction and threshold analysis
- Centrality and community-detection analysis
- Alternative clustering comparisons
- Geographic mapping and temporal change analysis
- Automated reporting outputs

## Environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\Activate.ps1   # Windows PowerShell
pip install -r requirements.txt
python main.py
```

## Data provenance and reproducibility

The analysis relies on public Census/ACS tables and Chicago geographic boundary data. Source URLs, table identifiers, geographic levels, years, and licenses should be recorded alongside each input before publishing results.

Large network graphs, matrices, and processed tables are reproducible pipeline artifacts and are excluded from Git. Representative maps and charts remain available for portfolio review.

## Analytical validation

Network and clustering conclusions should be interpreted with sensitivity analysis across:

- Similarity thresholds
- Feature scaling and weighting
- Missing-data handling
- Community-detection randomness
- Geographic aggregation
- Census-year comparability

A future release should include automated fixture tests, a compact sample dataset, and a metric summary comparing clustering stability and community agreement.
