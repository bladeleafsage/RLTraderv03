import pandas as pd
import sys

  # Assuming your CSV has a 'Date' column and a 'Value' column
file = sys.argv[1] or None

if not file:
    print("Provide a filepath")
    exit()

df = pd.read_csv(file, parse_dates=['datetime'], index_col='datetime')