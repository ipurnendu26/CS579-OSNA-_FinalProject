OSNA Final Project — workspace placeholder files

Structure created/verified by the assistant:

- `code/` — contains six placeholder Python scripts for each project stage.
- `data/` — existing folders detected: `ACS/` and `Decinnel/` (left unchanged).
- `data/shapefiles/` — created for shapefile inputs (place your `.shp` and associated files here).
- `data/crosswalks/` — created for crosswalk CSVs (e.g., `blockgroup_to_ca_crosswalk.csv`).
- `output/` — created with `data_processed/`, `visualizations/`, and `analysis/reports/` subfolders.

Notes:
- I did not rename or duplicate existing `ACS/` or `Decinnel/` directories. If you want them standardized to `acs/` and `decennial/`, tell me and I can rename or copy them.
- Each `code/*.py` file is a minimal placeholder. I can populate them with real loading, processing, and plotting code if you want.

Next steps (pick one):
- Fill in `code/01_load_and_prep_citywide_data.py` to read the existing CSVs in `data/ACS/` and `data/Decinnel/`.
- Add shapefiles into `data/shapefiles/` and crosswalk CSV into `data/crosswalks/`.
- Run a sample processing pipeline and save outputs into `output/`.
