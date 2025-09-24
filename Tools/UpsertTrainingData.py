from schwab import auth, client
import keyring
import httpx
import os
import json
from pprint import pprint
from datetime import datetime as dt
import pandas as pd
import sys


symbol = sys.argv[1] or 'AAPL' 

api_key = keyring.get_password("schwab-key", "dev")
app_secret = keyring.get_password("schwab-secret", "dev")

if not api_key and not app_secret:
    with open(".\\tmp\\api_key.json") as file:
        api_data = json.load(file)
    api_key = api_data["api_key"]
    app_secret = api_data["app_secret"]

# Follow the instructions on the screen to authenticate your client.
c = auth.client_from_token_file(
        api_key=api_key,
        app_secret=app_secret,
        token_path=".\\tmp\\token.json")

# Get data from schwab api
resp = c.get_price_history_every_five_minutes(symbol)
assert resp.status_code == httpx.codes.OK
history = resp.json()

# Convert to a time series dataframe and save as a csv
timeSeries = pd.DataFrame(history['candles'])
timeSeries['datetime'] = pd.to_datetime(timeSeries['datetime'], unit='ms')
timeSeries = timeSeries.set_index('datetime')

now = str(dt.now().strftime("%Y%m%d_%H%M%S"))

filepath = ".//Data//"+symbol + "_" + now + ".csv"
timeSeries.to_csv(filepath)
print(f"Data written to {filepath}")