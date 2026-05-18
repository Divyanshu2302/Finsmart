# app/ml/advisor.py
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Static recommendation assets mapped to specific risk profiles
MF_RECOMMENDATIONS = {
    'Conservative': ['SBI Liquid Fund', 'HDFC Short Term Debt Fund', 'ICICI Prudential Savings Fund'],
    'Moderate': ['Mirae Asset Large Cap Fund', 'Axis Bluechip Fund', 'Parag Parikh Flexi Cap Fund'],
    'Aggressive': ['Nippon India Small Cap Fund', 'Quant Mid Cap Fund', 'Tata Digital India Fund']
}

def get_risk_profile(portfolio_stats):
    """
    Evaluates an individual user's parameters against a benchmark pool.
    portfolio_stats keys: equity_pct, savings_rate, avg_return, risk_score
    """
    # 1. Standard benchmark reference profiles representing the broader market distribution
    # Layout: [equity_pct, savings_rate, avg_return, risk_score]
    base_market_pool = np.array([
        # Conservative archetypes (High savings, low equity/risk/return)
        [10.0, 45.0, 6.0, 1.2], [15.0, 50.0, 6.5, 1.8], [20.0, 35.0, 7.0, 2.1],
        # Moderate archetypes (Balanced equity, moderate returns/risk)
        [45.0, 30.0, 11.5, 7.2], [50.0, 25.0, 12.0, 8.5], [55.0, 22.0, 13.1, 9.8],
        # Aggressive archetypes (High equity/returns/risk, lower cash savings)
        [80.0, 20.0, 16.5, 14.5], [85.0, 15.0, 18.0, 17.2], [92.0, 10.0, 22.5, 21.0]
    ])
    
    # 2. Package the current user metrics 
    user_vector = np.array([[
        float(portfolio_stats.get('equity_pct', 0.0)),
        float(portfolio_stats.get('savings_rate', 0.0)),
        float(portfolio_stats.get('avg_return', 0.0)),
        float(portfolio_stats.get('risk_score', 0.0))
    ]])
    
    # Vertically stack everything so we scale features accurately across the board
    full_dataset = np.vstack([base_market_pool, user_vector])
    
    scaler = StandardScaler()
    scaled_dataset = scaler.fit_transform(full_dataset)
    
    # Split back into pool and user
    scaled_pool = scaled_dataset[:-1]
    scaled_user = scaled_dataset[-1:]
    
    # 3. Fit K-Means on the benchmark pool
    model = KMeans(n_clusters=3, random_state=42, n_init='auto')
    pool_labels = model.fit_predict(scaled_pool)
    
    # 4. Map cluster labels dynamically based on average equity allocation
    # This prevents randomness from scrambling the labels on re-runs
    df_pool = pd.DataFrame(base_market_pool, columns=['equity', 'savings', 'return', 'risk'])
    df_pool['cluster'] = pool_labels
    mean_equity = df_pool.groupby('cluster')['equity'].mean().sort_values()
    
    cluster_mapping = {
        mean_equity.index[0]: 'Conservative',
        mean_equity.index[1]: 'Moderate',
        mean_equity.index[2]: 'Aggressive'
    }
    
    # 5. Predict the user's specific cluster
    user_cluster_id = model.predict(scaled_user)[0]
    assigned_profile = cluster_mapping[user_cluster_id]
    
    return {
        'profile': assigned_profile,
        'recommendations': MF_RECOMMENDATIONS[assigned_profile]
    }