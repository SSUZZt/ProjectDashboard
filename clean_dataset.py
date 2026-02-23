
import pandas as pd
import os

RAW_PATH = "data/raw/Project_management.csv"
CLEAN_PATH = "data/clean/cleaned_project_management.csv"

df = pd.read_csv(RAW_PATH)

# Clean column names
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Remove duplicates
df = df.drop_duplicates()

# Convert numeric columns
for col in ["hours_spent", "budget", "actual_cost", "progress"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# Convert dates
for col in ["start_date", "end_date"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

os.makedirs("data/clean", exist_ok=True)
df.to_csv(CLEAN_PATH, index=False)

print("Dataset cleaned successfully")
print("Saved to:", CLEAN_PATH)
