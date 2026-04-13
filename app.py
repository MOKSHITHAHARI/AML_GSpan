import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import ast
from predictive_engine import AMLPredictor

st.set_page_config(page_title="gSpan AML Dashboard", layout="wide")

# Function to load the patterns we mined earlier
@st.cache_data
def get_risk_knowledge_base():
    df = pd.read_csv('results/pattern_risk_scores.csv')
    return df.sort_values('risk_score', ascending=False)

risk_db = get_risk_knowledge_base()
predictor = AMLPredictor('results/pattern_risk_scores.csv')

st.title("🛡️ Graph-Based AML Discovery Engine")
st.markdown("### Powered by gSpan Subgraph Mining")

# Input Section
st.sidebar.header("Triage Settings")
input_raw = st.sidebar.text_input("Enter Transaction Sequence", "ACH_large, Cross-border_medium, Cross-border_large")
threshold = st.sidebar.slider("Sensitivity Threshold", 1.0, 10.0, 5.0)

# Logic Execution
labels = [x.strip() for x in input_raw.split(",")]
result = predictor.predict_transaction(labels)

# Main UI Layout
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("🔍 Analysis Results")
    if result['risk_score'] >= threshold:
        st.error(f"STATUS: {result['status']}")
    elif result['risk_score'] > 0:
        st.warning(f"STATUS: {result['status']}")
    else:
        st.success("STATUS: Normal Behavior")
        
    st.metric("Aggregate Risk Score", result['risk_score'])
    
    st.write("### Triggered gSpan Patterns")
    if result['matched_patterns']:
        for i, pat in enumerate(result['matched_patterns']):
            st.info(f"Pattern {i+1}: {pat}")
    else:
        st.write("No suspicious motifs detected.")

with col2:
    st.subheader("🕸️ Structural Pattern Visualization")
    
    if labels:
        G = nx.DiGraph()
        # We build the graph based on the user's input sequence
        for i in range(len(labels)):
            G.add_edge(f"Acc_{i}", f"Acc_{i+1}", label=labels[i])
        
        # Color edges based on if they are in a high-risk pattern
        edge_colors = []
        for u, v, d in G.edges(data=True):
            # If the label is part of a high-risk pattern, color it RED
            is_risky = any(d['label'] in str(p) for p in result['matched_patterns'])
            edge_colors.append('red' if is_risky else 'green')

        fig, ax = plt.subplots(figsize=(10, 6))
        pos = nx.spring_layout(G)
        
        nx.draw(G, pos, with_labels=True, node_color='lightgray', 
                edge_color=edge_colors, width=2, node_size=2500, 
                arrowsize=20, font_weight='bold')
        
        edge_labels = nx.get_edge_attributes(G, 'label')
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color='black')
        
        st.pyplot(fig)
        st.caption("🔴 Red edges indicate transactions matching discovered suspicious subgraphs.")

st.divider()
st.subheader("📚 Global Knowledge Base (Frequent Subgraphs)")
st.dataframe(risk_db[['edges', 'support_sus', 'support_norm', 'risk_score']].head(15), use_container_width=True)