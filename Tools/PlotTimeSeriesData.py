import pandas as pd
import matplotlib.pyplot as plt
import sys

  # Assuming your CSV has a 'Date' column and a 'Value' column
file = sys.argv[1] or None

if not file:
    print("Provide a filepath")
    exit()

df = pd.read_csv(file, parse_dates=['datetime'], index_col='datetime')


# 3. Plot the OHLC data
plt.figure(figsize=(10, 6))
plt.plot(df.index, df['open'], label='Open')
plt.plot(df.index, df['high'], label='High')
plt.plot(df.index, df['low'], label='Low')
plt.plot(df.index, df['close'], label='Close')

plt.title('OHLC Time Series Data')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
#plt.grid(True)
plt.tight_layout()
plt.show()