import pandas as pd
import ast

class AMLPredictor:
    def __init__(self, risk_scores_path):
        # Load our "Knowledge Base" of risky patterns
        self.risk_db = pd.read_csv(risk_scores_path)
        # Filter for high-impact patterns (Risk Score > 1.0 means more likely suspicious)
        self.high_risk_patterns = self.risk_db[self.risk_db['risk_score'] > 1.0].copy()
        
        # Prepare patterns for matching
        self.high_risk_patterns['pattern_set'] = self.high_risk_patterns['edges'].apply(
            lambda x: set(ast.literal_eval(x))
        )

    def predict_transaction(self, edge_labels):
        """
        Input: A list of edge labels from a new subgraph (e.g., ['ACH_large', 'Cross-border_medium'])
        Output: Risk Score and matched laundering signatures
        """
        input_set = set(edge_labels)
        matches = []
        total_risk = 0.0

        for _, row in self.high_risk_patterns.iterrows():
            # Check if the risky pattern is a subset of the current transaction chain
            if row['pattern_set'].issubset(input_set):
                matches.append(row['edges'])
                total_risk += row['risk_score']

        # Determine status
        status = "Normal"
        if total_risk > 5.0:
            status = "🚨 HIGH RISK (Potential Laundering)"
        elif total_risk > 2.0:
            status = "⚠️ MEDIUM RISK"

        return {
            "status": status,
            "risk_score": round(total_risk, 2),
            "matched_patterns": matches
        }

if __name__ == "__main__":
    predictor = AMLPredictor('results/pattern_risk_scores.csv')
    
    # Test Case 1: A suspicious-looking chain
    test_1 = ['ACH_large', 'Cross-border_medium', 'Cross-border_large']
    print(f"Testing Transaction Chain: {test_1}")
    print(predictor.predict_transaction(test_1))
    
    print("-" * 30)
    
    # Test Case 2: A common transaction chain
    test_2 = ['Debit', 'Credit']
    print(f"Testing Transaction Chain: {test_2}")
    print(predictor.predict_transaction(test_2))