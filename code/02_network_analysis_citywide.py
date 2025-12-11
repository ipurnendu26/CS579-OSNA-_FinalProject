"""
CS 579 Final Project - Part 2: Citywide Network Analysis (IMPROVED)
Added threshold experimentation and better community detection diagnostics.
"""

import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path
import collections
import pickle

# Project paths
project_root = Path(__file__).resolve().parents[1]
input_dir = project_root / 'output' / 'data_processed' / 'citywide'
output_processed = project_root / 'output' / 'data_processed' / 'network'
output_viz = project_root / 'output' / 'visualizations' / 'networks'
output_analysis = project_root / 'output' / 'analysis' / 'network'

output_processed.mkdir(parents=True, exist_ok=True)
output_viz.mkdir(parents=True, exist_ok=True)
output_analysis.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 2: CITYWIDE NETWORK ANALYSIS (IMPROVED)")
print("="*80)

# =============================================================================
# LOAD CITYWIDE DATA
# =============================================================================

print("\n1. Loading Citywide Data...")
df = pd.read_csv(input_dir / 'chicago_citywide_blockgroups.csv')
print(f"  Loaded {len(df)} block groups across {df['CA_Number'].nunique()} CAs")

# =============================================================================
# PREPARE FEATURES FOR SIMILARITY ANALYSIS
# =============================================================================

print("\n2. Preparing Features for Similarity Analysis...")

features = [
    'Median_HH_Income',
    'Below_Poverty',
    'Bachelors_Degree',
    'Unemployed',
    'White_Alone_ACS',
    'Owner_Occupied'
]

available_features = [f for f in features if f in df.columns]
print(f"  Using {len(available_features)} features: {available_features}")

# Handle missing values
df_filled = df.copy()
for col in available_features:
    df_filled[col] = pd.to_numeric(df_filled[col], errors='coerce')
    mean_val = df_filled[col].mean()
    if np.isnan(mean_val):
        mean_val = 0.0
    df_filled[col] = df_filled[col].fillna(mean_val)

if df_filled[available_features].isna().any().any():
    n_before = len(df_filled)
    df_filled = df_filled.dropna(subset=available_features).reset_index(drop=True)
    n_after = len(df_filled)
    print(f"  Dropped {n_before - n_after} rows with missing data")

# =============================================================================
# STANDARDIZE AND COMPUTE SIMILARITY
# =============================================================================

print("\n3. Computing Pairwise Similarity Matrix...")

scaler = StandardScaler()
X_scaled = scaler.fit_transform(df_filled[available_features])

similarity_matrix = cosine_similarity(X_scaled)
print(f"  Similarity matrix shape: {similarity_matrix.shape}")

# Save similarity matrix
np.save(output_processed / 'similarity_matrix.npy', similarity_matrix)
print(f"  Saved similarity matrix")

# =============================================================================
# EXPERIMENT WITH MULTIPLE THRESHOLDS
# =============================================================================

print("\n4. Using fixed similarity threshold = 0.82 (experimenting removed as requested)")
threshold = 0.82

# =============================================================================
# BUILD NETWORK WITH OPTIMAL THRESHOLD (0.85)
# =============================================================================

print("\n5. Building Network Graph with Threshold = 0.85...")

threshold = 0.85  # INCREASED FROM 0.75
G = nx.Graph()

geo_ids = df_filled['GEO_ID'].values
for gid, ca, ca_name in zip(df_filled['GEO_ID'], df_filled['CA_Number'], df_filled['CA_Name']):
    G.add_node(gid, CA=ca, CA_Name=ca_name)

# Vectorized edge creation for the chosen threshold
tri_u = np.triu_indices_from(similarity_matrix, k=1)
mask = similarity_matrix[tri_u] >= threshold
i_idx = tri_u[0][mask]
j_idx = tri_u[1][mask]
edge_count = len(i_idx)
for ii, jj in zip(i_idx, j_idx):
    G.add_edge(geo_ids[ii], geo_ids[jj], weight=float(similarity_matrix[ii, jj]))

print(f"  Graph: {G.number_of_nodes()} nodes, {G.number_of_edges():,} edges")
print(f"  Graph density: {nx.density(G):.4f}")

# =============================================================================
# COMMUNITY DETECTION
# =============================================================================

print("\n6. Detecting Communities (Louvain Algorithm)...")

