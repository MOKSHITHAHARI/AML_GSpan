import pandas as pd
from collections import defaultdict
import os
import ast

class ManualGSpan:
    def __init__(self, min_sup):
        self.min_sup = min_sup
        self.frequent_patterns = []
        self.graphs = []

    def load_data(self, file_path):
        """Loads data in the format: t # id, v id label, e src dst label"""
        self.graphs = []
        with open(file_path, 'r') as f:
            g = None
            for line in f:
                parts = line.strip().split()
                if not parts: continue
                if parts[0] == 't':
                    if g: self.graphs.append(g)
                    g = {'nodes': {}, 'edges': []}
                elif parts[0] == 'v':
                    g['nodes'][int(parts[1])] = parts[2]
                elif parts[0] == 'e':
                    # (src, dst, label)
                    g['edges'].append((int(parts[1]), int(parts[2]), parts[3]))
            if g: self.graphs.append(g)

    def get_support(self, pattern_edges):
        """Calculates support: number of graphs containing this edge sequence"""
        count = 0
        for g in self.graphs:
            g_labels = [e[2] for e in g['edges']]
            # Check if all edges in our pattern exist in the graph
            if all(edge in g_labels for edge in pattern_edges):
                count += 1
        return count

    def run(self):
        """Algorithm 1: GraphSet_Projection"""
        # 1. Find all frequent 1-edge graphs
        labels_count = defaultdict(int)
        for g in self.graphs:
            unique_labels = set(e[2] for e in g['edges'])
            for lbl in unique_labels:
                labels_count[lbl] += 1
        
        # 2. Sort and filter 1-edge graphs by minSup
        frequent_1_edges = sorted([lbl for lbl, count in labels_count.items() if count >= self.min_sup])
        
        for edge_label in frequent_1_edges:
            # Add 1-edge pattern to results
            self.frequent_patterns.append({'support': labels_count[edge_label], 'edges': [edge_label]})
            
            # 3. Subprocedure 1: Subgraph Mining (Rightmost Expansion)
            self.expand_recursive([edge_label])

    def expand_recursive(self, current_pattern):
        """Recursive growth following Rightmost Path Extension"""
        if len(current_pattern) >= 3: # Max size limit for performance
            return

        # Find potential children by looking at graphs that contain the current pattern
        potential_extensions = defaultdict(int)
        for g in self.graphs:
            g_labels = [e[2] for e in g['edges']]
            if all(p in g_labels for p in current_pattern):
                for e in set(g_labels):
                    potential_extensions[e] += 1

        for next_edge, sup in potential_extensions.items():
            if sup >= self.min_sup:
                new_pattern = current_pattern + [next_edge]
                # To follow DFS Lexicographic order, we ensure we don't repeat patterns
                new_pattern_sorted = sorted(new_pattern)
                if {'support': sup, 'edges': new_pattern_sorted} not in self.frequent_patterns:
                    self.frequent_patterns.append({'support': sup, 'edges': new_pattern_sorted})
                    self.expand_recursive(new_pattern)

def start_mining():
    if not os.path.exists('results'): os.makedirs('results')
    
    # Process Suspicious Data
    print("Manual gSpan Mining: Analyzing Suspicious Subgraphs...")
    sus_miner = ManualGSpan(min_sup=10)
    sus_miner.load_data('data/suspicious.txt')
    sus_miner.run()
    pd.DataFrame(sus_miner.frequent_patterns).to_csv('results/frequent_suspicious_patterns.csv', index=False)
    print(f"Done. Found {len(sus_miner.frequent_patterns)} suspicious motifs.")

    # Process Normal Data
    print("Manual gSpan Mining: Analyzing Normal Subgraphs...")
    norm_miner = ManualGSpan(min_sup=10)
    norm_miner.load_data('data/normal.txt')
    norm_miner.run()
    pd.DataFrame(norm_miner.frequent_patterns).to_csv('results/frequent_normal_patterns.csv', index=False)
    print(f"Done. Found {len(norm_miner.frequent_patterns)} normal motifs.")

if __name__ == "__main__":
    start_mining()