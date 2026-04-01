import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

department = "HR"

with engine.connect() as conn:
    conn.execute(text("DELETE FROM department_metrics WHERE department='HR'"))
    conn.commit()

raw = pd.read_csv(
    "/Users/anushkaverma/Desktop/Project/HR/HR.csv",
    header=None,
    dtype=str
).fillna("")

# ---------------------------
# HELPERS
# ---------------------------
def num(x):
    x = str(x).replace(",", "").replace("%", "").replace("lakh", "").strip()
    try:
        return float(x)
    except:
        return None

def is_year(x):
    try:
        return 2000 <= int(float(x)) <= 2100
    except:
        return False

rows = []

# ---------------------------
# SINGLE METRICS
# ---------------------------
single_metrics = {
    "Average Performance Score (Post Training)": "score",
    "Productivity Improvement (After Training)": "%",
    "Employees Performance Improvement Percentage": "%",
    "Training_Completion_Rate": "%"
}

for i in raw.index:
    if raw.iloc[i, 0] == "Year":
        header = raw.iloc[i].to_string()
        for metric, unit in single_metrics.items():
            if metric in header:
                for r in raw.iloc[i+1:i+6].itertuples(index=False):
                    if is_year(r[0]):
                        rows.append({
                            "department": department,
                            "year": int(float(r[0])),
                            "metric": metric.replace("_", " "),
                            "stage": "NA",
                            "region": "NA",
                            "unit": unit,
                            "value": num(r[1])
                        })

# ---------------------------
# TRAINING COVERAGE
# ---------------------------
for i in raw.index:
    if raw.iloc[i, 0] == "Year" and "Training Coverage" in raw.iloc[i].to_string():
        for r in raw.iloc[i+1:i+6].itertuples(index=False):
            if is_year(r[0]):
                y = int(float(r[0]))
                rows += [
                    {"department": department, "year": y, "metric": "Total Employees",
                     "stage": "NA", "region": "NA", "unit": "count", "value": num(r[1])},
                    {"department": department, "year": y, "metric": "Employees Trained",
                     "stage": "NA", "region": "NA", "unit": "count", "value": num(r[2])},
                    {"department": department, "year": y, "metric": "Training Coverage",
                     "stage": "NA", "region": "NA", "unit": "%", "value": num(r[3])}
                ]

# ---------------------------
# REVENUE TABLE
# ---------------------------
for i in raw.index:
    if raw.iloc[i, 0] == "Year" and "Revenue (" in raw.iloc[i].to_string():
        for r in raw.iloc[i+1:i+6].itertuples(index=False):
            if is_year(r[0]):
                y = int(float(r[0]))
                rows += [
                    {"department": department, "year": y, "metric": "Revenue",
                     "stage": "NA", "region": "NA", "unit": "crore", "value": num(r[1])},
                    {"department": department, "year": y, "metric": "Headcount",
                     "stage": "NA", "region": "NA", "unit": "count", "value": num(r[2])},
                    {"department": department, "year": y, "metric": "Revenue per Employee",
                     "stage": "NA", "region": "NA", "unit": "lakh", "value": num(r[3])}
                ]

# ---------------------------
# BEFORE / AFTER BLOCKS
# ---------------------------
ba_metrics = {
    "Performance Scores": ("Performance Score", "score"),
    "Avg Billable Hours per Employee per Month": ("Avg Billable Hours per Employee per Month", "hours"),
    "Revenue Employee": ("Revenue Employee", "lakh"),
    "Defects per 1,000 Units / LOC": ("Defects per 1,000 Units / LOC", "count"),
    "KPI Achievement Percentage": ("KPI Achievement Percentage", "%")
}

for i in raw.index:
    title = raw.iloc[i, 0]
    if title in ba_metrics:
        metric, unit = ba_metrics[title]
        year_row = i + 1
        for r in raw.iloc[year_row+1:year_row+6].itertuples(index=False):
            if is_year(r[0]):
                y = int(float(r[0]))
                rows += [
                    {"department": department, "year": y, "metric": metric,
                     "stage": "Before", "region": "NA", "unit": unit, "value": num(r[1])},
                    {"department": department, "year": y, "metric": metric,
                     "stage": "After", "region": "NA", "unit": unit, "value": num(r[2])}
                ]

# ---------------------------
# INSERT
# ---------------------------
hr_df = pd.DataFrame(rows)

hr_df = pd.DataFrame(rows).drop_duplicates()

hr_df.to_sql("department_metrics", engine, if_exists="append", index=False)

print("Rows inserted:", len(hr_df))
print("HR data imported successfully!")