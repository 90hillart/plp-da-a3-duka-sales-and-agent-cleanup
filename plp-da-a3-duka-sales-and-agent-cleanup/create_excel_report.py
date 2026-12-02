
from pathlib import Path
import pandas as pd

from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Border,
    Side,
    Alignment
)
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


# --------------------------------------------------
# 1. Paths and configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "duka_sales.csv"
EXCEL_DIR = BASE_DIR / "excel"
OUTPUT_FILE = EXCEL_DIR / "duka_branch_summary.xlsx"

EXCEL_DIR.mkdir(exist_ok=True)

if not DATA_FILE.exists():
    raise FileNotFoundError(
        "duka_sales.csv was not found. "
        "Run python generate_data.py first."
    )


# --------------------------------------------------
# 2. Load and prepare sales data
# --------------------------------------------------

sales = pd.read_csv(DATA_FILE)

sales["order_date"] = pd.to_datetime(
    sales["order_date"]
)

sales["revenue"] = (
    sales["quantity"] * sales["unit_price"]
)

branches = [
    "Nairobi",
    "Mombasa",
    "Kisumu",
    "Nakuru",
    "Eldoret"
]

channels = [
    "In-store",
    "Online",
    "Phone order"
]

region_map = {
    "Nairobi": "Capital",
    "Mombasa": "Coast",
    "Kisumu": "Western",
    "Nakuru": "Rift Valley",
    "Eldoret": "Rift Valley"
}


# --------------------------------------------------
# 3. Create workbook and worksheets
# --------------------------------------------------

wb = Workbook()

ws_sales = wb.active
ws_sales.title = "Sales Data"

ws_mapping = wb.create_sheet("Region Mapping")
ws_branch = wb.create_sheet("Branch Summary")
ws_channel = wb.create_sheet("Branch Channel Summary")


# --------------------------------------------------
# 4. Reusable formatting
# --------------------------------------------------

header_fill = PatternFill(
    fill_type="solid",
    fgColor="142B4A"
)

header_font = Font(
    color="FFFFFF",
    bold=True
)

title_font = Font(
    size=16,
    bold=True,
    color="142B4A"
)

total_fill = PatternFill(
    fill_type="solid",
    fgColor="DDEBF7"
)

thin_border = Border(
    bottom=Side(
        style="thin",
        color="D9E2F3"
    )
)


def format_header(ws, row=1):
    for cell in ws[row]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(
            horizontal="center"
        )


def autofit_columns(ws):
    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(
            column_cells[0].column
        )

        for cell in column_cells:
            if cell.value is not None:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[column_letter].width = min(
            max_length + 3,
            35
        )


def add_excel_table(ws, table_name, reference):
    table = Table(
        displayName=table_name,
        ref=reference
    )

    style = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )

    table.tableStyleInfo = style
    ws.add_table(table)


# --------------------------------------------------
# 5. Sales Data worksheet
# --------------------------------------------------

sales_columns = [
    "order_id",
    "order_date",
    "branch",
    "product",
    "quantity",
    "channel",
    "unit_price",
    "revenue"
]

ws_sales.append(sales_columns)

for row in sales[sales_columns].itertuples(
    index=False,
    name=None
):
    ws_sales.append(list(row))

format_header(ws_sales)

for row in range(2, ws_sales.max_row + 1):
    ws_sales.cell(row, 2).number_format = "yyyy-mm-dd"
    ws_sales.cell(row, 7).number_format = '"KES" #,##0.00'
    ws_sales.cell(row, 8).number_format = '"KES" #,##0.00'

add_excel_table(
    ws_sales,
    "SalesData",
    f"A1:H{ws_sales.max_row}"
)

ws_sales.freeze_panes = "A2"
autofit_columns(ws_sales)


# --------------------------------------------------
# 6. Region Mapping worksheet
# --------------------------------------------------

ws_mapping.append(["Branch", "Region"])

for branch, region in region_map.items():
    ws_mapping.append([branch, region])

format_header(ws_mapping)

add_excel_table(
    ws_mapping,
    "RegionMapping",
    f"A1:B{ws_mapping.max_row}"
)

ws_mapping.freeze_panes = "A2"
autofit_columns(ws_mapping)


# --------------------------------------------------
# 7. Branch Summary worksheet
# --------------------------------------------------

ws_branch["A1"] = "DUKA ELECTRONICS - BRANCH PERFORMANCE"
ws_branch["A1"].font = title_font

branch_headers = [
    "Branch",
    "Total Revenue (KES)",
    "Number of Orders",
    "Region"
]

for col, header in enumerate(branch_headers, start=1):
    ws_branch.cell(row=3, column=col, value=header)

