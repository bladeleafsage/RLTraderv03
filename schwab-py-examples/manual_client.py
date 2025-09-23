from schwab import auth, client
import keyring
import httpx
import os
import json

api_key = keyring.get_password("schwab-key", "dev")
app_secret = keyring.get_password("schwab-secret", "dev")

if not api_key and not app_secret:
    with open(".\\tmp\\api_key.json") as file:
        api_data = json.load(file)
    api_key = api_data["api_key"]
    app_secret = api_data["app_secret"]

# callback_url = "https://127.0.0.1:8182"
# token_path = "./token.json"

from schwab.auth import client_from_manual_flow

# Follow the instructions on the screen to authenticate your client.
c = auth.client_from_manual_flow(
        api_key=api_key,
        app_secret=app_secret,
        callback_url='https://127.0.0.1:8182',
        token_path=".\\tmp\\token.json")

resp = c.get_price_history_every_day('AAPL')
assert resp.status_code == httpx.codes.OK
history = resp.json()