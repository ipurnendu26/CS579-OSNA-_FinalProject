"""
CS 579 Final Project - Part 1: Citywide Data Loading and CA Integration
Loads decennial and ACS data for all Cook County (Chicago) block groups
and integrates Community Area assignments.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Project structure
project_root = Path(__file__).resolve().parents[1]
decennial_dir = project_root / 'data' / 'decennial'
acs_dir = project_root / 'data' / 'acs'
output_dir = project_root / 'output' / 'data_processed' / 'citywide'
output_dir.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 1: CITYWIDE DATA LOADING AND CA INTEGRATION")
print("="*80)

# =============================================================================
# LOAD DECENNIAL CENSUS DATA (2010 & 2020)
# =============================================================================

def load_decennial_data():
    """Load 2010 and 2020 decennial census data for all Cook County."""
    print("\n1. Loading Decennial Census Data...")
    
    # 2010 Data
    df_2010_p1 = pd.read_csv(decennial_dir / 'DECENNIALPL2010.P1-Data.csv', dtype=str)
    df_2010_p5 = pd.read_csv(decennial_dir / 'DECENNIALSF12010.P5-Data.csv', dtype=str)
    
    # 2020 Data
    df_2020_p1 = pd.read_csv(decennial_dir / 'DECENNIALPL2020.P1-Data.csv', dtype=str)
    df_2020_p2 = pd.read_csv(decennial_dir / 'DECENNIALPL2020.P2-Data.csv', dtype=str)
    
    # Remove header rows
    for df in [df_2010_p1, df_2010_p5, df_2020_p1, df_2020_p2]:
        df.drop(df[df['GEO_ID'] == 'GEO_ID'].index, inplace=True)
    
    print(f"  2010 P1: {df_2010_p1.shape}")
    print(f"  2010 P5: {df_2010_p5.shape}")
    print(f"  2020 P1: {df_2020_p1.shape}")
    print(f"  2020 P2: {df_2020_p2.shape}")
    
    return df_2010_p1, df_2010_p5, df_2020_p1, df_2020_p2

# =============================================================================
# LOAD ACS DATA (All 6 tables)
# =============================================================================

def load_acs_data():
    """Load ACS 5-year estimates for all Cook County."""
    print("\n2. Loading ACS 2019 5-Year Estimates...")
    
    acs_files = {
        'income': 'ACSDT5Y2019.B19013-Data.csv',
        'poverty': 'ACSDT5Y2019.B17010-Data.csv',
        'education': 'ACSDT5Y2019.B15003-Data.csv',
        'employment': 'ACSDT5Y2019.B23025-Data.csv',
        'race_ethnicity': 'ACSDT5Y2019.B03002-Data.csv',
        'housing': 'ACSDT5Y2019.B25003-Data.csv'
    }
    
    acs_dfs = {}
    for key, filename in acs_files.items():
        df = pd.read_csv(acs_dir / filename, dtype=str)
        df.drop(df[df['GEO_ID'] == 'GEO_ID'].index, inplace=True)
        acs_dfs[key] = df
        print(f"  {key}: {df.shape}")
    
    return acs_dfs

# =============================================================================
# CA ASSIGNMENT AND INTEGRATION (Extension 2)
# =============================================================================

def assign_community_areas(geo_ids):
    """
    Assign Community Area IDs to block groups using official crosswalk file.
    
    Args:
        geo_ids: List of GEO_ID values from census data
        
    Returns:
        DataFrame with GEO_ID, CA_Number, CA_Name columns
    """
    print("\n3. Assigning Community Areas to Block Groups...")
    
    # Load the official crosswalk file
    crosswalk_path = project_root / 'data' / 'crosswalks' / 'blockgroup_to_ca_crosswalk.csv'
    
    if not crosswalk_path.exists():
        raise FileNotFoundError(
            f"Crosswalk file not found: {crosswalk_path}\n"
            "Please ensure 'blockgroup_to_ca_crosswalk.csv' is in data/crosswalks/ folder."
        )
    
    # Read crosswalk file
    crosswalk = pd.read_csv(crosswalk_path, dtype=str)
    
    # Standardize column names (adjust these based on your actual crosswalk file columns)
    # Common column names: 'GEOID', 'geoid', 'GEO_ID', 'community_area', 'CA', etc.
    # Rename to standard format
    crosswalk.columns = crosswalk.columns.str.strip()
    
    # Identify the correct column names from your crosswalk file
    # Adjust these mappings based on actual column names in your file
    geoid_col = None
    ca_num_col = None
    ca_name_col = None
    
    # Try to find GEO_ID column
    for col in crosswalk.columns:
        if col.upper() in ['GEOID', 'GEO_ID', 'GEOID10', 'GEOID20', 'BG_GEOID']:
            geoid_col = col
            break
    
    # Try to find CA number column
    for col in crosswalk.columns:
        if 'COMMUNITY' in col.upper() or 'CA' in col.upper() or 'AREA' in col.upper():
            if 'NUM' in col.upper() or col.upper() == 'CA':
                ca_num_col = col
            elif 'NAME' in col.upper():
                ca_name_col = col
    
    if geoid_col is None or ca_num_col is None:
        print(f"  Warning: Could not auto-detect crosswalk columns")
        print(f"  Available columns: {list(crosswalk.columns)}")
        print(f"  Please manually specify the correct column names in the code")
        raise ValueError("Cannot identify GEO_ID and CA columns in crosswalk file")
    
    # Standardize column names
    rename_map = {geoid_col: 'GEO_ID', ca_num_col: 'CA_Number'}
    if ca_name_col:
        rename_map[ca_name_col] = 'CA_Name'
    
    crosswalk = crosswalk.rename(columns=rename_map)
    
    # Ensure CA_Number is integer
    crosswalk['CA_Number'] = pd.to_numeric(crosswalk['CA_Number'], errors='coerce').astype('Int64')
    
    # If CA_Name doesn't exist, create it
    if 'CA_Name' not in crosswalk.columns:
        crosswalk['CA_Name'] = 'CA_' + crosswalk['CA_Number'].astype(str)
    
    # Create DataFrame with input GEO_IDs
    geo_df = pd.DataFrame({'GEO_ID': geo_ids})
    
    # Merge with crosswalk
    ca_assignments = geo_df.merge(
        crosswalk[['GEO_ID', 'CA_Number', 'CA_Name']], 
        on='GEO_ID', 
        how='left'
    )
    
    # Report statistics
    matched = ca_assignments['CA_Number'].notna().sum()
    total = len(ca_assignments)
    
    print(f"  Assigned {matched} out of {total} block groups to CAs")
    print(f"  CAs covered: {ca_assignments['CA_Number'].nunique()}")
    
    if matched < total:
        print(f"  Warning: {total - matched} block groups could not be matched to CAs")
    
    return ca_assignments

# =============================================================================
# PROCESS AND MERGE ALL DATA
# =============================================================================

def process_decennial(df_2010_p1, df_2010_p5, df_2020_p1, df_2020_p2):
    """Process and merge decennial data."""
    print("\n4. Processing Decennial Data...")
    
    # Extract key columns for 2010
    cols_2010 = {
        'GEO_ID': 'GEO_ID',
        'NAME': 'NAME',
        'P001001': 'Total_Pop_2010',
        'P001003': 'White_2010',
        'P001004': 'Black_2010',
        'P001006': 'Asian_2010'
    }
    
    df_2010 = df_2010_p1[[k for k in cols_2010.keys() if k in df_2010_p1.columns]].rename(columns=cols_2010)
    
    # Extract key columns for 2020
    cols_2020 = {
        'GEO_ID': 'GEO_ID',
        'NAME': 'NAME',
        'P1_001N': 'Total_Pop_2020',
        'P1_003N': 'White_2020',
        'P1_004N': 'Black_2020',
        'P1_006N': 'Asian_2020'
    }
    
    df_2020 = df_2020_p1[[k for k in cols_2020.keys() if k in df_2020_p1.columns]].rename(columns=cols_2020)
    
    # Add Hispanic data from P2
    if 'P2_002N' in df_2020_p2.columns:
        df_2020 = df_2020.merge(
            df_2020_p2[['GEO_ID', 'P2_002N']].rename(columns={'P2_002N': 'Hispanic_2020'}),
            on='GEO_ID',
            how='left'
        )
    
    # Merge 2010 and 2020
    df_decennial = df_2010.merge(df_2020, on='GEO_ID', how='outer', suffixes=('', '_dup'))
    
    # Convert to numeric
    numeric_cols = [c for c in df_decennial.columns if c not in ['GEO_ID', 'NAME', 'NAME_dup']]
    for col in numeric_cols:
        df_decennial[col] = pd.to_numeric(df_decennial[col], errors='coerce').fillna(0)
    
    print(f"  Processed decennial data: {df_decennial.shape}")
    return df_decennial

def process_acs(acs_dfs):
    """Process and merge ACS data."""
    print("\n5. Processing ACS Data...")
    
    # Select key variables from each table
    selected_vars = {
        'income': ['GEO_ID', 'B19013_001E'],  # Median household income
        'poverty': ['GEO_ID', 'B17010_002E'],  # Below poverty
        'education': ['GEO_ID', 'B15003_022E'],  # Bachelor's degree
        'employment': ['GEO_ID', 'B23025_005E'],  # Unemployed
        'race_ethnicity': ['GEO_ID', 'B03002_003E'],  # White alone
        'housing': ['GEO_ID', 'B25003_002E']  # Owner occupied
    }
    
    dfs_to_merge = []
    for key, cols in selected_vars.items():
        df_sub = acs_dfs[key][[c for c in cols if c in acs_dfs[key].columns]].copy()
        dfs_to_merge.append(df_sub)
    
    # Merge all
    from functools import reduce
    df_acs = reduce(lambda left, right: pd.merge(left, right, on='GEO_ID', how='inner'), dfs_to_merge)
    
    # Rename for clarity
    df_acs.rename(columns={
        'B19013_001E': 'Median_HH_Income',
        'B17010_002E': 'Below_Poverty',
        'B15003_022E': 'Bachelors_Degree',
        'B23025_005E': 'Unemployed',
        'B03002_003E': 'White_Alone_ACS',
        'B25003_002E': 'Owner_Occupied'
    }, inplace=True)
    
    # Convert to numeric
    for col in df_acs.columns:
        if col != 'GEO_ID':
            df_acs[col] = pd.to_numeric(df_acs[col], errors='coerce')
    
    print(f"  Processed ACS data: {df_acs.shape}")
    return df_acs

# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    # Load all data
    df_2010_p1, df_2010_p5, df_2020_p1, df_2020_p2 = load_decennial_data()
    acs_dfs = load_acs_data()
    
    # Process
    df_decennial = process_decennial(df_2010_p1, df_2010_p5, df_2020_p1, df_2020_p2)
    df_acs = process_acs(acs_dfs)
    
    # Merge decennial and ACS
    print("\n6. Merging Decennial and ACS Data...")
    df_combined = df_decennial.merge(df_acs, on='GEO_ID', how='inner')
    print(f"  Combined data: {df_combined.shape}")
    
    # Assign CAs (Extension 2)
    ca_assignments = assign_community_areas(df_combined['GEO_ID'].values)
    df_final = df_combined.merge(ca_assignments, on='GEO_ID', how='left')
    
    # Save processed data
    print("\n7. Saving Processed Citywide Data...")
    output_file = output_dir / 'chicago_citywide_blockgroups.csv'
    df_final.to_csv(output_file, index=False)
    print(f"  Saved: {output_file}")
    
    # Create CA-level aggregates
    print("\n8. Creating CA-Level Aggregates...")
    ca_aggregates = df_final.groupby('CA_Number').agg({
        'Total_Pop_2010': 'sum',
        'Total_Pop_2020': 'sum',
        'Median_HH_Income': 'median',
        'Below_Poverty': 'sum',
        'Bachelors_Degree': 'sum',
        'Unemployed': 'sum'
    }).reset_index()
    
    ca_file = output_dir / 'chicago_ca_level_aggregates.csv'
    ca_aggregates.to_csv(ca_file, index=False)
    print(f"  Saved: {ca_file}")
    
    print("\n" + "="*80)
    print("CITYWIDE DATA PREPARATION COMPLETE!")
    print(f"Total Block Groups: {len(df_final)}")
    print(f"Total CAs: {df_final['CA_Number'].nunique()}")
    print("="*80)

if __name__ == "__main__":
    main()
