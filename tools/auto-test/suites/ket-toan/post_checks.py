"""Checks run when the sheet is built: the period Excel file downloaded in KT05."""
from openpyxl import load_workbook


def apply(record):
    if record.get('excel'):
        check_period_excel(record)


def check_period_excel(record):
    excel = record.get('excel')
    if not excel:
        return
    workbook = load_workbook(excel['file'], data_only=True)
    sheet = workbook.active
    rows = [[cell for cell in row] for row in sheet.iter_rows(values_only=True)]
    header_index = next(i for i, row in enumerate(rows) if row and row[0] == 'Mã lượt')
    header = rows[header_index]
    sale_rows = []
    for row in rows[header_index + 1:]:
        if not row or row[0] in (None, ''):
            break
        sale_rows.append(row)
    days_column = header.index('Số ngày')
    totals = {row[0]: row[1] for row in rows if row and isinstance(row[0], str) and row[0].startswith('Tổng')}
    sale_days = sum(int(row[days_column]) for row in sale_rows)
    current_header = 'Email hiện tại (đổi từ email lúc ADD, cùng lượt)'
    has_header = current_header in header
    current_column = header.index(current_header) if has_header else None
    changed = [row for row in sale_rows if current_column is not None and row[current_column]]

    checks = record['checks']
    checks.append({'ok': len(sale_rows) == int(totals.get('Tổng số lượt', -1)),
                   'text': 'Số dòng lượt = Tổng số lượt'})
    checks.append({'ok': sale_days == int(totals.get('Tổng số ngày bán', -1)),
                   'text': 'Cộng cột Số ngày = Tổng số ngày bán'})
    checks.append({'ok': has_header and len(changed) >= 1,
                   'text': 'Có cột email hiện tại và ghi email mới'})
    if not all(check['ok'] for check in checks):
        record['status'] = 'Không đạt'
    record['actual'] += (f'; file có {len(sale_rows)} dòng lượt, cộng {sale_days} ngày; tổng ghi trong file: '
                         f'{totals.get("Tổng số lượt")} lượt, {totals.get("Tổng số ngày bán")} ngày; '
                         f'{len(changed)} dòng có email hiện tại khác email lúc ADD')

