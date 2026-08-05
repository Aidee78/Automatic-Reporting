from dataclasses import dataclass
import datetime


"""
This model defines the structure of the data to be passed around in the application to update the Production Output Report
"""

@dataclass
class ProductionData:
    date: datetime.datetime
    line: str
    # every other field asides the date and line field are needed as the suitable data type
    # others could be empty strings or the suitable type.
    production_yield: int | str = "" # this is the yield of the line for the day
    start_prep: datetime.timedelta | str = ""
    stop_clean: datetime.timedelta | str = ""
    power_outage: datetime.timedelta | str = ""
    remarks: str = ""


@dataclass
class MaintenanceReportData:
    power_outage: datetime.timedelta | None = None


@dataclass
class IPQCReportData:
    dry_syrup_line_start_prep: datetime.timedelta | None = None
    dry_syrup_line_stop_clean: datetime.timedelta | None = None
    dry_syrup_line_remarks: str | None = None

    capsule_line1_yield: int | None = None
    capsule_line1_start_prep: datetime.timedelta | None = None
    capsule_line1_stop_clean: datetime.timedelta | None = None
    capsule_line1_remarks: str | None = None

    capsule_line2_yield: int | None = None
    capsule_line2_start_prep: datetime.timedelta | None = None
    capsule_line2_stop_clean: datetime.timedelta | None = None
    capsule_line2_remarks: str | None = None

    capsule_line2_yield: int | None = None
    capsule_line2_start_prep: datetime.timedelta | None = None
    capsule_line2_stop_clean: datetime.timedelta | None = None
    capsule_line2_remarks: str | None = None

    tablet_line_yield: int | None = None
    tablet_line_start_prep: datetime.timedelta | None = None
    tablet_line_stop_clean: datetime.timedelta | None = None
    tablet_line_remarks: str | None = None



@dataclass
class ORSProducionShiftReportData:
    production_yield: int | None = None
    start_prep: datetime.timedelta | None = None
    stop_clean: datetime.timedelta | None = None
    remarks: str | None = None

@dataclass
class DailyPackagingReportData:
    dry_syrup_yield: int | None = None