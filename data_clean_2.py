import pandas as pd

# Read raw CSV
raw = pd.read_csv(r"C:\Users\Admin\Desktop\Attendance\HO FEED.csv", header=None)

# Extract days, IN and OUT times
days = raw.iloc[0, 1:]
intime = raw.iloc[3, 1:]
outtime = raw.iloc[4, 1:]

# Extract employee ID and name from D2 (row 1, column 3)
employee_cell = str(raw.iloc[1, 3]).strip()   # e.g., "116 : Mamta Chavan"
if ":" in employee_cell:
    emp_id, emp_name = [x.strip() for x in employee_cell.split(":", 1)]
    employee = f"{emp_id} : {emp_name}"
else:
    employee = employee_cell

records = []
year, month = 2025, 8

for col, day_label in enumerate(days, start=1):
    label = str(day_label).strip()
    if not label or label.lower() == "nan":
        continue

    try:
        day_num = int(label.split()[0])
    except:
        continue

    date_str = f"{day_num:02d}-{month:02d}-{year}"
    it = str(intime.iloc[col-1]).strip()
    ot = str(outtime.iloc[col-1]).strip()

    if it not in ("", "nan") or ot not in ("", "nan"):
        records.append([
            employee,
            f"{date_str} {ot if ot not in ('', 'nan') else it}",  # Time
            "OUT",
            "W8",  # Location / Device ID
            "No",  # Skip Auto Attendance
            date_str,
            it if it not in ("", "nan") else "",
            ot if ot not in ("", "nan") else ""
        ])

# Create DataFrame
out = pd.DataFrame(records,
    columns=["Employee", "Time", "Log Type", "Location / Device ID",
             "Skip Auto Attendance", "Attendance Date", "IN TIME", "OUT TIME"])

# Save to CSV
out.to_csv(r"C:\Users\Admin\Desktop\Attendance\attendance_output_3.csv", index=False, encoding="utf-8")
