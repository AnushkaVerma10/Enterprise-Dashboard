import pandas as pd
from sqlalchemy import create_engine, text

# -----------------------------
# Step 0: MySQL connection
# -----------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

department = 'Operations'

with engine.connect() as conn:
    conn.execute(text("DELETE FROM department_metrics WHERE department='Operations'"))
    conn.commit()

# -----------------------------
# Step 1: Read Operations CSV
# -----------------------------
raw_df = pd.read_csv("/Users/anushkaverma/Desktop/Project/Operations/Operations.csv", header=None)

# -----------------------------
# Step 2: Helper function to clean numeric values
# -----------------------------
def clean_numeric(val):
    if pd.isna(val) or str(val).strip() == '' or str(val).strip() == '—':
        return 0.0   # no NULLs
    val = str(val).replace(',', '').replace('%', '').replace('₹', '').replace('lakh', '').strip()
    try:
        return float(val)
    except:
        return 0.0

# -----------------------------
# Step 3: Helper function to safely get years
# -----------------------------
def get_years(df_slice):
    return pd.to_numeric(df_slice.iloc[:, 0], errors='coerce').dropna().astype(int).values

# -----------------------------
# Step 4: Initialize tidy rows
# -----------------------------
rows = []

# -----------------------------
# Section 1: Utilization Rate
# -----------------------------
util_rate = raw_df.iloc[1:6, 1:2]
util_rate.columns = ['value']
years = get_years(raw_df.iloc[1:6, 0:1])
for year, val in zip(years, util_rate['value']):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Utilization Rate','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(val)})

# -----------------------------
# Section 2: Automation Rate
# -----------------------------
automation = raw_df.iloc[8:13, 1:2]
automation.columns = ['value']
years = get_years(raw_df.iloc[8:13, 0:1])
for year, val in zip(years, automation['value']):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Automation Rate','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(val)})

# -----------------------------
# Section 3: Efficiency Gain %
# -----------------------------
eff_gain = raw_df.iloc[15:20, 1:2]
eff_gain.columns = ['value']
years = get_years(raw_df.iloc[15:20, 0:1])
for year, val in zip(years, eff_gain['value']):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Efficiency Gain','stage':'NA','region':'NA','unit':'ratio',
                 'value': clean_numeric(val)})

# -----------------------------
# Section 4: Revenue per Employee
# -----------------------------
rev_emp = raw_df.iloc[22:27, 1:2]
rev_emp.columns = ['value']
years = get_years(raw_df.iloc[22:27, 0:1])
for year, val in zip(years, rev_emp['value']):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Revenue per Employee','stage':'NA','region':'NA','unit':'crore',
                 'value': clean_numeric(val)})

# -----------------------------
# Section 5: Operating Margin
# -----------------------------
op_margin = raw_df.iloc[29:34, 1:2]
op_margin.columns = ['value']
years = get_years(raw_df.iloc[29:34, 0:1])
for year, val in zip(years, op_margin['value']):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Operating Margin','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(val)})

# -----------------------------
# Section 6: Onsite / Offshore %
# -----------------------------
ons_off = raw_df.iloc[36:41, 1:3]
ons_off.columns = ['Onsite','Offshore']
years   = get_years(raw_df.iloc[36:41, 0:1])
for year, row in zip(years, ons_off.itertuples(index=False)):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Onsite %','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(row.Onsite)})
    rows.append({'department': department, 'year': int(year),
                 'metric':'Offshore %','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(row.Offshore)})

# -----------------------------
# Section 7: Digital vs Traditional Revenue
# -----------------------------
digital_trad = raw_df.iloc[43:48, 1:3]
digital_trad.columns = ['Digital','Traditional']
years        = get_years(raw_df.iloc[43:48, 0:1])
for year, row in zip(years, digital_trad.itertuples(index=False)):
    rows.append({'department': department, 'year': int(year),
                 'metric':'Digital Revenue','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(row.Digital)})
    rows.append({'department': department, 'year': int(year),
                 'metric':'Traditional Revenue','stage':'NA','region':'NA','unit':'%',
                 'value': clean_numeric(row.Traditional)})

# -----------------------------
# Step 8: Convert to DataFrame
# -----------------------------
ops_df = pd.DataFrame(rows, columns=['department','year','metric','stage','region','value','unit'])

# -----------------------------
# Step 9: Remove duplicates
# -----------------------------
ops_df = ops_df.drop_duplicates(subset=['department','year','metric','stage','region'])

# -----------------------------
# Step 11: Insert into MySQL
# -----------------------------
ops_df.to_sql(
    name='department_metrics',
    con=engine,
    if_exists='append',
    index=False
)

print("Rows inserted:", len(ops_df))
print("Operations data imported successfully!")