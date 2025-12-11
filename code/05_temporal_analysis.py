"""
CS 579 Final Project - Part 5: Temporal Change Analysis
Analyzes how network communities and structure changed from 2010 to 2020.
"""

import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path

# Project paths
project_root = Path(__file__).resolve().parents[1]
input_data = project_root / 'output' / 'data_processed' / 'citywide'
output_processed = project_root / 'output' / 'data_processed' / 'temporal'
output_viz = project_root / 'output' / 'visualizations' / 'temporal'
output_analysis = project_root / 'output' / 'analysis' / 'temporal'

output_processed.mkdir(parents=True, exist_ok=True)
output_viz.mkdir(parents=True, exist_ok=True)
output_analysis.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 5: TEMPORAL CHANGE ANALYSIS (2010 vs 2020)")
print("="*80)

# =============================================================================
# LOAD AND PREPARE DATA
# =============================================================================

print("\n1. Loading Citywide Data...")
df = pd.read_csv(input_data / 'chicago_citywide_blockgroups.csv')
print(f"  Loaded {len(df)} block groups")

# =============================================================================
# BUILD 2010 AND 2020 NETWORKS SEPARATELY
# =============================================================================

def build_network_for_year(df, year_suffix, features_suffix):
    """Build network based on features from a specific year."""
    print(f"\n2. Building {year_suffix} Network...")
    
    # Define features for this year
    features = [col for col in df.columns if col.endswith(year_suffix) and 
                col not in ['GEO_ID', 'NAME']]
    
    if len(features) == 0:
        print(f"  Warning: No {year_suffix} features found!")
        return None, None, None
    
    print(f"  Using {len(features)} features: {features[:3]}...")
    
    # Prepare data
    df_clean = df[['GEO_ID'] + features].copy()
    for col in features:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    # Standardize
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_clean[features])
    
    # Compute similarity
    similarity = cosine_similarity(X_scaled)
    
    # Build graph
    threshold = 0.75
    G = nx.Graph()
    
    for geo_id in df_clean['GEO_ID']:
        G.add_node(geo_id)
    
    n = len(df_clean)
    for i in range(n):
        for j in range(i + 1, n):
            if similarity[i, j] >= threshold:
                G.add_edge(df_clean.iloc[i]['GEO_ID'], 
                          df_clean.iloc[j]['GEO_ID'], 
                          weight=similarity[i, j])
    
    print(f"  {year_suffix} Network: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Community detection
    try:
        import community as community_louvain
        partition = community_louvain.best_partition(G)
        print(f"  Detected {len(set(partition.values()))} communities")
    except ImportError:
        components = list(nx.connected_components(G))
        partition = {}
        for comm_id, component in enumerate(components):
            for node in component:
                partition[node] = comm_id
        print(f"  Detected {len(components)} connected components")
    
    return G, similarity, partition

# Build networks for both years
G_2010, sim_2010, partition_2010 = build_network_for_year(df, '2010', '_2010')
G_2020, sim_2020, partition_2020 = build_network_for_year(df, '2020', '_2020')

if G_2010 is None or G_2020 is None:
    print("\nWarning: Could not build networks for both years")
    print("Temporal analysis requires comparable data for 2010 and 2020")
    print("="*80)
    exit(0)

# =============================================================================
# COMPUTE TEMPORAL CHANGES
# =============================================================================

print("\n3. Computing Temporal Changes...")

# Network structure changes
changes = {
    'Metric': [],
    '2010': [],
    '2020': [],
    'Change': [],
    'Pct_Change': []
}

# Number of nodes
nodes_2010 = G_2010.number_of_nodes()
nodes_2020 = G_2020.number_of_nodes()
changes['Metric'].append('Nodes')
changes['2010'].append(nodes_2010)
changes['2020'].append(nodes_2020)
changes['Change'].append(nodes_2020 - nodes_2010)
changes['Pct_Change'].append((nodes_2020 - nodes_2010) / nodes_2010 * 100 if nodes_2010 > 0 else 0)

# Number of edges
edges_2010 = G_2010.number_of_edges()
edges_2020 = G_2020.number_of_edges()
changes['Metric'].append('Edges')
changes['2010'].append(edges_2010)
changes['2020'].append(edges_2020)
changes['Change'].append(edges_2020 - edges_2010)
changes['Pct_Change'].append((edges_2020 - edges_2010) / edges_2010 * 100 if edges_2010 > 0 else 0)

# Network density
density_2010 = nx.density(G_2010)
density_2020 = nx.density(G_2020)
changes['Metric'].append('Density')
changes['2010'].append(density_2010)
changes['2020'].append(density_2020)
changes['Change'].append(density_2020 - density_2010)
changes['Pct_Change'].append((density_2020 - density_2010) / density_2010 * 100 if density_2010 > 0 else 0)

# Number of communities
n_comm_2010 = len(set(partition_2010.values()))
n_comm_2020 = len(set(partition_2020.values()))
changes['Metric'].append('Communities')
changes['2010'].append(n_comm_2010)
changes['2020'].append(n_comm_2020)
changes['Change'].append(n_comm_2020 - n_comm_2010)
changes['Pct_Change'].append((n_comm_2020 - n_comm_2010) / n_comm_2010 * 100 if n_comm_2010 > 0 else 0)

df_changes = pd.DataFrame(changes)
print("\nNetwork Structure Changes:")
print(df_changes.to_string(index=False))

# Save changes
df_changes.to_csv(output_analysis / 'temporal_network_changes.csv', index=False)

# =============================================================================
# COMMUNITY STABILITY ANALYSIS
# =============================================================================

print("\n4. Analyzing Community Stability...")

# Find common nodes between 2010 and 2020
common_nodes = set(G_2010.nodes()) & set(G_2020.nodes())
print(f"  Common nodes: {len(common_nodes)}")

# Track community membership changes
community_transitions = []
for node in common_nodes:
    comm_2010 = partition_2010.get(node, -1)
    comm_2020 = partition_2020.get(node, -1)
    community_transitions.append({
        'GEO_ID': node,
        'Community_2010': comm_2010,
        'Community_2020': comm_2020,
        'Changed': comm_2010 != comm_2020
    })

df_transitions = pd.DataFrame(community_transitions)
pct_changed = df_transitions['Changed'].sum() / len(df_transitions) * 100
print(f"  Block groups that changed community: {df_transitions['Changed'].sum()} ({pct_changed:.1f}%)")

# Save transitions
df_transitions.to_csv(output_processed / 'community_transitions.csv', index=False)

# =============================================================================
# VISUALIZATIONS
# =============================================================================

print("\n5. Creating Temporal Visualizations...")

# Visualization 1: Network metrics comparison
fig, ax = plt.subplots(figsize=(10, 6))
metrics_to_plot = ['Nodes', 'Edges', 'Communities']
df_plot = df_changes[df_changes['Metric'].isin(metrics_to_plot)]

x = np.arange(len(metrics_to_plot))
width = 0.35

bars1 = ax.bar(x - width/2, df_plot['2010'], width, label='2010', color='steelblue', alpha=0.8)
bars2 = ax.bar(x + width/2, df_plot['2020'], width, label='2020', color='coral', alpha=0.8)

ax.set_xlabel('Network Metric', fontsize=12)
ax.set_ylabel('Count', fontsize=12)
ax.set_title('Network Structure: 2010 vs 2020', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(metrics_to_plot)
ax.legend()
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_viz / 'network_metrics_temporal.png', dpi=300)
plt.close()
print("  Saved: network_metrics_temporal.png")

# Visualization 2: Community size distributions
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# 2010
comm_sizes_2010 = pd.Series(partition_2010.values()).value_counts().sort_index()
axes[0].bar(range(len(comm_sizes_2010)), comm_sizes_2010.values, 
            color='steelblue', alpha=0.7)
axes[0].set_xlabel('Community ID', fontsize=11)
axes[0].set_ylabel('Number of Block Groups', fontsize=11)
axes[0].set_title(f'2010: {n_comm_2010} Communities', fontsize=12, fontweight='bold')
axes[0].grid(axis='y', alpha=0.3)

# 2020
comm_sizes_2020 = pd.Series(partition_2020.values()).value_counts().sort_index()
axes[1].bar(range(len(comm_sizes_2020)), comm_sizes_2020.values, 
            color='coral', alpha=0.7)
axes[1].set_xlabel('Community ID', fontsize=11)
axes[1].set_ylabel('Number of Block Groups', fontsize=11)
axes[1].set_title(f'2020: {n_comm_2020} Communities', fontsize=12, fontweight='bold')
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_viz / 'community_sizes_temporal.png', dpi=300)
plt.close()
print("  Saved: community_sizes_temporal.png")

