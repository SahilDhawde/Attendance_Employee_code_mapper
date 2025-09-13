import io
import pandas as pd
from thefuzz import process
import streamlit as st
from datetime import datetime

# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="Attendance Mapper", layout="wide")
st.title("📊 Attendance → Employee Code Mapper")

att_file = st.file_uploader(
    "Upload Raw Attendance CSV (Please convert Excel file to CSV first)",
    type=["csv"]
)
map_file = st.file_uploader(
    "Upload Employee–Code Mapping CSV",
    type=["csv"]
)

# ---------------- Helper ----------------
def find_best_match(name, master_list):
    best, score = process.extractOne(name, master_list)
    return best if score >= 80 else None


if att_file and map_file:
    year = st.number_input("Year", value=2025, step=1)
    month = st.number_input("Month (1-12)", value=9, step=1, min_value=1, max_value=12)

    if st.button("Process Files"):
        try:
            # ===== Step 1: Read attendance raw CSV =====
            raw = pd.read_csv(att_file, header=None)

            days = raw.iloc[0, 1:]
            intime = raw.iloc[3, 1:]
            outtime = raw.iloc[4, 1:]

            # Employee cell
            employee_cell = str(raw.iloc[1, 3]).strip()
            if ":" in employee_cell:
                emp_id, emp_name = [x.strip() for x in employee_cell.split(":", 1)]
                employee = f"{emp_id} : {emp_name}"
            else:
                employee = employee_cell

            # ===== Step 2: Build IN / OUT records =====
            records_in = []
            records_out = []

            for col, day_label in enumerate(days, start=1):
                label = str(day_label).strip()
                if not label or label.lower() == "nan":
                    continue
                try:
                    day_num = int(label.split()[0])
                except Exception:
                    continue

                date_str = f"{day_num:02d}-{month:02d}-{year}"
                it = str(intime.iloc[col - 1]).strip()
                ot = str(outtime.iloc[col - 1]).strip()

                # IN record
                if it not in ("", "nan"):
                    records_in.append([
                        employee,
                        f"{date_str} {it}",        # Time = date + IN time
                        "IN",
                        "W8",
                        "No",
                        date_str,
                        it,
                        ot if ot not in ("", "nan") else ""
                    ])

                # OUT record
                if ot not in ("", "nan"):
                    records_out.append([
                        employee,
                        f"{date_str} {ot}",        # Time = date + OUT time
                        "OUT",
                        "W8",
                        "No",
                        date_str,
                        it if it not in ("", "nan") else "",
                        ot
                    ])

            columns = [
                "Employee", "Time", "Log Type",
                "Location / Device ID", "Skip Auto Attendance",
                "Attendance Date", "IN TIME", "OUT TIME"
            ]
            attendance_in_df = pd.DataFrame(records_in, columns=columns)
            attendance_out_df = pd.DataFrame(records_out, columns=columns)

            # ===== Step 3: Fuzzy map employee codes =====
            mapping_df = pd.read_csv(map_file, names=["Emp_Code", "Employee"])
            master_names = mapping_df["Employee"].tolist()

            def map_emp(df):
                df["Employee_clean"] = (
                    df["Employee"].astype(str).str.split(":", n=1).str[-1].str.strip()
                )
                df["Matched_Name"] = df["Employee_clean"].apply(
                    lambda x: find_best_match(x, master_names)
                )
                merged = df.merge(
                    mapping_df, how="left",
                    left_on="Matched_Name", right_on="Employee"
                )
                merged = merged.drop(columns=["Employee_y"], errors="ignore")
                merged = merged.rename(columns={"Employee_x": "Employee"})
                return merged

            merged_in = map_emp(attendance_in_df)
            merged_out = map_emp(attendance_out_df)

            # ===== Step 4: Export to Excel =====
            month_name = datetime(year, month, 1).strftime("%B")
            file_in = f"attendance_IN_{month_name}_{year}.xlsx"
            file_out = f"attendance_OUT_{month_name}_{year}.xlsx"

            towrite_in = io.BytesIO()
            towrite_out = io.BytesIO()

            merged_in.to_excel(towrite_in, index=False, engine="openpyxl")
            merged_out.to_excel(towrite_out, index=False, engine="openpyxl")
            towrite_in.seek(0)
            towrite_out.seek(0)

            st.success("✅ Processing complete!")
            st.download_button(
                label="📥 Download IN Logs",
                data=towrite_in,
                file_name=file_in,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            st.download_button(
                label="📥 Download OUT Logs",
                data=towrite_out,
                file_name=file_out,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )



        except Exception as e:
            st.error(f"Error: {e}")

else:
    st.info("Please upload both files to continue.")