try:
    import community as community_louvain
    partition = community_louvain.best_partition(G)
    communities = {}
    for node, comm_id in partition.items():
        communities.setdefault(comm_id, []).append(node)
    print(f"  Detected {len(communities)} communities")
    
    modularity = community_louvain.modularity(partition, G)
    print(f"  Modularity: {modularity:.4f}")
    
except ImportError:
    print("  Warning: python-louvain not installed, using connected components")
    communities = {i: list(c) for i, c in enumerate(nx.connected_components(G))}
    partition = {}
    for comm_id, nodes in communities.items():
        for node in nodes:
            partition[node] = comm_id
    print(f"  Detected {len(communities)} connected components")

# Community size distribution
comm_sizes = collections.Counter([comm for node, comm in partition.items()])
print(f"\n  Community sizes:")
for comm_id in sorted(comm_sizes.keys())[:10]:  # Show top 10
    print(f"    Community {comm_id}: {comm_sizes[comm_id]} block groups")

# =============================================================================
# COMPUTE CENTRALITY METRICS (same as before)
# =============================================================================

print("\n7. Computing Centrality Metrics...")

centrality = {}
centrality['degree'] = dict(G.degree())
centrality['degree_centrality'] = nx.degree_centrality(G)
centrality['betweenness'] = nx.betweenness_centrality(G, normalized=True)
centrality['closeness'] = nx.closeness_centrality(G)

try:
    centrality['eigenvector'] = nx.eigenvector_centrality_numpy(G, max_iter=1000)
except:
    largest_cc = max(nx.connected_components(G), key=len)
    G_lcc = G.subgraph(largest_cc)
    try:
        ev = nx.eigenvector_centrality_numpy(G_lcc, max_iter=1000)
    except:
        ev = {n: 0.0 for n in G_lcc.nodes()}
    centrality['eigenvector'] = {n: ev.get(n, 0.0) for n in G.nodes()}

centrality['pagerank'] = nx.pagerank(G)

centrality_df = pd.DataFrame({
    'GEO_ID': list(G.nodes()),
    'degree': [centrality['degree'].get(n, 0) for n in G.nodes()],
    'degree_centrality': [centrality['degree_centrality'].get(n, 0.0) for n in G.nodes()],
    'betweenness': [centrality['betweenness'].get(n, 0.0) for n in G.nodes()],
    'closeness': [centrality['closeness'].get(n, 0.0) for n in G.nodes()],
    'eigenvector': [centrality['eigenvector'].get(n, 0.0) for n in G.nodes()],
    'pagerank': [centrality['pagerank'].get(n, 0.0) for n in G.nodes()],
    'community': [partition.get(n, -1) for n in G.nodes()]
})

centrality_df.to_csv(output_analysis / 'centrality_metrics_citywide.csv', index=False)
print(f"  Saved centrality metrics")

# =============================================================================
# VISUALIZATIONS
# =============================================================================

print("\n8. Creating Visualizations...")

# Visualization 1: Summary for the chosen threshold
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Bar: number of edges
axes[0].bar(['Edges'], [G.number_of_edges()], color='steelblue')
axes[0].set_ylabel('Number of Edges', fontsize=12)
axes[0].set_title(f'Network Edges (Threshold = {threshold})', fontsize=12)

# Bar: number of communities
axes[1].bar(['Communities'], [len(communities)], color='coral')
axes[1].set_ylabel('Count', fontsize=12)
axes[1].set_title('Detected Communities', fontsize=12)

plt.tight_layout()
plt.savefig(output_viz / 'threshold_summary.png', dpi=300)
plt.close()
print("  Saved: threshold_summary.png")

# Rest of visualizations (same as before)
if 'partition' in locals():
    comm_sizes = collections.Counter([comm for node, comm in partition.items()])
    plt.figure(figsize=(12, 6))
    sns.barplot(x=list(comm_sizes.keys()), y=list(comm_sizes.values()), color='steelblue')
    plt.xlabel('Community ID', fontsize=12)
    plt.ylabel('Number of Block Groups', fontsize=12)
    plt.title(f'Detected Community Sizes (Threshold = {threshold})', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_viz / 'community_sizes_citywide.png', dpi=300)
    plt.close()
    print("  Saved: community_sizes_citywide.png")

