from enum import Enum
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pandas as pd
from datetime import datetime


#Simple Market Class that steps forward the time series price data for a single symbol
class Market(gym.Env):
    metadata = {"render_modes": ["chart","log","terminal"]}

    def __init__(self, render_mode=None, marketData = pd.DataFrame({"datetime" : None,
                                                                    "open" : None,
                                                                    "high" : None,
                                                                    "low" : None,
                                                                    "close" : None,
                                                                    "volume" : None,
                                                                    })):
        

        # The environment iterates over time series data. 
        # The iterations are controlled by the environments clock. 
        # Set the clock to the first observation time in the dataset.
        self.clock = marketData.index[0]

        # The market data needs to be globally accessible 
        self.marketData = marketData

        # The last prediction needs to be tracked for calculating error
        self.prediction = 0

        # Assume the distance between the first two observations is the same as the distance between all observations
        # In other words, assume we're sampling prices at a consistent time interval
        self.timeDelta = marketData.index[1] - marketData.index[0]
        

        # Observations are the open, high, low, close, and volume data for the symbol for the given time stamp.
        # Box with a low of 0, high of np.inf, shape of (5,) [o, h, l, c, v] ##how do I represent datetimes? do I need to?##, and dtype float
        self.observation_space = spaces.Box(low = 0, high = np.inf, shape=(5,), dtype=float)

        # The action from the model is a price prediction, a single float with a low of 0, high of inf. 
        self.action_space = spaces.Box(low = 0, high = np.inf, shape=(1,), dtype=float)


        assert render_mode is None or render_mode in self.metadata["render_modes"]
        self.render_mode = render_mode

        """
        If chart rendering is used, configure matplotlib chart
        If log rendering is used, configure logger output
        If terminal rendering is used, configure terminal output
        TODO
        """



    def _get_obs(self):
        return self.marketData.loc[self.clock].to_dict()

    def _get_info(self):
        price = self.marketData.loc[self.clock].to_dict()['close']
        error = self.prediction-price
        return {
            "error": error
        }

    def reset(self, seed=None, options=None):
        # We need the following line to seed self.np_random
        super().reset(seed=seed)

        # reset the clock to the first observation datetime
        self.clock = self.marketData.index[0]

        observation = self._get_obs()
        info = self._get_info()

        return observation, info

    def step(self, action):

        #set the prediction = to the action
        self.prediction = action[0]

        # terminated is true if we have reached the last price observation
        terminated = self.clock == self.marketData.index[-1]

        # increase the clock to move to the next price observation
        if not terminated:
            self.clock = self.clock + self.timeDelta

        # we want to minimize the error. The reward is equal to the inverse of the error
        reward = 1 / (self.prediction - float(self.marketData.loc[self.clock]['close']))
                      
        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, False, info

    def render(self):
        pass

    def _render_frame(self):
        pass

    def close(self):
        pass
