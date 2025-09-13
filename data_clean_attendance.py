import pandas as pd

raw = pd.read_csv(r"C:\Users\Admin\Desktop\Attendance\HO FEED.csv", header=None)
print(raw.head())

days = raw.iloc[0, 1:]      # 1 F, 2 St …
employee = raw.iloc[1, 1]   # "116 : Mamta Chavan"
status = raw.iloc[2, 1:]
intime = raw.iloc[3, 1:]
outtime = raw.iloc[4, 1:]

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

   # Only add a row if at least IN or OUT time exists
    if it not in ("", "nan") or ot not in ("", "nan"):
        records.append([employee, date_str, it, ot, "", "No"])

out = pd.DataFrame(records,
    columns=["Employee","Time","Log Type",
             "Location / Device ID","Skip Auto Attendance",
             "Attendance Date","IN TIME"])
out.to_csv("attendance_output.csv", index=False, encoding="utf-8")








import pandas as pd

# Read raw CSV
raw = pd.read_csv(r"C:\Users\Admin\Desktop\Attendance\HO FEED.csv", header=None)

days = raw.iloc[0, 1:]      # 1 F, 2 St …
employee = raw.iloc[1, 1]   # "116 : Mamta Chavan"
status = raw.iloc[2, 1:]
intime = raw.iloc[3, 1:]
outtime = raw.iloc[4, 1:]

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

    # Only add a row if at least IN or OUT time exists
    if it not in ("", "nan") or ot not in ("", "nan"):
        records.append([employee, date_str, it, ot, "", "No"])

# Create DataFrame
out = pd.DataFrame(records,
    columns=["Employee", "Attendance Date", "IN TIME", "OUT TIME",
             "Location / Device ID", "Skip Auto Attendance"])

# Save to CSV
out.to_csv(r"C:\Users\Admin\Desktop\Attendance\attendance_output.csv", index=False, encoding="utf-8")
