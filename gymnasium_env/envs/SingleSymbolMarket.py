from enum import Enum
import gymnasium as gym
from gymnasium import spaces
from gymnasium.spaces import Box
import numpy as np
import pandas as pd
import sys
from Tools.LoadData import load_data
from datetime import datetime
from gymnasium.utils.env_checker import check_env
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation



#Simple Market Class that steps forward the time series price data for a single symbol
#Provide a market data frame that includes all market data for the training run
class Market(gym.Env):
    metadata = {"render_modes": ["chart","log","terminal"]}

    def __init__(self, render_mode=None, marketData = pd.DataFrame(columns=["datetime",
                                                                            "open",
                                                                            "high",
                                                                            "low",
                                                                            "close",
                                                                            "volume",
                                                                            ])):
        
        self.current_step = 0
        # The environment iterates over time series data. 
        # The iterations are controlled by the environments clock. 
        # Set the clock to the first observation time in the dataset.
        self.clock = marketData.index[self.current_step]

        # The market data needs to be globally accessible 
        self.marketData = marketData

        # The last prediction needs to be tracked for calculating error
        self.prediction = 0

        # The previous close price needs to be track for generating the observation space and normalizing observations.
        self.previous_close = marketData['close'].iloc[-1]

        # Assume the distance between the first two observations is the same as the distance between all observations
        # In other words, assume we're sampling prices at a consistent time interval
        self.timeDelta = marketData.index[1] - marketData.index[0]
        
        # Precompute mean/std for log volume (fit once on dataset)
        log_vol = np.log(self.marketData["volume"] + 1)
        self.log_vol_mean = log_vol.mean()
        self.log_vol_std  = log_vol.std()


        # Observations are the open, high, low, close, and volume data for the symbol for the given time stamp.
        # Box with a low of 0, high of np.inf, shape of (5,) [o, h, l, c, v] ##how do I represent datetimes? do I need to?##, and dtype float
        self.observation_space, self.bounds = self.make_obs_space()

        # The action from the model is a price prediction, a single float with a low of 0, high of inf. 
        # self.action_space = spaces.Box(low = 0, high = self.bounds['close_rel'], shape=(1,), dtype=np.float32)
        self.action_space = self.make_action_space(self.bounds)



        assert render_mode is None or render_mode in self.metadata["render_modes"]
        self.render_mode = render_mode
        """
        If chart rendering is used, configure matplotlib chart
        If log rendering is used, configure logger output
        If terminal rendering is used, configure terminal output
        TODO
        """
        if render_mode == "chart":
            # Set up the Matplotlib figure and axes
            plt.ion()
            self.chartData = pd.DataFrame(columns=["Predicted", "Actual"], index = pd.DatetimeIndex([]))
            self.fig, self.ax = plt.subplots()
            self.ax.set_title('Training Render')
            self.ax.set_xlabel('Datetime')
            self.ax.set_ylabel('Percentage Change')
            self.predictLine, = self.ax.plot(self.chartData.index , self.chartData['Predicted'], 'o-', label='Predicted') 
            self.actualLine, = self.ax.plot(self.chartData.index, self.chartData['Actual'], 'o-', label='Actual')
            self.ax.legend()

            # Display the plot
            plt.show()


    def _get_obs(self):
        #return self.marketData.loc[self.clock].to_numpy()
        row = self.marketData.loc[self.clock]
        #print(f"Close: {row['close']}, Previous Close: {self.previous_close}")
        obs = self.transform_observation(row, self.previous_close, self.bounds)
        return obs

    def _get_info(self):
        row = self.marketData.loc[self.clock]
        return {"index" : self.clock, "current_close" : row['close'], "prev_close": self.previous_close}

    def reset(self, seed=None, options=None):
        # We need the following line to seed self.np_random
        super().reset(seed=seed)

        self.current_step = 0
        # The environment iterates over time series data. 
        # The iterations are controlled by the environments clock. 
        # Set the clock to the first observation time in the dataset.
        self.clock = self.marketData.index[self.current_step]

        observation = self._get_obs()
        info = self._get_info()

        return observation, info

    def step(self, action):

        #set the prediction = to the action
        self.prediction = action[0] * .01

        # terminated is true if we have reached the last price observation
        terminated = self.clock == self.marketData.index[-1]
        

        self.previous_close = self.marketData.loc[self.clock]['close']

        # increase the clock to move to the next price observation
        if not terminated:
            self.current_step += 1
            self.clock = self.marketData.index[self.current_step]
        else:
            self.close()
            

        # Annotate with new date upon updating. We want to minimize the error:
        # 09/23/25:  reward function call, generated by chatgpt
        # 09/23/25:  R = abs(Actual - Predicted)
        # reward = 1 / (self.prediction - float(self.marketData.loc[self.clock]['close']))
        actual = self.marketData.loc[self.clock]['close']
        reward = self.compute_reward_squared(self.prediction, actual, self.previous_close)
        
        if self.render_mode == 'chart':
            self.render(self.prediction, reward, self.clock)
        
        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, False, info

    def render(self, prediction, change, timestamp):

        self.chartData.loc[timestamp] = [prediction, change]
        #print(self.chartData)
        # Set the new data for the prediction line object
        self.predictLine.set_xdata(self.chartData.index)
        self.predictLine.set_ydata(self.chartData['Predicted'])

        # Set the new data for the actual change line object
        self.actualLine.set_xdata(self.chartData.index)
        self.actualLine.set_ydata(self.chartData['Actual'])

        # Adjust the plot's axis limits automatically to fit the new data
        self.ax.relim()
        self.ax.autoscale_view()

        # Redraw the canvas
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
        #plt.pause(0.1)
        return self.predictLine, self.actualLine

    def _render_frame(self):
        pass

    def close(self):
        plt.ioff()
        plt.show(block=True)


    def compute_bound_from_history(self, arr, percentile=99.9, safety=1.5, min_bound=1e-6):
        """
        Compute a symmetric bound around 0 based on empirical percentiles.
        """
        arr = arr[~np.isnan(arr) & ~np.isinf(arr)]
        if arr.size == 0:
            return min_bound
        p = np.percentile(np.abs(arr), percentile)
        return max(p * safety, min_bound)


    def make_obs_space(self, percentile=99.9, safety=1.5):
        """
        Given the OHLCV marketdata, compute per-feature bounds and return a Gymnasium Box space.

        Parameters
        ----------
        self : gymnasium environment
            The environment to compute bounds for.
        percentile : float
            Percentile used for bound estimation (e.g. 99.9).
        safety : float
            Safety multiplier applied on top of percentile.
        """
        
        data = self.marketData
        prev_c = self.previous_close

        o = data["open"].astype(float).values
        h = data["high"].astype(float).values
        l = data["low"].astype(float).values
        c = data["close"].astype(float).values
        v = data["volume"].astype(float).values

        open_rel = (o / prev_c) - 1.0
        high_rel = (h / prev_c) - 1.0
        low_rel = (l / prev_c) - 1.0
        close_rel = (c / prev_c) - 1.0

        # Log volume
        logvol = np.log1p(v)

        # Compute bounds
        open_bound = self.compute_bound_from_history(open_rel, percentile, safety)
        high_bound = self.compute_bound_from_history(high_rel, percentile, safety)
        low_bound = self.compute_bound_from_history(low_rel, percentile, safety)
        close_bound = self.compute_bound_from_history(close_rel, percentile, safety)
        logvol_bound = self.compute_bound_from_history(logvol, percentile, safety)

        lows = np.array([
            -open_bound,
            -high_bound,
            -low_bound,
            -close_bound,
            -logvol_bound
        ], dtype=np.float32)

        highs = -lows

        obs_space = Box(low=lows, high=highs, dtype=np.float32)

        return obs_space, {
            "open_rel": open_bound,
            "high_rel": high_bound,
            "low_rel": low_bound,
            "close_rel": close_bound,
            "logvol": logvol_bound,
        }

    def make_action_space(self, bounds):
        """
        Define an action space for predicting the next close return.
        
        Parameters
        ----------
        bounds : dict
            Per-feature bounds from make_obs_space_from_df()
        
        Returns
        -------
        gymnasium.spaces.Box
            Action space for the agent.
        """
        close_bound = bounds["close_rel"]
        #close_bound = .01

        low = np.array([-close_bound], dtype=np.float32)
        high = np.array([close_bound], dtype=np.float32)
        return Box(low=low, high=high, dtype=np.float32)


    def transform_observation(self, row, prev_close, bounds):
        """
        Transform a single row of market data into normalized observation features.
        Parameters
        ----------
        row : pd.Series
            Single row from marketData containing OHLCV.
        prev_close : float
            Previous close price.
        bounds : dict
            Feature-wise bounds computed from training data.
        """
        open_rel = (row["open"] / prev_close) - 1.0
        high_rel = (row["high"] / prev_close) - 1.0
        low_rel = (row["low"] / prev_close) - 1.0
        close_rel = (row["close"] / prev_close) - 1.0


        # Log volume
        log_volume = np.log(row["volume"] + 1)
        log_volume_norm = (log_volume - self.log_vol_mean) / self.log_vol_std



        obs = np.array([
        np.clip(open_rel, -bounds["open_rel"], bounds["open_rel"]),
        np.clip(high_rel, -bounds["high_rel"], bounds["high_rel"]),
        np.clip(low_rel, -bounds["low_rel"], bounds["low_rel"]),
        np.clip(close_rel, -bounds["close_rel"], bounds["close_rel"]),
        np.clip(log_volume_norm, -bounds["logvol"], bounds["logvol"]),
        ], dtype=np.float32)


        return obs

    def compute_reward(self, action, next_close, prev_close):
        """
        Reward is negative absolute error between predicted and actual next close return.


        Parameters
        ----------
        action : float
        Predicted next close return (in the same domain as close_rel).
        next_close : float
        Actual next close price.
        prev_close : float
        Previous close price.

        self.compute_reward(action[0], actual, self.previous_close)
        Returns
        -------
        float
        Reward value (higher is better).
        """
        # Actual next close return
        actual_return = (next_close / prev_close) - 1.0


        # Reward as negative absolute error (same domain as close_rel)
        reward = -abs(action - actual_return)
        return reward




    def compute_reward_squared(self, action, next_close, prev_close):
        """
        Reward is negative squared error between predicted and actual next close return.


        Parameters
        ----------
        action : float
            Predicted next close return (in the same domain as close_rel).
        next_close : float
            Actual next close price.
        prev_close : float
         Previous close price.


        Returns
        -------
        float
        Reward value (higher is better).
        """
        # Actual next close return
        actual_return = (next_close / prev_close) - 1.0


        # Reward as negative squared error
        reward = -(action - actual_return) ** 2
        return reward
    
    def rel_to_price(self, action, prev_close):
        """
        Convert a predicted relative return back into a price.


        Parameters
        ----------
        action : float
        Predicted next close return (in the same domain as close_rel).
        prev_close : float
        Previous close price.


        Returns
        -------
        float
        Predicted next close price.
        """
        return (1.0 + action) * prev_close

if __name__ == '__main__':
    data = load_data(sys.argv[1])
    env = Market(marketData=data)
    print(check_env(env))
    # Example usage:
    # obs_space, bounds = make_obs_space_from_csv(["2020-07-01.csv", "2020-07-02.csv"])
    # print(obs_space)
    # print(bounds)