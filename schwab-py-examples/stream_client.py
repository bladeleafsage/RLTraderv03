from schwab.auth import client_from_token_file
from schwab.auth import easy_client
from schwab.client import Client
from schwab.streaming import StreamClient

import asyncio
import json
import os
import keyring
import pprint
import sys

# Assumes you've already created a token. See the authentication page for more
# information.
api_key = keyring.get_password("schwab-key", "dev")
app_secret = keyring.get_password("schwab-secret", "dev")
acct_id = keyring.get_password("schwab-acct", "dev")

if not api_key and not app_secret:
    with open("api_key.txt") as file:
        api_data = json.load(file)
    api_key = api_data["api_key"]
    app_secret = api_data["app_secret"]

# Follow the instructions on the screen to authenticate your client.
authClient = client_from_token_file(
        api_key=api_key,
        app_secret=app_secret,
        token_path=os.getcwd()+"\\tmp\\token.json")

stream_client = StreamClient(authClient, account_id=acct_id)




async def read_stream():
    fields = [StreamClient.LevelOneEquityFields.SYMBOL, 
              StreamClient.LevelOneEquityFields.ASK_PRICE, 
              StreamClient.LevelOneEquityFields.NET_CHANGE]
    symbols = ['NVDA', 'VOO', 'QQQ']

    await stream_client.login()

    def print_in_place(data):
        #sys.stdout.write('\033[F')  # Move cursor to the beginning of the line
        #sys.stdout.write('\033[K')  # Clear line from cursor to end

        print(data)
        sys.stdout.flush()


    def msg_collapse(message):
        timeS = timeStamp = message['timestamp']
        msg = f"time:{timeS} \n"
        
        for symbol in message['content']:
            for key in symbol.keys():
                msg += f" {key} : {symbol[key]},"
            msg += "\n"
        
        return msg

    def print_message(message):
      os.system("cls")
      #print(message)
      message =  msg_collapse(message)
      print_in_place(message)
    
    def print_standard(message):
        pprint(message)


    # Always add handlers before subscribing because many streams start sending
    # data immediately after success, and messages with no handlers are dropped.
    stream_client.add_level_one_equity_handler(print_standard)
    await stream_client.level_one_equity_subs(['NVDA', 'VOO', 'QQQ'], fields=fields)

   
    while True:
        await stream_client.handle_message()



try:
    asyncio.run(read_stream())
except KeyboardInterrupt:
    print('Exiting Stream')
    stream_client.logout()
    print("stream exited")