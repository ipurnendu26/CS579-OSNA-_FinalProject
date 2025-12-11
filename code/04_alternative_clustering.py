"""
CS 579 Final Project - Part 4: Alternative Clustering Methods
Compares Louvain with hierarchical clustering and evaluates robustness.
"""

import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
from scipy.cluster.hierarchy import dendrogram, linkage
from pathlib import Path
import pickle

# Project paths
project_root = Path(__file__).resolve().parents[1]
input_network = project_root / 'output' / 'data_processed' / 'network'
output_processed = project_root / 'output' / 'data_processed' / 'clustering'
output_viz = project_root / 'output' / 'visualizations' / 'clustering'
output_analysis = project_root / 'output' / 'analysis' / 'clustering'

output_processed.mkdir(parents=True, exist_ok=True)
output_viz.mkdir(parents=True, exist_ok=True)
output_analysis.mkdir(parents=True, exist_ok=True)

print("="*80)
print("PART 4: ALTERNATIVE CLUSTERING METHODS")
print("="*80)

# =============================================================================
# LOAD DATA
# =============================================================================

print("\n1. Loading Network Data...")

# Load similarity matrix
similarity_matrix = np.load(input_network / 'similarity_matrix.npy')
print(f"  Similarity matrix: {similarity_matrix.shape}")

