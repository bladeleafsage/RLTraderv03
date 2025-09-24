import numpy as np
import sys
import pandas as pd
from gymnasium_env.envs.SingleSymbolMarket import Market
from Tools.LoadData import load_data

from sb3_contrib import RecurrentPPO



trainDF = load_data(sys.argv[1])
#environment = Market(marketData=trainDF, render_mode="chart")
environment = Market(marketData=trainDF, render_mode=None)

#print(f"Bounds: {environment.bounds}")

model = RecurrentPPO("MlpLstmPolicy", environment, verbose=0)
learn_eps = len(trainDF) -1
model.learn(learn_eps, progress_bar=True)
#model.learn(300)

model.save("./Model/PPO")

