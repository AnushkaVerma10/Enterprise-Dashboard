import pandas as pd
from sqlalchemy import create_engine, text

# -----------------------------
# Step 0: MySQL connection
# -----------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

department = 'Finance'

with engine.connect() as conn:
    conn.execute(text("DELETE FROM department_metrics WHERE department='Finance'"))
    conn.commit()
# -----------------------------
# Step 1: Read Finance CSV
# -----------------------------
raw_df = pd.read_csv("/Users/anushkaverma/Desktop/Project/Finance/Finance.csv")

# -----------------------------
# Step 2: Helper function to clean numeric values
# -----------------------------
def clean_numeric(val):
    if pd.isna(val) or str(val).strip() == '':
        return 0.0   # replace missing with 0
    val = str(val).replace(',', '').replace('%', '').replace('₹', '').replace('lakh', '').strip()
    try:
        return float(val)
    except:
        return 0.0

# -----------------------------
# Step 3: Initialize tidy rows
# -----------------------------
rows = []

# -----------------------------
# Step 4: Convert FY columns into year/value rows
# -----------------------------
fy_cols = [col for col in raw_df.columns if 'FY' in col]  # ['FY2021', 'FY2022', ...]
for _, row in raw_df.iterrows():
    metric_name = row['Metric']
    for fy in fy_cols:
        year = int(fy.replace('FY',''))
        val = clean_numeric(row[fy])
        rows.append({'department': department,
                     'year': year,
                     'metric': metric_name,
                     'stage': 'NA',
                     'region': 'NA',
                     'unit': 'count' if 'Total' in metric_name or 'Assets' in metric_name or 'Debt' in metric_name or 'Capital' in metric_name or 'Investments' in metric_name else 'crore',
                     'value': val})

# -----------------------------
# Step 5: Convert to DataFrame
# -----------------------------
finance_df = pd.DataFrame(rows, columns=['department','year','metric','stage','region','value','unit'])

# -----------------------------
# Step 6: Remove duplicates
# -----------------------------
finance_df = finance_df.drop_duplicates(subset=['department','year','metric','stage','region'])

# -----------------------------
# Step 8: Insert into MySQL
# -----------------------------
finance_df.to_sql(
    name='department_metrics',
    con=engine,
    if_exists='append',
    index=False
)

print("Rows inserted:", len(finance_df))
print("Finance data imported successfully!")