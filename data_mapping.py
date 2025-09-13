import pandas as pd
from thefuzz import process

attendance_file = r"C:\Users\Admin\Desktop\Attendance\attendance_output.csv"
mapping_file    = r"C:\Users\Admin\Desktop\Attendance\Employee_code_map.csv"
output_file     = r"C:\Users\Admin\Desktop\Attendance\attendance_output_mapped.csv"

# Read files
attendance_df = pd.read_csv(attendance_file)
mapping_df = pd.read_csv(mapping_file, names=["Emp_Code", "Employee"])

# Clean the Employee column (drop codes like “116 :”)
attendance_df["Employee_clean"] = (
    attendance_df["Employee"]
    .astype(str)
    .str.split(":", n=1)
    .str[-1]
    .str.strip()
)

# Build a dictionary for fuzzy matching
master_names = mapping_df["Employee"].tolist()

def find_best_match(name):
    best, score = process.extractOne(name, master_names)
    return best if score >= 80 else None   # 80% similarity threshold

attendance_df["Matched_Name"] = attendance_df["Employee_clean"].apply(find_best_match)

# Merge with master using the matched name
merged = attendance_df.merge(
    mapping_df,
    how="left",
    left_on="Matched_Name",
    right_on="Employee"
)

# Clean up columns
merged = merged.drop(columns=["Employee_y"])
merged = merged.rename(columns={
    "Employee_x": "Employee",
    "Emp_Code": "Emp_Code"
})

merged.to_csv(output_file, index=False, encoding="utf-8")
print("File with fuzzy-matched Emp_Code saved as:", output_file)
