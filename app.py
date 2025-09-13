import io
import pandas as pd
from thefuzz import process
import streamlit as st
from datetime import datetime


st.set_page_config(page_title="Attendance Mapper", layout="wide")
st.title("📊 Attendance → Employee Code Mapper")

# ---- File upload widgets ----streamlit run app.py

att_file = st.file_uploader("Upload Raw Attendance CSV (Please convert excel file to csv file)", type=["csv"])
map_file = st.file_uploader("Upload Employee–Code Mapping CSV", type=["csv"])

if att_file and map_file:
    year = st.number_input("Year", value=2025, step=1)
    month = st.number_input("Month (1-12)", value=8, step=1, min_value=1, max_value=12)

    if st.button("Process Files"):
        try:
            # ------------- Step 1: Read & transform attendance -------------
            raw = pd.read_csv(att_file, header=None)

            days = raw.iloc[0, 1:]
            intime = raw.iloc[3, 1:]
            outtime = raw.iloc[4, 1:]

            employee_cell = str(raw.iloc[1, 3]).strip()
            if ":" in employee_cell:
                emp_id, emp_name = [x.strip() for x in employee_cell.split(":", 1)]
                employee = f"{emp_id} : {emp_name}"
            else:
                employee = employee_cell

            records = []
            for col, day_label in enumerate(days, start=1):
                label = str(day_label).strip()
                if not label or label.lower() == "nan":
                    continue
                try:
                    day_num = int(label.split()[0])
                except Exception:
                    continue

                date_str = f"{day_num:02d}-{month:02d}-{year}"
                it = str(intime.iloc[col-1]).strip()
                ot = str(outtime.iloc[col-1]).strip()

                if it not in ("", "nan") or ot not in ("", "nan"):
                    records.append([
                        employee,
                        f"{date_str} {ot if ot not in ('', 'nan') else it}",
                        "OUT",
                        "W8",
                        "No",
                        date_str,
                        it if it not in ("", "nan") else "",
                        ot if ot not in ("", "nan") else ""
                    ])

            attendance_df = pd.DataFrame(
                records,
                columns=[
                    "Employee", "Time", "Log Type",
                    "Location / Device ID", "Skip Auto Attendance",
                    "Attendance Date", "IN TIME", "OUT TIME"
                ]
            )

            # ------------- Step 2: Fuzzy-match employee code -------------
            mapping_df = pd.read_csv(map_file, names=["Emp_Code", "Employee"])

            attendance_df["Employee_clean"] = (
                attendance_df["Employee"]
                .astype(str)
                .str.split(":", n=1)
                .str[-1]
                .str.strip()
            )

            master_names = mapping_df["Employee"].tolist()

            def find_best_match(name):
                best, score = process.extractOne(name, master_names)
                return best if score >= 80 else None

            attendance_df["Matched_Name"] = attendance_df["Employee_clean"].apply(find_best_match)

            merged = attendance_df.merge(
                mapping_df, how="left",
                left_on="Matched_Name", right_on="Employee"
            )

            merged = merged.drop(columns=["Employee_y"], errors="ignore")
            merged = merged.rename(columns={"Employee_x": "Employee"})

            month_name = datetime(year, month, 1).strftime("%B")  # e.g. "September"
            file_name = f"attendance_{month_name}_{year}.xlsx"

            # ------------- Step 3: Export result -------------
            towrite = io.BytesIO()
            merged.to_excel(towrite, index=False, engine="openpyxl")
            towrite.seek(0)

            st.success("✅ Processing complete!")
            st.download_button(
                label="📥 Download Processed Excel",
                data=towrite,
                file_name=file_name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            st.error(f"Error: {e}")
else:
    st.info("Please upload both files to continue.")
