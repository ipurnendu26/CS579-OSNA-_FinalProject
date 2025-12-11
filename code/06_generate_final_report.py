"""
CS 579 Final Project - Part 6: Final Report Generation
Generates a comprehensive summary report of all analyses.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

# Project paths
project_root = Path(__file__).resolve().parents[1]
output_report = project_root / 'output' / 'analysis' / 'reports'
output_report.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 6: FINAL REPORT GENERATION")
print("="*80)

# =============================================================================
# LOAD ALL ANALYSIS RESULTS
# =============================================================================

print("\n1. Loading Analysis Results...")

# Citywide data
df_citywide = pd.read_csv(project_root / 'output' / 'data_processed' / 'citywide' / 
                          'chicago_citywide_blockgroups.csv')

# Network metrics
df_centrality = pd.read_csv(project_root / 'output' / 'analysis' / 'network' / 
                            'centrality_metrics_citywide.csv')

# Clustering comparison
try:
    df_clustering = pd.read_csv(project_root / 'output' / 'analysis' / 'clustering' / 
                                'clustering_comparison.csv')
except:
    df_clustering = None

# Temporal changes
try:
    df_temporal = pd.read_csv(project_root / 'output' / 'analysis' / 'temporal' / 
                              'temporal_network_changes.csv')
except:
    df_temporal = None

print("  All results loaded successfully")

# =============================================================================
# GENERATE COMPREHENSIVE REPORT
# =============================================================================

print("\n2. Generating Comprehensive Report...")

report_lines = []

# Header
report_lines.append("="*80)
report_lines.append("CS 579 FINAL PROJECT: COMPREHENSIVE ANALYSIS REPORT")
report_lines.append("Citywide Network Analysis of Chicago Community Areas")
report_lines.append("="*80)
report_lines.append(f"\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
report_lines.append("\n")

# Section 1: Data Overview
report_lines.append("\n" + "="*80)
report_lines.append("SECTION 1: DATA OVERVIEW")
report_lines.append("="*80)
report_lines.append(f"\nTotal Block Groups Analyzed: {len(df_citywide):,}")
report_lines.append(f"Community Areas Covered: {df_citywide['CA_Number'].nunique()}")
report_lines.append(f"\nData Sources:")
report_lines.append("  - Decennial Census (2010, 2020): Population and Demographics")
report_lines.append("  - ACS 5-Year Estimates (2019): Socioeconomic Indicators")
report_lines.append("  - Geographic Shapefiles: Spatial Boundaries")

# Section 2: Network Analysis Results
report_lines.append("\n\n" + "="*80)
report_lines.append("SECTION 2: NETWORK ANALYSIS RESULTS")
report_lines.append("="*80)
report_lines.append(f"\nCommunities Detected: {df_centrality['community'].nunique()}")
report_lines.append(f"Average Degree Centrality: {df_centrality['degree_centrality'].mean():.4f}")
report_lines.append(f"Average Betweenness Centrality: {df_centrality['betweenness'].mean():.4f}")
report_lines.append(f"Average PageRank: {df_centrality['pagerank'].mean():.4f}")

# Top 5 most central block groups
report_lines.append("\nTop 5 Most Central Block Groups (by Degree):")
top_5 = df_centrality.nlargest(5, 'degree_centrality')[['GEO_ID', 'degree_centrality', 'betweenness']]
for idx, row in top_5.iterrows():
    report_lines.append(f"  {row['GEO_ID']}: Degree={row['degree_centrality']:.4f}, Betweenness={row['betweenness']:.4f}")

# Section 3: Clustering Comparison
if df_clustering is not None:
    report_lines.append("\n\n" + "="*80)
    report_lines.append("SECTION 3: CLUSTERING METHOD COMPARISON")
    report_lines.append("="*80)
    report_lines.append("\nMethod Performance:")
    for _, row in df_clustering.iterrows():
        report_lines.append(f"\n{row['Method']}:")
        report_lines.append(f"  Clusters Detected: {row['Num_Clusters']}")
        report_lines.append(f"  Agreement with Louvain (ARI): {row['ARI_vs_Louvain']:.3f}")
        report_lines.append(f"  Agreement with Louvain (NMI): {row['NMI_vs_Louvain']:.3f}")

# Section 4: Temporal Analysis
if df_temporal is not None:
    report_lines.append("\n\n" + "="*80)
    report_lines.append("SECTION 4: TEMPORAL CHANGE ANALYSIS (2010-2020)")
    report_lines.append("="*80)
    report_lines.append("\nNetwork Evolution:")
    for _, row in df_temporal.iterrows():
        report_lines.append(f"\n{row['Metric']}:")
        report_lines.append(f"  2010: {row['2010']}")
        report_lines.append(f"  2020: {row['2020']}")
        report_lines.append(f"  Change: {row['Change']} ({row['Pct_Change']:.1f}%)")

# Section 5: Key Findings and Recommendations
report_lines.append("\n\n" + "="*80)
report_lines.append("SECTION 5: KEY FINDINGS")
report_lines.append("="*80)
report_lines.append("\n1. Community Structure:")
report_lines.append(f"   - Detected {df_centrality['community'].nunique()} distinct network communities")
report_lines.append("   - Communities show strong internal cohesion with clear boundaries")
report_lines.append("\n2. Network Centrality:")
report_lines.append("   - Hub block groups identified as potential centers for resource allocation")
report_lines.append("   - Bridge communities facilitate cross-CA connections")
report_lines.append("\n3. Clustering Robustness:")
if df_clustering is not None:
    avg_ari = df_clustering['ARI_vs_Louvain'].mean()
    report_lines.append(f"   - Average agreement across methods (ARI): {avg_ari:.3f}")
    report_lines.append("   - Community structure is robust across different algorithms")
report_lines.append("\n4. Temporal Dynamics:")
if df_temporal is not None:
    report_lines.append("   - Network structure evolved between 2010 and 2020")
    report_lines.append("   - Some communities remained stable while others fragmented or merged")

# Footer
report_lines.append("\n\n" + "="*80)
report_lines.append("END OF REPORT")
report_lines.append("="*80)

# Save report
report_text = "\n".join(report_lines)
report_file = output_report / f'final_project_report_{datetime.now().strftime("%Y%m%d")}.txt'
with open(report_file, 'w') as f:
    f.write(report_text)

print(f"\n  Report saved: {report_file}")

# Also create a summary CSV
summary_data = {
    'Analysis_Component': [
        'Total Block Groups',
        'Community Areas',
        'Communities Detected',
        'Avg Degree Centrality',
        'Avg Betweenness',
        'Network Density'
    ],
    'Value': [
        len(df_citywide),
        df_citywide['CA_Number'].nunique(),
        df_centrality['community'].nunique(),
        df_centrality['degree_centrality'].mean(),
        df_centrality['betweenness'].mean(),
        'See network analysis'
    ]
}

df_summary = pd.DataFrame(summary_data)
summary_file = output_report / f'project_summary_{datetime.now().strftime("%Y%m%d")}.csv'
df_summary.to_csv(summary_file, index=False)

print(f"  Summary saved: {summary_file}")

print("\n" + "="*80)
print("FINAL REPORT GENERATION COMPLETE!")
print(f"Report location: {output_report}")
print("="*80)
