import pandas as pd
from sqlalchemy import create_engine
from config import DB_URI
import os

def load_data(df, to_db=True):
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/clean_transformed_air_quality.csv", index=False)
    
    if to_db:
        engine = create_engine(DB_URI)
        df.to_sql("air_quality_data", engine, if_exists='replace', index=False)
        print("Data loaded into DB successfully!")
