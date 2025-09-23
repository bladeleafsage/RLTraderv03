import pandas as pd
import numpy as np
import sys

#partition data into training vs test data and write to training a test files
#arg 1 = dataset to partition
#arg 2 = percentage of data to partition as training data, 1-arg 2 will be test data.

def partition_data(file = None, split_perc = .8):
    # Load dataframe from file
    if not file:
        print("Provide a filepath")
        exit()

    df = pd.read_csv(file, parse_dates=['datetime'], index_col='datetime')


    # Calculate the split point for training data. Default is 80%
    split_point = int(split_perc * len(df))

    # Split the DataFrame into two parts  
    df_train, df_test = np.split(df, [split_point])

    print(f"Writing {split_perc} of data from {file} to .//Data//training.csv")
    df_train.to_csv(".//Data//training.csv")
    print(f"Writing {1-split_perc} of data from {file} to .//Data//test.csv")
    df_test.to_csv(".//Data//test.csv")


if __name__ == "__main__":
    partition_data(sys.argv[1], float(sys.argv[2]))