# Visualization 3: Transition matrix
if len(common_nodes) > 0:
    # Create transition matrix
    max_comm_2010 = max(partition_2010.values())
    max_comm_2020 = max(partition_2020.values())
    
    transition_matrix = np.zeros((max_comm_2010 + 1, max_comm_2020 + 1))
    for _, row in df_transitions.iterrows():
        if row['Community_2010'] >= 0 and row['Community_2020'] >= 0:
            transition_matrix[row['Community_2010'], row['Community_2020']] += 1
    
    plt.figure(figsize=(12, 10))
    sns.heatmap(transition_matrix, annot=False, fmt='g', cmap='YlOrRd',
                cbar_kws={'label': 'Number of Block Groups'})
    plt.xlabel('2020 Community', fontsize=12)
    plt.ylabel('2010 Community', fontsize=12)
    plt.title('Community Transition Matrix (2010 → 2020)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_viz / 'community_transition_matrix.png', dpi=300)
    plt.close()
    print("  Saved: community_transition_matrix.png")

print("\n" + "="*80)
print("TEMPORAL ANALYSIS COMPLETE!")
print(f"Network density change: {density_2010:.4f} → {density_2020:.4f}")
print(f"Communities detected: {n_comm_2010} (2010) → {n_comm_2020} (2020)")
print(f"Block groups that changed community: {pct_changed:.1f}%")
print("="*80)
