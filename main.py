import sys
import os
import pandas as pd
from src.clean import clean_data
from src.transform import transform_data
from src.load import load_data
from src.visualize import visualize
from src.extract import extract_data  # ✅ This is your real function

# Run the pipeline
raw_df = extract_data(parameter_id=2, limit=10)  # ✅ Now it will work

if raw_df.empty:
    print("❌ No data extracted. Pipeline stopped.")
    sys.exit()

clean_df = clean_data(raw_df)
if clean_df.empty:
    print("❌ No data after cleaning. Pipeline stopped.")
    sys.exit()

transformed_df = transform_data(clean_df)
if transformed_df.empty:
    print("❌ No data after transformation. Pipeline stopped.")
    sys.exit()

load_data(transformed_df)
visualize(transformed_df)