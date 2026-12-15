"""Advanced Excel/CSV cleaner: dedupe, trim, normalize, missing-value report."""
import argparse, json
import pandas as pd
def clean(path, out):
    df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
    before = len(df)
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    df = df.drop_duplicates()
    for c in df.select_dtypes(include="object"):
        df[c] = df[c].astype(str).str.strip().replace({"nan": None, "None": None, "": None})
    report = {"rows_before": before, "rows_after": len(df),
              "duplicates_removed": before - len(df),
              "missing_by_column": {c: int(df[c].isna().sum()) for c in df.columns}}
    df.to_csv(out, index=False)
    return report
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("input"); p.add_argument("-o", "--output", default="cleaned.csv")
    a = p.parse_args(); print(json.dumps(clean(a.input, a.output), indent=2))
