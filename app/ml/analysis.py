# app/ml/analysis.py
import yfinance as yf
import pandas as pd
import numpy as np
from ..models import Transaction

def get_stock_price(ticker):
    """
    Fetches the last 1 year of closing prices and volumes for a given ticker.
    Example: ticker = "TATASTEEL.NS"
    """
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if hist.empty:
            return pd.DataFrame(columns=['Close', 'Volume'])
        return hist[['Close', 'Volume']]
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return pd.DataFrame(columns=['Close', 'Volume'])

def get_sector_data():
    """
    Downloads historical close prices for major NSE sector indices over the last year.
    """
    sectors = {
        'IT': '^CNXIT',
        'Banking': '^NSEBANK',
        'Pharma': '^CNXPHARMA',
        'Auto': '^CNXAUTO'
    }
    data = {}
    for name, sym in sectors.items():
        try:
            # download returns a DataFrame; extract the 'Close' column safely
            df = yf.download(sym, period="1y", progress=False)
            if not df.empty:
                # Squeeze or flatten column index if MultiIndex returned by yfinance
                if isinstance(df.columns, pd.MultiIndex):
                    data[name] = df['Close'][sym]
                else:
                    data[name] = df['Close']
        except Exception as e:
            print(f"Failed to sync sector data for {name}: {e}")
            
    return pd.DataFrame(data)

def calculate_portfolio_stats(investments):
    """
    Processes user holdings to compute live portfolio valuation and historical asset risk.
    Expects investments to be a list of dictionaries containing asset parameters.
    """
    if not investments:
        return pd.DataFrame(), 0.0, 0.0

    df = pd.DataFrame(investments)
    
    # Calculate vector metrics using Pandas and NumPy
    df['current_value'] = df['amount'] * df['current_price']
    df['return_pct'] = ((df['current_price'] - df['buy_price']) / df['buy_price']) * 100
    
    total_value = float(df['current_value'].sum())
    
    # Calculate portfolio volatility (risk metric) via standard deviation of returns
    portfolio_risk = float(np.std(df['return_pct'])) if len(df) > 1 else 0.0
    
    return df, total_value, portfolio_risk

def get_budget_summary(user_id):
    """
    Queries database logs for a specific user ID and computes their operational budget analytics.
    """
    # Fetch data records from the SQLAlchemy model
    txns = Transaction.query.filter_by(user_id=user_id).all()
    
    if not txns:
        return {
            'income': 0.0,
            'expenses': 0.0,
            'savings_rate': 0.0,
            'by_category': {}
        }
        
    # Convert SQLAlchemy objects to an isolated internal dictionary list mapping
    data_list = []
    for t in txns:
        d = t.__dict__.copy()
        d.pop('_sa_instance_state', None)  # Clean up internal SQLAlchemy state flag
        data_list.append(d)
        
    df = pd.DataFrame(data_list)
    
    # Isolate vector allocations
    income = float(df[df['type'] == 'income']['amount'].sum())
    expenses = float(df[df['type'] == 'expense']['amount'].sum())
    
    # Calculate standard margin parameter safely to avoid division by zero
    if income > 0:
        savings_rate = ((income - expenses) / income) * 100
    else:
        savings_rate = -100.0 if expenses > 0 else 0.0
        
    # Build structural slice breakdown metrics for charts
    expense_df = df[df['type'] == 'expense']
    if not expense_df.empty:
        by_cat = expense_df.groupby('category')['amount'].sum().to_dict()
    else:
        by_cat = {}
        
    return {
        'income': income,
        'expenses': expenses,
        'savings_rate': round(savings_rate, 2),
        'by_category': by_cat
    }