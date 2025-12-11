"""
CS 579 Final Project - Part 3: Geographic Mapping and Visualization
Creates spatial visualizations of network communities on Chicago map.
"""

import pandas as pd
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Project paths
project_root = Path(__file__).resolve().parents[1]
input_data = project_root / 'output' / 'data_processed' / 'citywide'
input_network = project_root / 'output' / 'data_processed' / 'network'
shapefile_dir = project_root / 'data' / 'shapefiles'
output_viz = project_root / 'output' / 'visualizations' / 'maps'
output_viz.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 3: GEOGRAPHIC MAPPING AND VISUALIZATION")
print("="*80)

# =============================================================================
# LOAD DATA
# =============================================================================

print("\n1. Loading Data...")

# Load block group data
df_blockgroups = pd.read_csv(input_data / 'chicago_citywide_blockgroups.csv')
print(f"  Loaded {len(df_blockgroups)} block groups")

# Load community assignments (network outputs may not exist yet)
if (input_network / 'community_assignments_citywide.csv').exists():
    df_communities = pd.read_csv(input_network / 'community_assignments_citywide.csv')
    print(f"  Loaded community assignments from {input_network / 'community_assignments_citywide.csv'}")
else:
    # Fallback: use CA_Number as a proxy 'Community' so mapping can proceed
    df_communities = df_blockgroups[['GEO_ID', 'CA_Number']].copy()
    df_communities = df_communities.rename(columns={'CA_Number': 'Community'})
    print("  Warning: community assignments file not found. Using CA_Number as fallback 'Community'.")

# Load centrality metrics (optional)
centrality_path = project_root / 'output' / 'analysis' / 'network' / 'centrality_metrics_citywide.csv'
if centrality_path.exists():
    df_centrality = pd.read_csv(centrality_path)
    print(f"  Loaded centrality metrics from {centrality_path}")
else:
    # Create placeholder centrality metrics (zeros) to avoid breaking merge
    df_centrality = df_blockgroups[['GEO_ID']].copy()
    df_centrality['degree_centrality'] = 0.0
    df_centrality['betweenness'] = 0.0
    print("  Warning: centrality metrics not found. Using placeholder zeros.")

# =============================================================================
# LOAD SHAPEFILES
# =============================================================================

print("\n2. Loading Shapefiles...")

# NOTE: You only have Chicago Community Areas shapefile
# Block group geometries are not required for CA-level mapping

try:
    # Load Community Areas shapefile
    gdf_cas = gpd.read_file(shapefile_dir / 'chicago_community_areas.shp')
    print(f"  Loaded CA shapefile: {len(gdf_cas)} features")
    
    # Ensure CRS is WGS84 for consistency
    if gdf_cas.crs != 'EPSG:4326':
        gdf_cas = gdf_cas.to_crs('EPSG:4326')
    
    shapefiles_available = True
    
    # Note: Block group shapefile not available
    # We'll work with CA-level aggregation only
    print("  Note: Block group shapefile not available - using CA-level aggregation")
    gdf_bgs = None
    
except Exception as e:
    print(f"  Warning: Could not load shapefiles ({e})")
    print("  Please ensure chicago_community_areas.shp is in data/shapefiles/")
    shapefiles_available = False

if not shapefiles_available:
    print("\nSkipping geographic visualization (shapefiles not available)")
    print("="*80)
    exit(0)

# =============================================================================
# MERGE DATA WITH GEOMETRIES (CA-LEVEL ONLY)
# =============================================================================

print("\n3. Aggregating Data to CA Level...")

# Since we don't have block group shapefile, aggregate to CA level
df_merged = df_blockgroups.merge(df_communities, on='GEO_ID', how='left')
df_merged = df_merged.merge(df_centrality[['GEO_ID', 'degree_centrality', 'betweenness']], 
                            on='GEO_ID', how='left')

# Aggregate to CA level
ca_summary = df_merged.groupby('CA_Number').agg({
    'Total_Pop_2010': 'sum',
    'Total_Pop_2020': 'sum',
    'Median_HH_Income': 'median',
    'Community': lambda x: x.mode()[0] if len(x) > 0 else -1,
    'degree_centrality': 'mean',
    'betweenness': 'mean'
}).reset_index()

print(f"  Aggregated to {len(ca_summary)} Community Areas")

# Merge CA summary with shapefile
# Note: Adjust the merge key based on your shapefile's column name
# Common names: 'area_num', 'area_numbe', 'community', 'CA_NUM'
ca_col_in_shapefile = None
for col in gdf_cas.columns:
    if 'AREA' in col.upper() and ('NUM' in col.upper() or col.upper() in ['AREA', 'CA']):
        ca_col_in_shapefile = col
        break

if ca_col_in_shapefile is None:
    print(f"  Warning: Could not auto-detect CA number column")
    print(f"  Available columns in shapefile: {list(gdf_cas.columns)}")
    ca_col_in_shapefile = gdf_cas.columns[0]  # Use first column as fallback

print(f"  Using '{ca_col_in_shapefile}' to merge with CA_Number")

# Ensure both are numeric for merging
gdf_cas[ca_col_in_shapefile] = pd.to_numeric(gdf_cas[ca_col_in_shapefile], errors='coerce')
ca_summary['CA_Number'] = pd.to_numeric(ca_summary['CA_Number'], errors='coerce')

gdf_cas_merged = gdf_cas.merge(ca_summary, left_on=ca_col_in_shapefile, 
                                right_on='CA_Number', how='left')

print(f"  Merged {len(gdf_cas_merged)} CAs with data")

# =============================================================================
# VISUALIZATION 1: COMMUNITIES ON MAP
# =============================================================================

print("\n4. Creating CA-Level Summary Map only (block-group visuals removed)")

print("  Note: Block-group level visualizations were removed since block-group shapefile is not available.")
print("  Creating only the CA-level summary map using aggregated data and CA shapefile.")

# =============================================================================
# VISUALIZATION 4: CA-LEVEL SUMMARY MAP
# =============================================================================

print("\n7. Creating CA-Level Summary Map...")

fig, ax = plt.subplots(1, 1, figsize=(14, 18))

# Plot CAs colored by dominant community
gdf_cas_merged.plot(column='Community', ax=ax, legend=False,
                    cmap='tab20', edgecolor='black', linewidth=1.0, alpha=0.7)

# Add CA labels using the detected CA column
for idx, row in gdf_cas_merged.iterrows():
    centroid = row.geometry.centroid
    label_val = row.get(ca_col_in_shapefile, None)
    try:
        label_text = str(int(label_val)) if pd.notna(label_val) else ''
    except Exception:
        label_text = str(label_val)
    ax.text(centroid.x, centroid.y, label_text, 
            fontsize=8, ha='center', va='center', fontweight='bold')

ax.set_title('Dominant Network Community by Community Area\nChicago', 
             fontsize=18, fontweight='bold', pad=20)
ax.axis('off')

plt.tight_layout()
plt.savefig(output_viz / 'ca_communities_map_chicago.png', dpi=300, bbox_inches='tight')
plt.close()
print("  Saved: ca_communities_map_chicago.png")

print("\n" + "="*80)
print("GEOGRAPHIC MAPPING COMPLETE!")
print(f"Maps saved to: {output_viz}")
print("="*80)
