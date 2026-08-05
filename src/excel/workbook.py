from pathlib import Path

import openpyxl

from ..exceptions.workbook import WorkbookNotOpenError, WorksheetNotFoundError, WorkbookNotFoundError


class WorkbookManager:
    def __init__(self, wb_path: Path) -> None:
        self.wb_path = wb_path
        self.workbook = None

    def open(self):
        # loads the workbook object into memory
        try: 
            self.workbook =  openpyxl.load_workbook(self.wb_path)
            return self.workbook
        except FileNotFoundError as exc:
            raise WorkbookNotFoundError(
                    f"Your workbook '{self.wb_path.name}' was not found."
                ) from exc

    def get_sheet(self, ws_name: str):
        # returns the worksheet to the caller
        # recall multiple worksheets can be available for opening in the workbook

        if self.workbook is None:
            raise WorkbookNotOpenError("There is no open workbook")
        else:
            try:
                return self.workbook[ws_name]
            except KeyError as exc: # openpyxl raises a KeyError if worksheet was not found
                raise WorksheetNotFoundError(
                    f"Worksheet '{ws_name}' was not found."
                ) from exc
        
    def save(self):
        if self.workbook is None:
            raise WorkbookNotOpenError("There is no open workbook")
        else:
            self.workbook.save(self.wb_path)

    def close(self):
        # sets the workbook to none
        self.workbook = None

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


if __name__ == "__main__":
    # how it can be used
    manager = WorkbookManager(Path())

    workbook = manager.open()

    worksheet = manager.get_sheet("DATA")

    manager.save()

    # better use case
    with WorkbookManager(Path()) as manager:
        sheet = manager.get_sheet("DATA")
        ...
        