# Load graph (robust to NetworkX versions)
gpickle_path = input_network / 'network_graph_citywide.gpickle'
try:
    G = nx.read_gpickle(gpickle_path)
    print(f"  Network graph loaded via nx.read_gpickle: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
except Exception:
    # Fallback: try standard pickle.load
    with open(gpickle_path, 'rb') as fh:
        G = pickle.load(fh)
    print(f"  Network graph loaded via pickle.load: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# Load Louvain communities
df_louvain = pd.read_csv(input_network / 'community_assignments_citywide.csv')
print(f"  Louvain communities: {df_louvain['Community'].nunique()} clusters")

# =============================================================================
# METHOD 1: HIERARCHICAL CLUSTERING
# =============================================================================

print("\n2. Performing Hierarchical Clustering...")

# Convert similarity to distance
distance_matrix = 1 - similarity_matrix

# Perform hierarchical clustering
n_clusters_louvain = df_louvain['Community'].nunique()
# Instantiate AgglomerativeClustering with compatibility for older/newer sklearn
try:
    hierarchical = AgglomerativeClustering(n_clusters=n_clusters_louvain,
                                           affinity='precomputed',
                                           linkage='average')
except TypeError:
    # Newer sklearn renamed 'affinity' to 'metric'
    hierarchical = AgglomerativeClustering(n_clusters=n_clusters_louvain,
                                           metric='precomputed',
                                           linkage='average')
hierarchical_labels = hierarchical.fit_predict(distance_matrix)

print(f"  Hierarchical clustering: {n_clusters_louvain} clusters")

# Create dendrogram (subsample for visualization)
sample_size = min(100, similarity_matrix.shape[0])
sample_idx = np.random.choice(similarity_matrix.shape[0], sample_size, replace=False)
sample_distance = distance_matrix[np.ix_(sample_idx, sample_idx)]

plt.figure(figsize=(15, 8))
Z = linkage(sample_distance, method='average')
dendrogram(Z)
plt.title('Hierarchical Clustering Dendrogram (Sample)', fontsize=14, fontweight='bold')
plt.xlabel('Block Group Index (Sample)', fontsize=12)
plt.ylabel('Distance', fontsize=12)
plt.tight_layout()
plt.savefig(output_viz / 'hierarchical_dendrogram.png', dpi=300)
plt.close()
print("  Saved: hierarchical_dendrogram.png")

# =============================================================================
# METHOD 2: MINIMUM SPANNING TREE CLUSTERING
# =============================================================================

print("\n3. Performing MST-Based Clustering...")

# Create MST from similarity graph
# Convert to distance for MST
G_dist = G.copy()
for (u, v, d) in G_dist.edges(data=True):
    d['weight'] = 1 - d['weight']  # Convert similarity to distance

# Compute MST
mst = nx.minimum_spanning_tree(G_dist, weight='weight')
print(f"  MST: {mst.number_of_nodes()} nodes, {mst.number_of_edges()} edges")

# Remove longest edges to create clusters
edges_sorted = sorted(mst.edges(data=True), key=lambda x: x[2]['weight'], reverse=True)
edges_to_remove = edges_sorted[:n_clusters_louvain-1]  # Remove k-1 edges for k clusters

mst_clustered = mst.copy()
for u, v, _ in edges_to_remove:
    mst_clustered.remove_edge(u, v)

# Get connected components as clusters
mst_communities = list(nx.connected_components(mst_clustered))
mst_labels = np.zeros(len(G.nodes()), dtype=int)
node_to_idx = {node: idx for idx, node in enumerate(G.nodes())}

for comm_id, component in enumerate(mst_communities):
    for node in component:
        if node in node_to_idx:
            mst_labels[node_to_idx[node]] = comm_id

print(f"  MST clustering: {len(mst_communities)} clusters")

# =============================================================================
# COMPARISON AND EVALUATION
# =============================================================================

print("\n4. Comparing Clustering Methods...")

# Get Louvain labels in same order as similarity matrix
geo_ids = list(G.nodes())
louvain_labels = np.array([df_louvain[df_louvain['GEO_ID'] == geo_id]['Community'].values[0] 
                           if geo_id in df_louvain['GEO_ID'].values else -1 
                           for geo_id in geo_ids])

# Calculate comparison metrics
results = {
    'Method': ['Louvain', 'Hierarchical', 'MST'],
    'Num_Clusters': [
        len(np.unique(louvain_labels)),
        len(np.unique(hierarchical_labels)),
        len(np.unique(mst_labels))
    ],
    'ARI_vs_Louvain': [
        1.0,  # Louvain vs itself
        adjusted_rand_score(louvain_labels, hierarchical_labels),
        adjusted_rand_score(louvain_labels, mst_labels)
    ],
    'NMI_vs_Louvain': [
        1.0,
        normalized_mutual_info_score(louvain_labels, hierarchical_labels),
        normalized_mutual_info_score(louvain_labels, mst_labels)
    ]
}

df_comparison = pd.DataFrame(results)
print("\nClustering Comparison:")
print(df_comparison.to_string(index=False))

# Save comparison
df_comparison.to_csv(output_analysis / 'clustering_comparison.csv', index=False)

# =============================================================================
# VISUALIZATIONS
# =============================================================================

print("\n5. Creating Comparison Visualizations...")

# Visualization 1: Cluster size distributions
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

methods = [
    ('Louvain', louvain_labels),
    ('Hierarchical', hierarchical_labels),
    ('MST', mst_labels)
]

for idx, (method_name, labels) in enumerate(methods):
    ax = axes[idx]
    unique, counts = np.unique(labels, return_counts=True)
    ax.bar(range(len(unique)), counts, color='steelblue', alpha=0.7)
    ax.set_xlabel('Cluster ID', fontsize=11)
    ax.set_ylabel('Number of Block Groups', fontsize=11)
    ax.set_title(f'{method_name}\n({len(unique)} clusters)', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_viz / 'cluster_size_comparison.png', dpi=300)
plt.close()
print("  Saved: cluster_size_comparison.png")

# Visualization 2: Agreement heatmap
agreement_matrix = np.array([
    [1.0, adjusted_rand_score(louvain_labels, hierarchical_labels), 
     adjusted_rand_score(louvain_labels, mst_labels)],
    [adjusted_rand_score(hierarchical_labels, louvain_labels), 1.0, 
     adjusted_rand_score(hierarchical_labels, mst_labels)],
    [adjusted_rand_score(mst_labels, louvain_labels), 
     adjusted_rand_score(mst_labels, hierarchical_labels), 1.0]
])

plt.figure(figsize=(8, 6))
sns.heatmap(agreement_matrix, annot=True, fmt='.3f', cmap='YlGnBu',
            xticklabels=['Louvain', 'Hierarchical', 'MST'],
            yticklabels=['Louvain', 'Hierarchical', 'MST'],
            cbar_kws={'label': 'Adjusted Rand Index'})
plt.title('Clustering Method Agreement (ARI)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(output_viz / 'clustering_agreement_heatmap.png', dpi=300)
plt.close()
print("  Saved: clustering_agreement_heatmap.png")

# =============================================================================
# SAVE ALTERNATIVE CLUSTERING RESULTS
# =============================================================================

print("\n6. Saving Alternative Clustering Results...")

# Save all clustering assignments
df_all_clusters = pd.DataFrame({
    'GEO_ID': geo_ids,
    'Louvain_Community': louvain_labels,
    'Hierarchical_Cluster': hierarchical_labels,
    'MST_Cluster': mst_labels
})

df_all_clusters.to_csv(output_processed / 'all_clustering_methods.csv', index=False)
print("  Saved: all_clustering_methods.csv")

print("\n" + "="*80)
print("ALTERNATIVE CLUSTERING ANALYSIS COMPLETE!")
print(f"Agreement (Louvain vs Hierarchical): ARI = {df_comparison.iloc[1]['ARI_vs_Louvain']:.3f}")
print(f"Agreement (Louvain vs MST): ARI = {df_comparison.iloc[2]['ARI_vs_Louvain']:.3f}")
print("="*80)
