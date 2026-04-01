import pandas as pd
from sqlalchemy import create_engine, text

# -----------------------------
# DB connection
# -----------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

department = "Marketing"

with engine.connect() as conn:
    conn.execute(text("DELETE FROM department_metrics WHERE department='Marketing'"))
    conn.commit()
# -----------------------------
# Read CSV
# -----------------------------
raw_df = pd.read_csv(
    "/Users/anushkaverma/Desktop/Project/Marketing/Marketing.csv",
    header=None
)

# -----------------------------
# Helpers
# -----------------------------
def clean_numeric(val):
    if pd.isna(val) or str(val).strip() in ("", "—"):
        return 0.0
    return float(
        str(val)
        .replace("%", "")
        .replace(",", "")
        .strip()
    )

def get_years(df):
    return pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna().astype(int)

rows = []

# -----------------------------
# 1️⃣ Website Visits
# -----------------------------
df = raw_df.iloc[1:6, :2]
df.columns = ["Year", "Value"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Website Visits",
        "stage": "NA",
        "region": "NA",
        "unit": "Mn",
        "value": clean_numeric(r["Value"])
    })

# -----------------------------
# 2️⃣ Followers & YoY Growth
# -----------------------------
df = raw_df.iloc[8:13, :3]
df.columns = ["Year", "Followers", "YoY"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Followers",
        "stage": "NA",
        "region": "NA",
        "unit": "Mn",
        "value": clean_numeric(r["Followers"])
    })
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Followers YoY Growth",
        "stage": "NA",
        "region": "NA",
        "unit": "ratio",
        "value": clean_numeric(r["YoY"])
    })

# -----------------------------
# 3️⃣ Revenue Growth
# -----------------------------
df = raw_df.iloc[15:20, :2]
df.columns = ["Year", "Value"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Revenue Growth",
        "stage": "NA",
        "region": "NA",
        "unit": "ratio",
        "value": clean_numeric(r["Value"])
    })

# -----------------------------
# 4️⃣ Large Deals
# -----------------------------
df = raw_df.iloc[22:27, :3]
df.columns = ["Year", "Deals", "Value"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Large Deals Signed",
        "stage": "NA",
        "region": "NA",
        "unit": "count",
        "value": clean_numeric(r["Deals"])
    })
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Total Deal Value USD bn",
        "stage": "NA",
        "region": "NA",
        "unit": "USD bn",
        "value": clean_numeric(r["Value"])
    })

# -----------------------------
# 5️⃣ Top Clients Revenue
# -----------------------------
df = raw_df.iloc[29:34, :3]
df.columns = ["Year", "Top5", "Top10"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Top 5 Clients Revenue",
        "stage": "NA",
        "region": "NA",
        "unit": "%",
        "value": clean_numeric(r["Top5"])
    })
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Top 10 Clients Revenue",
        "stage": "NA",
        "region": "NA",
        "unit": "%",
        "value": clean_numeric(r["Top10"])
    })

# -----------------------------
# 6️⃣ Industry Vertical Revenue Share (FIXED)
# -----------------------------
df = raw_df.iloc[36:44, :2]
df.columns = ["Industry", "Value"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": 0,
        "metric": f"{r['Industry']} Revenue Share",
        "stage": "NA",
        "region": "NA",
        "unit": "%",
        "value": clean_numeric(r["Value"])
    })

# -----------------------------
# 7️⃣ Region Revenue Share (FIXED)
# -----------------------------
df = raw_df.iloc[46:66, :3]
df.columns = ["Year", "Region", "Value"]

for _, r in df.iterrows():
    rows.append({
        "department": department,
        "year": int(r["Year"]),
        "metric": "Revenue Share",
        "stage": "NA",
        "region": r["Region"],
        "unit": "%",
        "value": clean_numeric(r["Value"])
    })

# -----------------------------
# Final insert
# -----------------------------
marketing_df = pd.DataFrame(rows).drop_duplicates()

marketing_df.to_sql(
    "department_metrics",
    engine,
    if_exists="append",
    index=False
)

print("Rows inserted:", len(marketing_df))
print("Marketing data imported successfully!")