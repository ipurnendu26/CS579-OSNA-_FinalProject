# Data sources and reproducibility

This repository combines three public-data families:

1. **2010 U.S. Census demographic data** for Chicago-area census block groups.
2. **2020 American Community Survey demographic estimates** for comparable geography and attributes.
3. **Chicago community-area boundaries** from the Chicago Data Portal.

The repository's data and metadata directories preserve the filenames used in the submitted analysis. Before publishing a refreshed result, record the exact table or API query, geography, vintage, download date, and source URL in the associated metadata file.

## Responsible interpretation

Census and ACS measures are estimates of populations and characteristics, not labels for individuals. Network connections represent similarity under this project's selected features and threshold; they do not imply interaction, identity, causation, or official neighborhood membership.

## Reproducing with new data

- Download the desired Census/ACS vintage from the U.S. Census Bureau.
- Download the current community-area boundary file from the Chicago Data Portal.
- Keep raw files immutable and create a new dated processing output.
- Review schema and geographic-code changes before running the scripts.
- Report uncertainty and parameter choices alongside any comparison.
