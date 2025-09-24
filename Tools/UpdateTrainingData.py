from schwab import auth
from schwab.client import Client, AsyncClient
import keyring
import httpx
import os
import json
from pprint import pprint
from datetime import datetime
import pandas as pd
from pandas import DataFrame
import sys
from langchain.tools import tool

#Define enums from Schwab api
Period = Client.PriceHistory.Period
PeriodType = Client.PriceHistory.PeriodType
Frequency = Client.PriceHistory.Frequency
FrequencyType = Client.PriceHistory.FrequencyType

@tool(response_format="content_and_artifact")
def get_client() -> tuple[str, AsyncClient | Client]:

    """Authenticate to schwab API with provided credentials and return a  token file client """

    api_key = keyring.get_password("schwab-key", "dev")
    app_secret = keyring.get_password("schwab-secret", "dev")

    if not api_key and not app_secret:
        with open(".\\tmp\\api_key.json") as file:
            api_data = json.load(file)
        api_key = api_data["api_key"]
        app_secret = api_data["app_secret"]

    # Follow the instructions on the screen to authenticate your client.
    c = auth.easy_client(
            api_key=api_key,
            app_secret=app_secret,
            callback_url='https://127.0.0.1:8182',
            token_path=".\\tmp\\token.json"
            )
    
    return "Client created successfully", c

@tool(response_format="content_and_artifact")
def get_price_history(
    symbol: str, 
    c : Client, 
    period_type : PeriodType = PeriodType.DAY,
    period : Period = Period.ONE_YEAR,
    frequency_type : FrequencyType = FrequencyType.MINUTE, 
    frequency : Frequency = Frequency.EVERY_FIVE_MINUTES, 
    start_datetime : datetime = datetime.now(), 
    end_datetime : datetime = datetime.now(),
    need_extended_hours_data : bool = True, 
    need_previous_close : bool = True
    ) -> tuple[str,DataFrame]:

    """ Downloads price history for a symbol as a Pandas dataframe indexed by datetime."""

    # Get data from schwab api
    # Baseline ignores dates provided and reflect similar behavior to get_price_history_every_five_minutes
    resp = c.get_price_history(
        symbol, 
        period_type=period_type, 
        period=period, 
        frequency_type=frequency_type, 
        frequency=frequency
        )
    
    assert resp.status_code == httpx.codes.OK, f"HTTP status code returned error: {resp.text}"
    history = resp.json()

    # Convert to a time series dataframe and save as a csv
    timeSeries = pd.DataFrame(history['candles'])
    timeSeries['datetime'] = pd.to_datetime(timeSeries['datetime'], unit='ms')
    timeSeries = timeSeries.set_index('datetime')

    return resp.text, timeSeries

@tool
def save_price_history(symbol : str, priceHistory : DataFrame) -> str:
    """Save price history for {symbol} to the data folder as a csv named with a timestamp. Returns the save filename. """

    now = str(datetime.now().strftime("%Y%m%d_%H%M%S"))
    filepath = f".//data//raw//{symbol}_{now}.csv"
    priceHistory.to_csv(filepath)
    return filepath


if __name__ == "__main__":
    symbol = sys.argv[1] or None
    assert symbol != None, "Provide a symbol to request data for."
    msg, c = get_client.invoke("")
    msg, df = get_price_history.invoke({
        "symbol":symbol, 
        "c":c
        })
    filename = save_price_history.invoke({
        "symbol":symbol, 
        "priceHistory" : df
        })
    print(f"Saved {filename}")

