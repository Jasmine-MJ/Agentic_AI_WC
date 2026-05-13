import sqlite3
import openpyxl

excel_file = "WC_Unbill_Report_Schedule_Nonprod_Org_exp_Class.xlsx"
database_file = "wc.db"

def create_database():
    connection = sqlite3.connect(database_file)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wc_configs (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            entity              TEXT,
            fund_family         TEXT,
            gl_bu               TEXT,
            pcbu                TEXT,
            fund                TEXT,
            excluded_fund       TEXT,
            project_code        TEXT,
            excl_project_code   TEXT,
            project_status      TEXT,
            excl_project_status TEXT,
            expense_class       TEXT,
            excl_expense_class  TEXT,
            status              TEXT,
            file_name           TEXT,
            unique_id           TEXT,
            frequency           TEXT,
            email_ops           TEXT,
            email_fcr           TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS report_history (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            entity       TEXT,
            unique_id    TEXT,
            period       TEXT,
            generated_at TEXT,
            folder_path  TEXT
        )
    """)
    connection.commit()

    workbook = openpyxl.load_workbook(excel_file, read_only=True)
    count = 0
    for sheet_name in workbook.sheetnames:
        sheet = workbook[sheet_name]
        all_rows = list(sheet.iter_rows(values_only=True))
        for row in all_rows[1:]:
            if all(cell is None for cell in row):
                continue
            cursor.execute("""
                INSERT INTO wc_configs (
                    entity, fund_family, gl_bu, pcbu,
                    fund, excluded_fund,
                    project_code, excl_project_code,
                    project_status, excl_project_status,
                    expense_class, excl_expense_class,
                    status, file_name, unique_id,
                    frequency, email_ops, email_fcr
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                sheet_name,
                str(row[1])  if row[1]  else "",
                str(row[2])  if row[2]  else "",
                str(row[3])  if row[3]  else "",
                str(row[4])  if row[4]  else "",
                str(row[5])  if row[5]  else "",
                str(row[6])  if row[6]  else "",
                str(row[7])  if row[7]  else "",
                str(row[8])  if row[8]  else "",
                str(row[9])  if row[9]  else "",
                str(row[10]) if row[10] else "",
                str(row[11]) if row[11] else "",
                str(row[12]) if row[12] else "",
                str(row[13]) if row[13] else "",
                str(row[14]) if row[14] else "",
                str(row[15]) if row[15] else "",
                str(row[16]) if row[16] else "",
                str(row[17]) if row[17] else ""
            ))
            count += 1

    connection.commit()
    connection.close()
    print(f"Done! Saved {count} rows from Excel into the database.")

if __name__ == "__main__":
    create_database()