format_header(ws_branch, 3)

first_data_row = 4

for index, branch in enumerate(
    branches,
    start=first_data_row
):
    ws_branch.cell(index, 1, branch)

    # SUMIFS: branch revenue
    ws_branch.cell(
        index,
        2,
        f'=SUMIFS(\'Sales Data\'!$H:$H,'
        f'\'Sales Data\'!$C:$C,A{index})'
    )

    # COUNTIF: number of orders
    ws_branch.cell(
        index,
        3,
        f'=COUNTIF(\'Sales Data\'!$C:$C,A{index})'
    )

    # XLOOKUP: branch region
    ws_branch.cell(
        index,
        4,
        f'=XLOOKUP(A{index},'
        f'\'Region Mapping\'!$A$2:$A$6,'
        f'\'Region Mapping\'!$B$2:$B$6,"Unknown")'
    )

last_data_row = first_data_row + len(branches) - 1
total_row = last_data_row + 1

ws_branch.cell(total_row, 1, "GRAND TOTAL")

ws_branch.cell(
    total_row,
    2,
    f"=SUM(B{first_data_row}:B{last_data_row})"
)

ws_branch.cell(
    total_row,
    3,
    f"=SUM(C{first_data_row}:C{last_data_row})"
)

for cell in ws_branch[total_row]:
    cell.fill = total_fill
    cell.font = Font(bold=True)

for row in range(first_data_row, total_row + 1):
    ws_branch.cell(row, 2).number_format = '"KES" #,##0.00'

ws_branch.freeze_panes = "A4"
autofit_columns(ws_branch)


# --------------------------------------------------
# 8. Branch and channel revenue summary
# --------------------------------------------------

ws_channel["A1"] = "BRANCH REVENUE BY SALES CHANNEL"
ws_channel["A1"].font = title_font

channel_headers = [
    "Branch",
    *channels,
    "Total Revenue (KES)"
]

for col, header in enumerate(channel_headers, start=1):
    ws_channel.cell(row=3, column=col, value=header)

format_header(ws_channel, 3)

for row, branch in enumerate(
    branches,
    start=4
):
    ws_channel.cell(row, 1, branch)

    for col, channel in enumerate(
        channels,
        start=2
    ):
        channel_letter = get_column_letter(col)

        ws_channel.cell(
            row,
            col,
            f'=SUMIFS(\'Sales Data\'!$H:$H,'
            f'\'Sales Data\'!$C:$C,$A{row},'
            f'\'Sales Data\'!$F:$F,{channel_letter}$3)'
        )

    ws_channel.cell(
        row,
        5,
        f"=SUM(B{row}:D{row})"
    )

channel_total_row = 4 + len(branches)

ws_channel.cell(
    channel_total_row,
    1,
    "GRAND TOTAL"
)

for col in range(2, 6):
    letter = get_column_letter(col)

    ws_channel.cell(
        channel_total_row,
        col,
        f"=SUM({letter}4:{letter}{channel_total_row - 1})"
    )

for cell in ws_channel[channel_total_row]:
    cell.fill = total_fill
    cell.font = Font(bold=True)

for row in range(4, channel_total_row + 1):
    for col in range(2, 6):
        ws_channel.cell(
            row,
            col
        ).number_format = '"KES" #,##0.00'

ws_channel.freeze_panes = "B4"
autofit_columns(ws_channel)


# --------------------------------------------------
# 9. Workbook notes
# --------------------------------------------------

ws_channel["A12"] = "Workbook Note"
ws_channel["A12"].font = Font(bold=True)

ws_channel["A13"] = (
    "This worksheet is a formula-driven branch-by-channel "
    "summary. It is not a native Excel PivotTable."
)

ws_channel["A14"] = (
    "To create a native PivotTable, select the SalesData "
    "table in Excel and use Insert > PivotTable."
)

ws_channel.merge_cells("A13:E13")
ws_channel.merge_cells("A14:E14")

ws_channel["A13"].alignment = Alignment(wrap_text=True)
ws_channel["A14"].alignment = Alignment(wrap_text=True)

ws_channel.row_dimensions[13].height = 30
ws_channel.row_dimensions[14].height = 30


# --------------------------------------------------
# 10. Workbook calculation settings and save
# --------------------------------------------------

try:
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
except AttributeError:
    pass

wb.save(OUTPUT_FILE)

print("Excel workbook created successfully!")
print("Location:", OUTPUT_FILE)
print("Worksheets:")
print("-", ws_sales.title)
print("-", ws_mapping.title)
print("-", ws_branch.title)
print("-", ws_channel.title)
