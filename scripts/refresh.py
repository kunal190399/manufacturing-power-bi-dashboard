"""Build a disposable SQLite reporting database from the eight CSV extracts."""
import argparse
import csv
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = {
    'DimDate': ('DateKey INTEGER, Date TEXT', 'DateKey'),
    'DimCustomer': ('CustomerKey TEXT, Customer TEXT', 'CustomerKey'),
    'DimLine': ('LineKey TEXT, Line TEXT', 'LineKey'),
    'DimProduct': ('ProductKey TEXT, Product TEXT', 'ProductKey'),
    'FactInvoice': ('DocumentLine TEXT, DateKey INTEGER, CustomerKey TEXT, ProductKey TEXT, SalesGBP REAL, CostGBP REAL', 'DocumentLine'),
    'FactStock': ('DateKey INTEGER, ProductKey TEXT, ClosingCostGBP REAL', 'DateKey,ProductKey'),
    'FactShift': ('Shift TEXT, DateKey INTEGER, ProductKey TEXT, LineKey TEXT, PlannedMin REAL, RunMin REAL, IdealMetresPerMin REAL, InputM REAL, OutputM REAL, FirstPassM REAL, RecoveredM REAL', 'Shift'),
    'FactOpportunity': ('Deal TEXT, DateKey INTEGER, CustomerKey TEXT, ProductKey TEXT, Status TEXT, ValueGBP REAL, Probability REAL', 'Deal,DateKey'),
}

def refresh(target):
    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
        temp = Path(staging) / 'build.db'
        db = sqlite3.connect(temp)
        try:
            db.execute('PRAGMA foreign_keys=ON')
            for table, (columns, grain) in SCHEMA.items():
                specs = columns.split(', ')
                names = [s.split()[0] for s in specs]
                definitions = [s + ' NOT NULL' for s in specs]
                definitions.append(f'PRIMARY KEY ({grain})')
                if table.startswith('Fact'):
                    for col in names:
                        if col.endswith('Key'):
                            dim = 'Dim' + col[:-3]
                            definitions.append(f'FOREIGN KEY ({col}) REFERENCES {dim} ({col})')
                db.execute(f'CREATE TABLE {table} ({", ".join(definitions)}) STRICT')
                with (ROOT / 'data' / (table + '.csv')).open(newline='') as source:
                    rows = csv.DictReader(source)
                    if rows.fieldnames != names:
                        raise ValueError(f'{table}: expected {names}, received {rows.fieldnames}')
                    for row in rows:
                        try:
                            db.execute(f'INSERT INTO {table} VALUES ({",".join("?" for _ in names)})', [row[k] for k in names])
                        except sqlite3.Error as err:
                            raise ValueError(f'{table}.csv row {rows.line_num}: {err}') from err
            db.commit()
        finally:
            db.close()
        temp.replace(target)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    args = parser.parse_args()
    refresh(args.database)
    query = (ROOT / 'sql/period_metrics.sql').read_text()
    with sqlite3.connect(args.database) as db:
        for end in (20260402, 20260403):
            result = db.execute(query, {'start': 20260401, 'end': end})
            print(end, dict(zip([c[0] for c in result.description], result.fetchone())))
