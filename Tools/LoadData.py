import pandas as pd
import sys

def load_data(file = None):
  # Assuming your CSV has a 'Date' column and a 'Value' column
  file = file or None

  if not file:
      print("Provide a filepath")
      exit()

  df = pd.read_csv(file, parse_dates=['datetime'], index_col='datetime')
  return df

if __name__ == '__main__':
  df = load_data(sys.argv[1])
