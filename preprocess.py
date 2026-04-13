import pandas as pd
import os

def csv_to_gspan_format(input_csv, output_txt):
    df = pd.read_csv(input_csv)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_txt), exist_ok=True)
    
    with open(output_txt, 'w') as f:
        # Group by graph_id to treat each as a separate transaction chain
        for gid, group in df.groupby('graph_id'):
            f.write(f"t # {gid}\n")
            
            # Get unique nodes in this subgraph
            nodes = pd.concat([group['src'], group['dst']]).unique()
            node_map = {node: i for i, node in enumerate(nodes)}
            
            # Write vertices (using country as node label)
            # We map labels from the CSV
            for node in nodes:
                # Get country for this specific node from either src_country or dst_country
                sample = group[group['src'] == node]
                label = sample['src_country'].iloc[0] if not sample.empty else group[group['dst'] == node]['dst_country'].iloc[0]
                f.write(f"v {node_map[node]} {label}\n")
            
            # Write edges
            for _, row in group.iterrows():
                f.write(f"e {node_map[row['src']]} {node_map[row['dst']]} {row['edge_label']}\n")

if __name__ == "__main__":
    csv_to_gspan_format('suspicious_subgraphs.csv', 'data/suspicious.txt')
    csv_to_gspan_format('normal_subgraphs.csv', 'data/normal.txt')
    print("Preprocessing Complete: Files saved in data/ folder.")