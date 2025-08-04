# utils/data_loader.py

import pandas as pd

def load_nutrition_data(path='data/complete_nutrition_data.csv'):
    try:
        df = pd.read_csv(path)
        return df
    except FileNotFoundError:
        print("❌ File not found.")
        return pd.DataFrame()
