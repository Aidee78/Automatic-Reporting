from copy import copy

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.utils.cell import coordinate_from_string
from openpyxl.worksheet.table import Table

from ..models.production_data import ProductionData


class ProductionReportUpdater:
    
    def __init__(self, worksheet: Worksheet) -> None:
        self._worksheet = worksheet


    def insert_new_record(self, record: ProductionData) -> None:

        last_col = self._worksheet.max_column

        # first we get the table
        table = self.__get_table()

        # next we expand the table
        row_to_write_in = self.__expand_table(table, last_col)

        # now write in the new record
        self.__write_record(row_to_write_in, record)
        

    def __get_table(self) -> Table:

        # return the first and only table in the worksheet. Done this way in case the code needs modification in future to accommodate other ways to get the table

        # worksheet.tables in openpyxl is a dictionary like object

        return next(iter(self._worksheet.tables.values()))

    def __expand_table(self, table: Table, last_col: int) -> int:

        """
        Expand the Excel table by one row and copy the
        previous row's values, formulas, and styles into
        the newly created row.
        """
        start_cell, end_cell = table.ref.split(":") # get the table's range directly

        last_column_letter, last_row_num = coordinate_from_string(end_cell) # eg: returns A, 17; if the end cell is A17


        table.ref = f"{start_cell}:{last_column_letter}{last_row_num + 1}" # modifies the table in place


        # Now copy the previous row's formulas and styles before replacing the input cells
        for col in range(1, last_col + 1):

            source_cell = self._worksheet.cell(last_row_num, col)
            destination_cell = self._worksheet.cell(last_row_num + 1, col)

            destination_cell.value = source_cell.value

            destination_cell._style = copy(source_cell._style)

        return last_row_num + 1


    def __write_record(self, new_row: int, record: ProductionData) -> None:
        self._worksheet[f"A{new_row}"] = record.date
        self._worksheet[f"B{new_row}"] = record.line
        self._worksheet[f"D{new_row}"] = record.production_yield
        self._worksheet[f"F{new_row}"] = record.start_prep
        self._worksheet[f"G{new_row}"] = record.stop_clean
        self._worksheet[f"I{new_row}"] = record.power_outage
        self._worksheet[f"N{new_row}"] = record.remarks

        

    def __write_value(self):
        pass
        # for future improvement in code design
        



# Use case
"""
wb_manager = 
updater = ProductionReportUpdater(workSheet1)
updater.insert_new_record(ProductionData(1,2,3,4,5,6,7))
"""