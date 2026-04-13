STEP 1: Environment & Preprocessing

# Initial setup
1. python3 -m venv venv
2. source venv/bin/activate
3. pip install pandas networkx matplotlib streamlit

# Conversion script
1. preprocess.py - This script takes CSVs and prepares them for the gSpan algorithm
2. Run preprocess.py - python preprocess.py

STEP 2: Core gSpan Engine

# installing mining library
1. pip install gspan-mining

2. run mine_patterns.py - python mine_patterns.py
3. run risk_analyzer.py - python risk_analyzer.py
4. run predictive_engine.py - python predictive_engine.py

# Streamlit setup
pip install streamlit networkx matplotlib

1. run app.py - streamlit run app.py