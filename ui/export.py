from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


def create_excel(results, run_id, calculated_at):
    columns = ["ranking", "kode_supplier", "nama_supplier", "nilai_si", "nilai_ki"]
    headings = ["Ranking", "Kode Supplier", "Nama Supplier", "Nilai Si", "Nilai Ki"]
    data = results[columns].copy()
    data.columns = headings
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title, ws.sheet_view.showGridLines = "Hasil Ranking", False
    ws.merge_cells("A1:E1")
    ws["A1"] = "HASIL PERANGKINGAN SUPPLIER AYAM"
    ws["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="142B50")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:E2")
    ws["A2"] = f"Supplier – Metode ARAS | Sesi #{run_id} | Waktu: {calculated_at}"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="64748B")
    ws["A2"].alignment = Alignment(horizontal="left")
    for col, heading in enumerate(headings, 1):
        cell = ws.cell(4, col, heading)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row_no, row in enumerate(data.itertuples(index=False, name=None), 5):
        for col, value in enumerate(row, 1):
            cell = ws.cell(row_no, col, value)
            cell.alignment = Alignment(vertical="center", horizontal="left" if col in (2, 3) else "center")
            if col in (4, 5):
                cell.number_format = "0.000000"
            if row_no == 5:
                cell.fill, cell.font = PatternFill("solid", fgColor="E8F2FC"), Font(bold=True, color="142B50")
    last = 4 + len(data)
    table = Table(displayName="TabelRankingSupplier", ref=f"A4:E{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                          showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(table)
    ws.freeze_panes, ws.auto_filter.ref = "A5", f"A4:E{last}"
    ws.row_dimensions[4].height = 24
    for col, width in {1: 12, 2: 18, 3: 30, 4: 18, 5: 18}.items():
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.page_setup.orientation, ws.print_title_rows = "landscape", "1:4"
    ws.merge_cells(start_row=last + 2, start_column=1, end_row=last + 2, end_column=5)
    note = ws.cell(last + 2, 1, "Catatan: hasil merupakan rekomendasi berdasarkan dataset dan bobot yang dimasukkan.")
    note.font, note.alignment = Font(italic=True, size=9, color="64748B"), Alignment(wrap_text=True)
    wb.save(output)
    return output.getvalue()
