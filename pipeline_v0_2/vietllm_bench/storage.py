"""CSV and Google Sheets storage with compatible row-oriented operations."""

from __future__ import annotations

import csv
import json
import os
import tempfile
from pathlib import Path
from typing import Sequence


def _columns_and_rows(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        return [], []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], []
    header = rows[0]
    return header, [dict(zip(header, r + [""] * max(0, len(header) - len(r))))
                    for r in rows[1:] if any(c.strip() for c in r)]


CSV_ALIASES = {
    "PROMPT_BANK": "prompts",
    "MODEL_OUTPUTS": "model_outputs",
    "run1": "run1_human_annotations",
    "run2": "run2_claude_annotations",
    "held_out_blind": "held_out_blind",
}


class CsvStore:
    """Atomic CSV writes; reads support Excel-compatible UTF-8 BOM."""

    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def _file(self, name: str) -> Path:
        primary = self.directory / f"{name}.csv"
        alias = self.directory / f"{CSV_ALIASES.get(name, name)}.csv"
        return primary if primary.exists() or not alias.exists() else alias

    def read(self, name: str):
        return _columns_and_rows(self._file(name))

    def save(self, name: str, header: Sequence[str], rows: list[dict]):
        header = list(header)
        target = self._file(name)
        fd, tmp = tempfile.mkstemp(prefix=f".{name}.", dir=self.directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(rows)
            os.replace(tmp, target)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def update_row_fields(self, name: str, updates: list[tuple[int, dict]]):
        header, rows = self.read(name)
        if not header:
            raise ValueError(f"Missing CSV data: {name}.csv")
        for index, fields in updates:
            for key, value in fields.items():
                if key not in header:
                    raise KeyError(f"Missing column '{key}' in {name}")
                rows[index][key] = str(value)
        self.save(name, header, rows)

    def append(self, name: str, new_rows: list[dict], header: Sequence[str]):
        previous, rows = self.read(name)
        if previous and list(previous) != list(header):
            raise ValueError(f"Schema mismatch for {name}; refusing to overwrite")
        self.save(name, previous or header, rows + new_rows)


class SheetsStore:
    """Google Sheets adapter; requires explicit authenticated credentials."""

    def __init__(self, spreadsheet_id: str | None, spreadsheet_name: str):
        try:
            import gspread
        except ImportError as e:
            raise RuntimeError("Install gspread and google-auth for Google Sheets") from e
        self.gspread = gspread
        sa_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
        sa_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE")
        if sa_json:
            gc = gspread.service_account_from_dict(json.loads(sa_json))
        elif sa_file:
            gc = gspread.service_account(filename=sa_file)
        else:
            try:
                from google.colab import auth
                auth.authenticate_user()
            except ImportError:
                pass
            from google.auth import default
            credentials, _ = default(scopes=[
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive",
            ])
            gc = gspread.authorize(credentials)
        self.spreadsheet = gc.open_by_key(spreadsheet_id) if spreadsheet_id else gc.open(spreadsheet_name)

    def _worksheet(self, name, create=False, columns=25):
        try:
            return self.spreadsheet.worksheet(name)
        except self.gspread.WorksheetNotFound:
            if not create:
                raise
            return self.spreadsheet.add_worksheet(title=name, rows=400, cols=columns)

    def read(self, name):
        try:
            values = self._worksheet(name).get_all_values()
        except self.gspread.WorksheetNotFound:
            return [], []
        if not values:
            return [], []
        header = values[0]
        return header, [dict(zip(header, r + [""] * max(0, len(header) - len(r))))
                        for r in values[1:] if any(str(c).strip() for c in r)]

    def save(self, name, header, rows):
        # This operation rewrites the sheet. Only the generation step calls it.
        ws = self._worksheet(name, create=True, columns=max(25, len(header)))
        old, _ = self.read(name)
        if old and list(old) != list(header):
            raise ValueError(f"Schema mismatch for {name}; refusing to overwrite")
        values = [list(header)] + [[str(row.get(k, "")) for k in header] for row in rows]
        ws.clear()
        ws.update(values, "A1", value_input_option="RAW")

    def update_row_fields(self, name, updates):
        ws = self._worksheet(name)
        header, _ = self.read(name)
        cells = []
        for index, fields in updates:
            for key, value in fields.items():
                if key not in header:
                    raise KeyError(f"Missing column '{key}' in {name}")
                cells.append(self.gspread.Cell(index + 2, header.index(key) + 1, str(value)))
        if cells:
            ws.update_cells(cells, value_input_option="RAW")

    def append(self, name, new_rows, header):
        if not new_rows:
            return
        ws = self._worksheet(name, create=True, columns=max(25, len(header)))
        previous, _ = self.read(name)
        if previous and previous != list(header):
            raise ValueError(f"Schema mismatch for {name}; refusing to append")
        if not previous:
            ws.update([list(header)], "A1", value_input_option="RAW")
        ws.append_rows([[str(r.get(k, "")) for k in header] for r in new_rows],
                       value_input_option="RAW")


def make_store(args):
    if args.local_dir:
        return CsvStore(args.local_dir)
    return SheetsStore(os.getenv("SPREADSHEET_ID"), os.getenv("SPREADSHEET_NAME", "data"))
