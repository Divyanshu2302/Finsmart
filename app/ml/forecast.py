# app/ml/forecast.py
import yfinance as yf
import pandas as pd
from prophet import Prophet

def forecast_sector(ticker, years=1):
    """
    Downloads historical data from yfinance and predicts structural sector movements
    using the Facebook Prophet time-series engine.
    """
    try:
        # Download 5 years of historical baseline data
        df = yf.download(ticker, period='5y', progress=False).reset_index()
        
        if df.empty:
            return pd.DataFrame(columns=['ds', 'yhat', 'yhat_lower', 'yhat_upper'])
        
        # Flatten MultiIndex columns if present in yfinance response
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0] if col[1] == '' else col[0] for col in df.columns]
            
        # Isolate and clean columns to match Prophet specifications ('ds' and 'y')
        df = df[['Date', 'Close']].rename(columns={'Date': 'ds', 'Close': 'y'})
        
        # Handle timezone awareness to strip any offsets from dates
        df['ds'] = pd.to_datetime(df['ds']).dt.tz_localize(None)
        
        # Fit Prophet engine with yearly seasonality enabled
        model = Prophet(yearly_seasonality=True, daily_seasonality=False, weekly_seasonality=False)
        model.fit(df)
        
        # Build evaluation frame matching requested prediction timeline
        future = model.make_future_dataframe(periods=int(years * 365))
        forecast = model.predict(future)
        
        # Extract essential predictions and confidence band bounds
        return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
        
    except Exception as e:
        print(f"Time Series Error forecasting asset {ticker}: {e}")
        return pd.DataFrame(columns=['ds', 'yhat', 'yhat_lower', 'yhat_upper'])