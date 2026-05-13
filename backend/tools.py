import sqlite3
import logging
from datetime import datetime
from typing import Annotated
from pydantic import Field
from agent_framework import tool
database_file = "wc.db"

@tool(approval_mode="never_require")
def search_configs(
    entity: Annotated[str, Field(description="Entity: GPE, GCP, or ME")] = "",
    fund_family: Annotated[str, Field(description="Fund family like Asia Buyout.")] = "",
    fund: Annotated[str, Field(description="Exact fund value from database.")] = "",
    excluded_fund: Annotated[str, Field(description="Exact excluded fund value.")] = "",
    project_code: Annotated[str, Field(description="Exact project code value.")] = "",
    excl_project_code: Annotated[str, Field(description="Exact excluded project code.")] = "",
    project_status: Annotated[str, Field(description="Exact project status value.")] = "",
    excl_project_status: Annotated[str, Field(description="Exact excluded project status.")] = "",
    expense_class: Annotated[str, Field(description="Exact expense class value.")] = "",
    excl_expense_class: Annotated[str, Field(description="Exact excluded expense class.")] = "",
    status: Annotated[str, Field(description="Status: Active or Inactive.")] = ""
) -> str:
    """Search WC configs using filters. Returns single result or all differing fields."""
    logging.info(f"search_configs | entity: {entity}, fund_family: {fund_family}, fund: {fund}, project_code: {project_code},  status: {status}")
    connection = sqlite3.connect(database_file)
    cursor = connection.cursor()
    query = """
        SELECT unique_id, entity, fund_family, fund, excluded_fund,
               project_code, excl_project_code, project_status, excl_project_status,
               expense_class, excl_expense_class, status,
               frequency, email_ops, email_fcr, file_name
        FROM wc_configs WHERE 1=1
    """
    params = []
    def add_filter(field, value):
        nonlocal query
        if value.strip():
            query += f" AND LOWER({field}) = LOWER(?)"
            params.append(value.strip())
    add_filter("entity", entity)
    add_filter("fund_family", fund_family)
    add_filter("fund", fund)
    add_filter("excluded_fund", excluded_fund)
    add_filter("project_code", project_code)
    add_filter("excl_project_code", excl_project_code)
    add_filter("project_status", project_status)
    add_filter("excl_project_status", excl_project_status)
    add_filter("expense_class", expense_class)
    add_filter("excl_expense_class", excl_expense_class)
    add_filter("status", status)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    connection.close()
    logging.info(f"search_configs result | {len(rows)} rows(s) found")
    if not rows:
        return "NO_RESULTS: No configs found with these filters."
    if len(rows) == 1:
        r = rows[0]
        return (
            f"SINGLE_RESULT:\n"
            f"  Unique ID           : {r[0]}\n"
            f"  Entity              : {r[1]}\n"
            f"  Fund Family         : {r[2]}\n"
            f"  Fund                : {r[3]}\n"
            f"  Excluded Fund       : {r[4]}\n"
            f"  Project Code        : {r[5]}\n"
            f"  Excl Project Code   : {r[6]}\n"
            f"  Project Status      : {r[7]}\n"
            f"  Excl Project Status : {r[8]}\n"
            f"  Expense Class       : {r[9]}\n"
            f"  Excl Expense Class  : {r[10]}\n"
            f"  Status              : {r[11]}\n"
            f"  Frequency           : {r[12]}\n"
            f"  File Name           : {r[15]}\n"
        )
    
    message = f"MULTIPLE_RESULTS: Found {len(rows)} configs.\n\n"
    message += "DIFFERING_FIELDS:\n"
    fields = [
        (3, "fund", "Fund"),
        (4, "excluded_fund", "Excluded Fund"),
        (5, "project_code", "Project Code"),
        (6, "excl_project_code", "Excl Project Code"),
        (7, "project_status", "Project Status"),
        (8, "excl_project_status", "Excl Project Status"),
        (9, "expense_class", "Expense Class"),
        (10, "excl_expense_class", "Excl Expense Class"),
        (11, "status", "Status"),
    ]

    for col_idx, field_key, label in fields:
        distinct = sorted(set(r[col_idx] for r in rows if r[col_idx]))
        if len(distinct) > 1:
            message += f"\n{label}:\n"
            for val in distinct:
                message += f"  - {val}\n"
    return message

@tool(approval_mode="never_require")
def check_existing(
    entity: Annotated[str, Field(description="Entity name: GPE, GCP, or ME")],
    period: Annotated[str, Field(description="Reporting period like April 2024")]
) -> str:
    """Check if a report was already generated for this entity and period."""
    logging.info(f"check_existing | entity: {entity}, period: {period}")

    connection = sqlite3.connect(database_file)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT unique_id, generated_at, folder_path
        FROM report_history
        WHERE UPPER(entity) = UPPER(?)
        AND LOWER(period) = LOWER(?)
        ORDER BY generated_at DESC
    """, (entity, period))
    rows = cursor.fetchall()
    connection.close()
    if not rows:
        logging.info(f"No existing report | entity: {entity}, period: {period}")
        return f"NO_EXISTING: No report found for {entity} / {period}. Safe to generate."
    logging.info(f"Existing report found | entity: {entity}, period: {period}")
    message = f"ALREADY_EXISTS: Report already generated for {entity} / {period}:\n\n"
    for row in rows:
        message += (
            f"  Unique ID   : {row[0]}\n"
            f"  Generated At: {row[1]}\n"
            f"  Folder Path : {row[2]}\n\n"
        )
    message += "Ask the user: regenerate or access existing?"
    return message

@tool(approval_mode="never_require")
def trigger_rpa(
    entity: Annotated[str, Field(description="Entity name: GPE, GCP, or ME")],
    period: Annotated[str, Field(description="Reporting period like April 2024")],
    unique_id: Annotated[str, Field(description="Unique ID of the WC report config")]
) -> str:
    """Record the WC report generation."""
    logging.info(f"trigger_rpa | entity: {entity}, period: {period}, unique_id: {unique_id}")
    folder_path = f"//shared/reports/{entity.upper()}/{period.replace(' ', '_')}/"
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    connection = sqlite3.connect(database_file)
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO report_history (entity, unique_id, period, generated_at, folder_path)
        VALUES (?, ?, ?, ?, ?)
    """, (entity.upper(), unique_id, period, generated_at, folder_path))
    connection.commit()
    connection.close()
    logging.info(f"Report saved | unique_id: {unique_id}, folder_path: {folder_path}")
    return (
        f"RPA_SUCCESS:\n"
        f"  Unique ID   : {unique_id}\n"
        f"  Entity      : {entity.upper()}\n"
        f"  Period      : {period}\n"
        f"  Generated At: {generated_at}\n"
        f"  Folder Path : {folder_path}\n"
    )

@tool(approval_mode="never_require")
def notify_support(
    reason: Annotated[str, Field(description="Why this alert is being raised")],
    details: Annotated[str, Field(description="Details of what went wrong")]
) -> str:
    """Log a support alert when something fails."""
    logging.warning(f"Support alert | reason: {reason} | details: {details}")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open("support_alerts.log", "a") as log_file:
        log_file.write(f"[{timestamp}] {reason} | {details}\n")
    return f"SUPPORT_NOTIFIED: Alert saved at {timestamp}."