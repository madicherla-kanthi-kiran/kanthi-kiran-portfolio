"""Clean Excel/CSV data: trim spaces, drop duplicates, fill missing."""
import sys
try:
    import pandas as pd
except ImportError:
    raise SystemExit("Install pandas: pip install pandas openpyxl")
def clean(path, out):
    df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
    df.columns = [str(c).strip() for c in df.columns]
    df = df.drop_duplicates()
    for c in df.select_dtypes(include="object"):
        df[c] = df[c].astype(str).str.strip().replace({"nan": None, "None": None})
    df.to_csv(out, index=False)
    print(f"Cleaned {len(df)} rows -> {out}")
if __name__ == "__main__":
    clean(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "cleaned.csv")
