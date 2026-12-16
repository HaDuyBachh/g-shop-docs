"""Builds the test case workbook from tc-out/results.json and the screenshots."""
import importlib.util
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image as PilImage

USAGE = 'python3 core/build_sheet.py <suite folder> <out folder> <target.xlsx> <ngày chạy>'
if len(sys.argv) < 4:
    sys.exit(USAGE)
SUITE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
TARGET = Path(sys.argv[3])
RUN_DATE = sys.argv[4] if len(sys.argv) > 4 else ''

# sheet.json of the suite: title, group order (ID prefixes) and the notes shown on the summary sheet
SETTINGS = json.loads((SUITE / 'sheet.json').read_text())
results = json.loads((OUT / 'results.json').read_text())

# post_checks.py of the suite (optional): apply(record) adds checks the browser cannot do, e.g. read a
# downloaded Excel file
post_checks_file = SUITE / 'post_checks.py'
if post_checks_file.exists():
    spec = importlib.util.spec_from_file_location('post_checks', post_checks_file)
    post_checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(post_checks)
    for record in results.values():
        post_checks.apply(record)

# ------------------------------------------------------------------ styles

FONT = 'Arial'
HEADER_FILL = PatternFill('solid', fgColor='1F3864')
HEADER_FONT = Font(name=FONT, bold=True, color='FFFFFF', size=10)
BODY_FONT = Font(name=FONT, size=10)
BOLD = Font(name=FONT, size=10, bold=True)
TITLE_FONT = Font(name=FONT, size=14, bold=True)
PASS_FILL = PatternFill('solid', fgColor='E2EFDA')
FAIL_FILL = PatternFill('solid', fgColor='FCE4D6')
GROUP_FILL = PatternFill('solid', fgColor='D9E1F2')
THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical='top')

GROUPS = SETTINGS.get('groups', [])  # ID prefixes in the order they are listed, e.g. ["MK", "GH"]


def case_order(record):
    prefix = record['id'].rstrip('0123456789')
    return (GROUPS.index(prefix) if prefix in GROUPS else len(GROUPS), record['id'])


ORDER = sorted(results.values(), key=case_order)

workbook = Workbook()

# ------------------------------------------------------------------ Tổng hợp

summary = workbook.active
summary.title = 'Tổng hợp'

# ------------------------------------------------------------------ Testcase

cases = workbook.create_sheet('Testcase')
headers = ['ID', 'Luồng', 'Màn hình', 'Case', 'Thao tác', 'Dữ liệu', 'Kết quả mong đợi',
           'Kết quả thực tế', 'Trạng thái', 'Ảnh']
widths = [8, 14, 18, 34, 44, 34, 48, 60, 11, 12]
for column, (title, width) in enumerate(zip(headers, widths), start=1):
    cell = cases.cell(row=1, column=column, value=title)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    cell.border = BORDER
    cases.column_dimensions[get_column_letter(column)].width = width
cases.freeze_panes = 'B2'

IMAGE_WIDTH = 1100
ROW_PIXELS = 20  # default row height (15 pt)
case_row = 2


