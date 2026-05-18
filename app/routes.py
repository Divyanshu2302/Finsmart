# app/routes.py
import json
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
import plotly.graph_objects as go
import plotly.utils

from .models import Investment, Transaction
from .ml import analysis, advisor, forecast

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/dashboard')
@login_required
def dashboard():
    # 1. Fetch user records from SQLite
    user_investments = Investment.query.filter_by(user_id=current_user.id).all()
    
    # 2. Process data with Pandas analytical layer
    investments_list = []
    for inv in user_investments:
        # Real-world scenario would fetch live ticker price; using purchase price + 15% placeholder for display
        investments_list.append({
            'amount': inv.amount,
            'buy_price': inv.buy_price,
            'current_price': inv.buy_price * 1.15
        })
        
    _, total_wealth, risk_score = analysis.calculate_portfolio_stats(investments_list)
    budget_summary = analysis.get_budget_summary(current_user.id)
    
    # 3. Generate Expense Allocation Pie Chart via Plotly
    pie_json = "{}"
    if budget_summary['by_category']:
        categories = list(budget_summary['by_category'].keys())
        values = list(budget_summary['by_category'].values())
        
        fig = go.Figure(data=[go.Pie(
            labels=categories, 
            values=values, 
            hole=.4,
            marker=dict(colors=['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'])
        )])
        fig.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#1e293b')
        )
        pie_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template(
        'dashboard.html', 
        name=current_user.name, 
        total_wealth=round(total_wealth, 2),
        budget=budget_summary,
        pie_chart_json=pie_json
    )

@main.route('/advisor')
@login_required
def get_advice():
    # Construct input vector from actual user profiles or revert to fallback safely
    user_budget = analysis.get_budget_summary(current_user.id)
    user_investments = Investment.query.filter_by(user_id=current_user.id).all()
    
    investments_list = [{'amount': i.amount, 'buy_price': i.buy_price, 'current_price': i.buy_price * 1.12} for i in user_investments]
    _, _, risk_score = analysis.calculate_portfolio_stats(investments_list)
    
    # Pre-populate metrics array for K-Means classifier
    user_metrics = {
        'equity_pct': 60.0 if investments_list else 10.0, # Baseline fallback values
        'savings_rate': user_budget['savings_rate'],
        'avg_return': 12.5,
        'risk_score': risk_score if risk_score > 0 else 5.0
    }
    
    # Fire up Scikit-learn clustering engine
    advice_payload = advisor.get_risk_profile(user_metrics)
    
    return render_template(
        'advisor.html', 
        profile=advice_payload['profile'], 
        funds=advice_payload['recommendations']
    )

@main.route('/market')
@login_required
def market_analysis():
    # Renders the UI shell containing the selector dropdowns and JS calls
    return render_template('market.html')

@main.route('/api/forecast/<sector>')
@login_required
def get_forecast(sector):
    # Route map linking simple tags to tracking index indices
    tickers = {
        'IT': '^CNXIT',
        'Banking': '^NSEBANK',
        'Pharma': '^CNXPHARMA',
        'Auto': '^CNXAUTO'
    }
    
    target_ticker = tickers.get(sector, '^NSEBANK')
    
    # Generate Prophet projection dataframe over 1 year
    forecast_df = forecast.forecast_sector(target_ticker, years=1)
    
    if forecast_df.empty:
        return jsonify([])
        
    # Standardize string timestamp fields for cross-origin JS consumption
    forecast_df['ds'] = forecast_df['ds'].dt.strftime('%Y-%m-%d')
    
    # Export explicitly formatted record objects
    return jsonify(forecast_df.to_dict(orient='records'))