degrees = [d for n, d in G.degree()]
plt.figure(figsize=(10, 6))
sns.histplot(degrees, bins=30, kde=True, color='teal')
plt.xlabel('Degree', fontsize=12)
plt.ylabel('Frequency', fontsize=12)
plt.title('Degree Distribution (Citywide Network)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(output_viz / 'degree_distribution_citywide.png', dpi=300)
plt.close()
print("  Saved: degree_distribution_citywide.png")

# =============================================================================
# SAVE NETWORK DATA
# =============================================================================

print("\n9. Saving Network Data...")

community_assignments = []
for comm_id, nodes in communities.items():
    for node in nodes:
        community_assignments.append({'GEO_ID': node, 'Community': comm_id})

df_communities = pd.DataFrame(community_assignments)
df_communities.to_csv(output_processed / 'community_assignments_citywide.csv', index=False)
print(f"  Saved: community_assignments_citywide.csv")

# Save graph robustly (gpickle fallback to pickle.dump)
gpickle_path = output_processed / 'network_graph_citywide.gpickle'
try:
    nx.write_gpickle(G, gpickle_path)
    print(f"  Saved: {gpickle_path} (nx.write_gpickle)")
except Exception:
    with open(gpickle_path, 'wb') as fh:
        pickle.dump(G, fh)
    print(f"  Saved: {gpickle_path} (pickle.dump fallback)")

# Export nodes and edges as CSV for easy inspection
nodes_df = pd.DataFrame([{
    'GEO_ID': n,
    'CA_Number': G.nodes[n].get('CA'),
    'CA_Name': G.nodes[n].get('CA_Name'),
    'degree': G.degree(n),
    'community': partition.get(n, -1)
} for n in G.nodes()])
nodes_df.to_csv(output_processed / 'network_nodes_citywide.csv', index=False)
print(f"  Saved: network_nodes_citywide.csv")

edges = [(u, v, d.get('weight', None)) for u, v, d in G.edges(data=True)]
edges_df = pd.DataFrame(edges, columns=['GEO_ID_u', 'GEO_ID_v', 'weight'])
edges_df.to_csv(output_processed / 'network_edges_citywide.csv', index=False)
print(f"  Saved: network_edges_citywide.csv")

# Try to save GraphML and GEXF for Gephi/Cytoscape interoperability
try:
    nx.write_graphml(G, output_processed / 'network_graph_citywide.graphml')
    print(f"  Saved: network_graph_citywide.graphml")
except Exception:
    print("  Could not save GraphML (skipping)")

try:
    nx.write_gexf(G, output_processed / 'network_graph_citywide.gexf')
    print(f"  Saved: network_graph_citywide.gexf")
except Exception:
    print("  Could not save GEXF (skipping)")

# Save similarity matrix in compressed format and a readable sampled CSV + heatmap
sim_npz = output_processed / 'similarity_matrix.npz'
try:
    np.savez_compressed(sim_npz, similarity=similarity_matrix)
    print(f"  Saved compressed similarity matrix: {sim_npz}")
except Exception:
    print("  Could not save compressed similarity matrix")

# Save a sampled CSV (first 200 rows/cols) with GEO_ID headers for readability
sample_size = min(200, similarity_matrix.shape[0])
sample_idx = np.arange(sample_size)
sample_sim = similarity_matrix[np.ix_(sample_idx, sample_idx)]
sample_geo_ids = [df_filled['GEO_ID'].iloc[i] for i in sample_idx]
sample_df = pd.DataFrame(sample_sim, index=sample_geo_ids, columns=sample_geo_ids)
sample_df.to_csv(output_processed / 'similarity_matrix_sample_200.csv')
print(f"  Saved similarity sample CSV: similarity_matrix_sample_200.csv")

# Save a heatmap image for the sampled similarity matrix
plt.figure(figsize=(10, 8))
sns.heatmap(sample_sim, cmap='coolwarm', xticklabels=False, yticklabels=False)
plt.title('Similarity Matrix Heatmap (Sample 200)')
plt.tight_layout()
plt.savefig(output_viz / 'similarity_matrix_sample_200.png', dpi=300)
plt.close()
print(f"  Saved similarity heatmap sample: similarity_matrix_sample_200.png")

print("\n" + "="*80)
print("CITYWIDE NETWORK ANALYSIS COMPLETE!")
print(f"Threshold used: {threshold}")
print(f"Communities Detected: {len(communities)}")
print(f"Average Community Size: {np.mean(list(comm_sizes.values())):.1f} block groups")
print("="*80)