def case_sheet(record, actual):
    """One tab per test case: the case details on top, then each screenshot under its caption."""
    sheet = workbook.create_sheet(record['id'])
    sheet.sheet_view.showGridLines = False
    # Column A is an empty margin: everything, the screenshots included, starts one column in
    sheet.column_dimensions['A'].width = 3
    sheet.column_dimensions['B'].width = 20
    for column in range(3, 17):
        sheet.column_dimensions[get_column_letter(column)].width = 11

    title = sheet.cell(row=1, column=2, value=f"{record['id']} · {record['title']}")
    title.font = TITLE_FONT
    back = sheet.cell(row=2, column=2, value='← Về sheet Testcase')
    back.hyperlink = Hyperlink(ref=back.coordinate, location=f"'Testcase'!A{case_row}")
    back.font = Font(name=FONT, size=10, color='0563C1', underline='single')

    details = [('Luồng', record['flow']), ('Màn hình', record['screen']), ('Thao tác', record['steps']),
               ('Dữ liệu', record['data']), ('Kết quả mong đợi', record['expected']),
               ('Kết quả thực tế', actual), ('Trạng thái', record['status'])]
    row = 4
    for label, value in details:
        label_cell = sheet.cell(row=row, column=2, value=label)
        label_cell.font = BOLD
        label_cell.fill = GROUP_FILL
        label_cell.alignment = WRAP
        label_cell.border = BORDER
        value_cell = sheet.cell(row=row, column=3, value=value)
        value_cell.font = BOLD if label == 'Trạng thái' else BODY_FONT
        value_cell.alignment = WRAP
        sheet.merge_cells(start_row=row, start_column=3, end_row=row, end_column=14)
        for column in range(3, 15):
            sheet.cell(row=row, column=column).border = BORDER
        if label == 'Trạng thái':
            value_cell.fill = PASS_FILL if value == 'Đạt' else FAIL_FILL
        # About 140 characters fit on one line of the merged value cell
        lines = sum(max(1, -(-len(part) // 140)) for part in str(value).split('\n'))
        sheet.row_dimensions[row].height = max(18, 14 * lines + 4)
        row += 1

    row += 1
    shots = record['shots']
    for index, shot in enumerate(shots, start=1):
        caption = sheet.cell(row=row, column=2, value=f"Ảnh {index}/{len(shots)}: {shot['caption']}")
        caption.font = Font(name=FONT, size=11, bold=True, color='1F3864')
        row += 1
        # The steps done before this screenshot; the numbers match the light red boxes on it
        steps = shot.get('steps') or []
        if steps:
            steps_cell = sheet.cell(row=row, column=2, value='Các bước (số trong khung đỏ): ' + '   '.join(steps))
            steps_cell.font = Font(name=FONT, size=10, color='C0392B')
            row += 1
        path = OUT / 'shots' / shot['file']
        with PilImage.open(path) as source:
            width, height = source.size
        image = Image(str(path))
        image.width = IMAGE_WIDTH
        image.height = int(height * IMAGE_WIDTH / width)
        sheet.add_image(image, f'B{row}')
        row += -(-image.height // ROW_PIXELS) + 2
    return sheet


for record in ORDER:
    shots = record['shots']
    failed = [check['text'] for check in record['checks'] if not check['ok']]
    actual = record['actual'] or ''
    if failed:
        actual = f"{actual}\nKiểm tra không đạt: {'; '.join(failed)}"
    if record.get('error'):
        actual = f"{actual}\nLỗi khi chạy test: {record['error'].splitlines()[0]}"
    values = [record['id'], record['flow'], record['screen'], record['title'], record['steps'], record['data'],
              record['expected'], actual.strip(), record['status'], f'Xem {len(shots)} ảnh']
    case_sheet(record, actual.strip())
    for column, value in enumerate(values, start=1):
        cell = cases.cell(row=case_row, column=column, value=value)
        cell.font = BODY_FONT
        cell.alignment = WRAP
        cell.border = BORDER
    status = cases.cell(row=case_row, column=9)
    status.fill = PASS_FILL if record['status'] == 'Đạt' else FAIL_FILL
    status.font = BOLD
    link = cases.cell(row=case_row, column=10)
    link.hyperlink = Hyperlink(ref=link.coordinate, location=f"'{record['id']}'!A1")
    link.font = Font(name=FONT, size=10, color='0563C1', underline='single')
    case_row += 1

last_case_row = case_row - 1
cases.auto_filter.ref = f'A1:J{last_case_row}'

# ------------------------------------------------------------------ Tổng hợp content

summary.column_dimensions['A'].width = 28
summary.column_dimensions['B'].width = 12
summary.column_dimensions['C'].width = 12
summary.column_dimensions['D'].width = 12
summary.cell(row=1, column=1, value=SETTINGS['title']).font = TITLE_FONT
summary.cell(row=2, column=1, value=f'Chạy tự động bằng Playwright trên môi trường dev ngày {RUN_DATE}').font = BODY_FONT

table_row = 4
for column, title in enumerate(['Luồng', 'Số case', 'Đạt', 'Không đạt'], start=1):
    cell = summary.cell(row=table_row, column=column, value=title)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.border = BORDER
flows = []
for record in ORDER:
    if record['flow'] not in flows:
        flows.append(record['flow'])
case_range = f'Testcase!$B$2:$B${last_case_row}'
status_range = f'Testcase!$I$2:$I${last_case_row}'
for offset, flow in enumerate(flows, start=1):
    row = table_row + offset
    summary.cell(row=row, column=1, value=flow)
    summary.cell(row=row, column=2, value=f'=COUNTIF({case_range},A{row})')
    summary.cell(row=row, column=3, value=f'=COUNTIFS({case_range},A{row},{status_range},"Đạt")')
    summary.cell(row=row, column=4, value=f'=COUNTIFS({case_range},A{row},{status_range},"Không đạt")')
total_row = table_row + len(flows) + 1
summary.cell(row=total_row, column=1, value='Tổng')
for column in range(2, 5):
    letter = get_column_letter(column)
    summary.cell(row=total_row, column=column, value=f'=SUM({letter}{table_row + 1}:{letter}{total_row - 1})')
for row in range(table_row + 1, total_row + 1):
    for column in range(1, 5):
        cell = summary.cell(row=row, column=column)
        cell.font = BOLD if row == total_row else BODY_FONT
        cell.border = BORDER

notes = SETTINGS['notes']
note_row = total_row + 2
for text in notes:
    cell = summary.cell(row=note_row, column=1, value=text)
    is_heading = not text.startswith('•') and not text.startswith('Cột')
    cell.font = BOLD if is_heading else BODY_FONT
    cell.alignment = Alignment(wrap_text=True, vertical='top')
    summary.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=8)
    summary.row_dimensions[note_row].height = 15 if is_heading else 30
    note_row += 1
for column in 'EFGH':
    summary.column_dimensions[column].width = 18

TARGET.parent.mkdir(parents=True, exist_ok=True)
# No LibreOffice here to cache formula values: Excel computes them when the file opens
from openpyxl.workbook.properties import CalcProperties
workbook.calculation = CalcProperties(fullCalcOnLoad=True)
workbook.save(TARGET)
(OUT / 'results-final.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))
passed = sum(record['status'] == 'Đạt' for record in results.values())
print(f'{TARGET}: {len(results)} cases, {passed} đạt, {sum(len(r["shots"]) for r in results.values())} ảnh')
