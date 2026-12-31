"""Read and write the review spreadsheet."""

from __future__ import annotations

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HEADERS = ["name", "last_message", "message", "send", "status", "error"]
WIDTHS = {"name": 26, "last_message": 40, "message": 60, "send": 8, "status": 12, "error": 40}


def write(path, contacts):
    """Write one row per contact. ``contacts`` is a list of dicts with name/preview/message."""
    wb = Workbook()
    ws = wb.active
    ws.title = "wishes"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="128C7E")  # WhatsApp green
    for col, key in enumerate(HEADERS, start=1):
        cell = ws.cell(row=1, column=col, value=key)
        cell.font = header_font
        cell.fill = header_fill
        ws.column_dimensions[cell.column_letter].width = WIDTHS[key]

    for c in contacts:
        ws.append([
            c.get("name", ""),
            c.get("preview", ""),
            c.get("message", ""),
            "yes",       # send: defaults to yes; change to no to skip a contact
            "",          # status
            "",          # error
        ])

    # Wrap the long text columns so reviewing is pleasant.
    for row in ws.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="top")  # last_message
        row[2].alignment = Alignment(wrap_text=True, vertical="top")  # message

    # Dropdown on the "send" column so the user picks yes/no instead of typing.
    dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"D2:D{ws.max_row}")

    ws.freeze_panes = "A2"
    wb.save(path)
    return ws.max_row - 1  # number of contact rows


def read(path):
    """Return a list of row dicts keyed by HEADERS, plus the 1-based sheet row index."""
    wb = load_workbook(path)
    ws = wb["wishes"] if "wishes" in wb.sheetnames else wb.active
    header = [str(c.value).strip().lower() if c.value else "" for c in ws[1]]
    rows = []
    for i, raw in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        record = {}
        for key, val in zip(header, raw):
            record[key] = ("" if val is None else str(val)).strip()
        if not record.get("name"):
            continue
        record["_row"] = i
        rows.append(record)
    return rows


def update_status(path, row_index, status, error=""):
    """Write status/error back into a single row of an existing sheet, in place."""
    wb = load_workbook(path)
    ws = wb["wishes"] if "wishes" in wb.sheetnames else wb.active
    header = [str(c.value).strip().lower() if c.value else "" for c in ws[1]]
    col = {name: idx + 1 for idx, name in enumerate(header)}
    if "status" in col:
        ws.cell(row=row_index, column=col["status"], value=status)
    if "error" in col:
        ws.cell(row=row_index, column=col["error"], value=error)
    wb.save(path)
