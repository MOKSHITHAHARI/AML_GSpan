import pandas as pd
import ast

def calculate_pattern_risk():
    # Load the mined patterns
    sus_df = pd.read_csv('results/frequent_suspicious_patterns.csv')
    norm_df = pd.read_csv('results/frequent_normal_patterns.csv')

    # Convert string representation of list to actual list/string for matching
    sus_df['pattern_key'] = sus_df['edges'].apply(lambda x: str(sorted(ast.literal_eval(x))))
    norm_df['pattern_key'] = norm_df['edges'].apply(lambda x: str(sorted(ast.literal_eval(x))))

    # Merge to compare support
    # We want to see how much more frequent a pattern is in suspicious data vs normal
    contrast_df = pd.merge(
        sus_df, 
        norm_df[['pattern_key', 'support']], 
        on='pattern_key', 
        how='left', 
        suffixes=('_sus', '_norm')
    )
    
    # Fill NaN for patterns that never appeared in normal data
    contrast_df['support_norm'] = contrast_df['support_norm'].fillna(0)

    # Calculate Risk Score: (Suspicious Support) / (Normal Support + 1)
    # Higher score = Pattern is more unique to laundering
    contrast_df['risk_score'] = (contrast_df['support_sus'] / (contrast_df['support_norm'] + 1))
    
    # Sort by highest risk
    contrast_df = contrast_df.sort_values(by='risk_score', ascending=False)
    
    contrast_df.to_csv('results/pattern_risk_scores.csv', index=False)
    print("Risk Analysis Complete! Top suspicious signatures identified.")
    print(contrast_df[['edges', 'risk_score']].head(10))

if __name__ == "__main__":
    calculate_pattern_risk()