import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('./Data/log.csv')

df[["Predicted Percentage Close Change", "Percentage Close Change", "Reward"]].plot(kind='line')
plt.show()