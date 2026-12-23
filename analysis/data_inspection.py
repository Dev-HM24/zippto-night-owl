
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")

print("=" * 60)
print("ZIP PTO NIGHT OWL - DATA INSPECTION")
print("=" * 60)

for file in sorted(RAW_DIR.glob("*.csv")):

    df = pd.read_csv(file, low_memory=False)

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("Total rows:", len(df))
    print("Total columns:", len(df.columns))

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 3 Rows:")
    print(df.head(3).to_string(index=False))

cost_file = RAW_DIR / "cost_sheet.json"

if cost_file.exists():
    print("\nCOST SHEET:")
    print(cost_file.read_text(encoding="utf-8"))

print("\nDATA INSPECTION COMPLETED")
