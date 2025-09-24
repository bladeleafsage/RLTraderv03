import pandas as pd
import matplotlib.pyplot as plt
import sys
import plotly.express as px
from LoadData import load_data

def plot_ts(df, equity_name="Security"):
  df.drop('volume', axis=1, inplace=True)
  fig = px.line(df, title=f"OHLC Time Series for {equity_name}" )

  columns = set(df.columns.tolist())
  hide_columnes = set(['open', 'high', 'low'])
  show_columns = list(columns-hide_columnes)
  fig.for_each_trace(lambda t: t.update(visible=True if t.name in show_columns else "legendonly"))

  fig.show()



if __name__ == '__main__':
  # Assuming your CSV has a 'Date' column and a 'Value' column
  file = sys.argv[1] or None
  if not file:
    print("Provide a filepath")
    exit()
  df = load_data(file)
  plot_ts(df)