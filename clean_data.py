import glob
import pandas as pd

raw_file = [f for f in glob.glob("*.csv") if not f.startswith("cleaned_")][0]
df = pd.read_csv(raw_file)
print(f"Initial Shape: {df.shape[0]} rows, {df.shape[1]} columns")

# 1. Remove duplicate EmpIDs
dups = df.duplicated(subset=["EmpID"]).sum()
df = df.drop_duplicates(subset=["EmpID"], keep="first").copy()

# 2. Trim whitespace in text columns
for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].str.strip()

# 3. Standardize BusinessTravel labels
df["BusinessTravel"] = df["BusinessTravel"].replace({
    "TravelRarely": "Travel_Rarely",
    "Travel-Frequently": "Travel_Frequently"
})

# 4. Fill missing YearsWithCurrManager with median
nulls = df["YearsWithCurrManager"].isnull().sum()
df["YearsWithCurrManager"] = df["YearsWithCurrManager"].fillna(df["YearsWithCurrManager"].median())

# 5. Drop zero-variance constant columns
constant_cols = [col for col in df.columns if df[col].nunique() <= 1]
df = df.drop(columns=constant_cols)

df.to_csv("cleaned_hr_data.csv", index=False)
print(f"Removed {dups} duplicate EmpIDs, filled {nulls} nulls, dropped {constant_cols}.")
print(f"Saved cleaned_hr_data.csv -> {df.shape[0]} rows, {df.shape[1]} columns.")
