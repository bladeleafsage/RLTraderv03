import numpy as np
import sys
import pandas as pd
from gymnasium_env.envs.SingleSymbolMarket import Market
from Tools.LoadData import load_data

from sb3_contrib import RecurrentPPO



testDF = load_data(sys.argv[1])
environment = Market(marketData=testDF)

model = RecurrentPPO.load("./Model/PPO.zip")


obs = environment.reset()[0]
# Cell and hidden state of the LSTM
lstm_states = None
num_envs = 1
# Episode start signals are used to reset the lstm states
episode_starts = np.ones((num_envs,), dtype=bool)

log = pd.DataFrame(columns=["Predicted Percentage Close Change", "Percentage Close Change", "Reward"])

#while True:
for i in range(0,200):
    action, lstm_states = model.predict(obs, state=lstm_states, episode_start=episode_starts, deterministic=True)
    # Note: vectorized environment resets automatically
    action_scaled = action
    obs, rewards, dones, truncated, info = environment.step(action_scaled)
    #print(f"observation: {obs}")
    #print(f"Prediction: {action}, Obs Close = {obs[0][3]}, rewards = {rewards}")
    #print(f"Info: {info}")

    log.loc[len(log)] = [action_scaled[0], obs[3], rewards]
    
    episode_starts = dones
    #vec_env.render("human")


log.to_csv("./Data/log.csv")