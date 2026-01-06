# importing libraries
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from fastapi import FastAPI

app = FastAPI(title="NIFTY 50 Summary API")

def generate_summary_df():

    # defining date-time objects
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365)

    # Loading stock symbols (LOCAL project file, NOT C: path)
    stocklist = pd.read_csv("N50.csv")
    symbols = stocklist["Symbol"].unique()
    symbols_ns = [s + ".NS" for s in symbols]

    # Downloading yahoo finance data
    stockdata = yf.download(
        tickers=symbols_ns,
        start=start_date,
        end=end_date,
        progress=False
    )

    # Extracting ONLY Close Prices of the stocks
    closeprice_df = stockdata["Close"].copy()
    closeprice_df.columns = closeprice_df.columns.str.replace(".NS", "", regex=False)

    # dropping DUMMYHDLVR
    closeprice_df = closeprice_df.drop(columns=["DUMMYHDLVR"], errors="ignore")

    # Calculating returns
    returns_df = closeprice_df.pct_change() * 100

    # Creating summary DataFrame
    summary_df = pd.DataFrame({
        "Max_Value": closeprice_df.max(),
        "Min_Value": closeprice_df.min(),
        "Current_Value": closeprice_df.iloc[-1],
        "Avg_Daily_Return_%": returns_df.mean(),
        "Volatility_%": returns_df.std()
    })

    summary_df.reset_index(inplace=True)
    summary_df.rename(columns={"index": "Stock"}, inplace=True)

    return summary_df


@app.get("/")
def home():
    return {"message": "NIFTY 50 API is running"}

@app.get("/summary")
def get_summary():
    df = generate_summary_df()
    return df.round(4).to_dict(orient="records")
