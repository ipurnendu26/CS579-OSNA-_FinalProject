# Chicago Neighborhood Similarity Networks

A reproducible network-science study of demographic similarity across Chicago census block groups. The project converts Census/ACS attributes into similarity graphs, examines how those graphs changed between 2010 and 2020, and compares multiple community-detection methods.

## What this project demonstrates

- Geospatial data preparation with GeoPandas and Shapely
- Similarity-network construction from demographic features
- Graph analysis with NetworkX
- Louvain, hierarchical, and minimum-spanning-tree community detection
- Cross-year comparison and validation against Chicago community areas
- Reproducible, script-based analysis with saved reports and figures

## Verified results from the committed analysis

| Measure | Result |
|---|---:|
| Census block groups | 3,994 |
| Chicago community areas | 77 |
| Louvain communities | 4 |
| 2010 similarity edges | 1,434,863 |
| 2020 similarity edges | 1,161,048 |
| Edge-count change | -19.1% |
| MST agreement with Louvain | ARI 0.666; NMI 0.667 |
| Hierarchical agreement with Louvain | ARI 0.002; NMI 0.007 |

These are descriptive results for the checked-in data and the configured similarity threshold of 0.82. The large difference between the comparison methods is an important limitation: it shows that the inferred community structure is method-sensitive and should not be treated as a definitive map of Chicago neighborhoods.

## Repository structure

```text
data/       source, intermediate, and processed data
scripts/    numbered stages of the analysis pipeline
output/     generated figures, tables, and reports
main.py     pipeline orchestrator
```

Run the complete workflow:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Use `python main.py --help` to see stage-selection and execution options.

## Data provenance

The analysis uses U.S. Census Bureau demographic data for 2010, American Community Survey data for 2020, and Chicago community-area boundaries. Source metadata committed alongside the datasets records the original filenames and preparation stages. See [DATA_SOURCES.md](DATA_SOURCES.md) before reusing or refreshing the data.

## Method outline

1. Clean and align demographic attributes across years.
2. join block-group geometries with demographic features.
3. Calculate pairwise demographic similarity.
4. Create thresholded similarity networks.
5. measure structural change between 2010 and 2020.
6. Detect and compare communities.
7. Export figures, validation tables, and narrative reports.

## Limitations

- Results depend on feature selection, normalization, missing-value treatment, and the 0.82 threshold.
- Administrative community areas are only one possible reference partition.
- Agreement scores compare partitions; they do not establish causal explanations or social boundaries.
- Census and ACS estimates have different collection designs and uncertainty.
- The checked-in outputs are a research snapshot, not a live monitoring system.

## License

Code is available under the [MIT License](LICENSE). Source datasets remain subject to their publishers' terms and attribution requirements.
