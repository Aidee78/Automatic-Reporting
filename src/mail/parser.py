import datetime
import warnings

from bs4 import SoupStrainer,BeautifulSoup, Tag
import re
from word2number import w2n

from ..mail import parser_constants
from ..models import production_data

from ..logging.logger import get_logger

logger = get_logger(__name__)

def normalize_report_table(table) -> list[list]:
    logger.info("Normalizing the table")
    rows = []

    # Keep track of values carried down by rowspan
    rowspan_memory = {}

    # Keep track of the last non-empty value in each column
    previous_values = {}

    # Number of columns (from header)
    header = table.find("tr")
    column_count = len(header.find_all(["td", "th"]))

    for tr in table.find_all("tr"):

        html_cells = tr.find_all(["td", "th"], recursive=False)

        row = []
        html_index = 0

        for col in range(column_count):

            # ----------------------------
            # Is this column occupied by a rowspan?
            # ----------------------------

            if col in rowspan_memory:

                text, remaining = rowspan_memory[col]

                row.append(text)
                previous_values[col] = text

                remaining -= 1

                if remaining == 0:
                    del rowspan_memory[col]
                else:
                    rowspan_memory[col] = (text, remaining)

                continue

            # ----------------------------
            # Read next HTML cell
            # ----------------------------

            if html_index >= len(html_cells):

                text = ""

            else:

                cell = html_cells[html_index]
                html_index += 1

                text = " ".join(cell.stripped_strings)

                rowspan = int(cell.get("rowspan", 1))

                if rowspan > 1:
                    rowspan_memory[col] = (text, rowspan - 1)

            # ----------------------------
            # Business rule:
            # Empty Stage or Item means continue previous value
            # ----------------------------

            if text == "" and col in (0, 1):
                text = previous_values.get(col, "")

            # Remember last non-empty value
            if text != "":
                previous_values[col] = text

            row.append(text)

        rows.append(row)

    logger.info(f"\n{rows}\n")
    return rows



def maintenance_report_parser(maintenance_mail) -> production_data.MaintenanceReportData:
    logger.info("Parsing the maintenance report")
    # the output model of the parser with values initial set to None
    report_data =  production_data.MaintenanceReportData()

    if not maintenance_mail:
        return report_data
    # for now I will use the red colored line to identify the statement that refers to the number of switch overs
    the_red_colored_line = SoupStrainer(color = "rgb(255, 0, 0)")
    the_red_colored_line = SoupStrainer(style=re.compile(r"color:\s*rgb\(255,\s*0,\s*0\)"))

    soup = BeautifulSoup(maintenance_mail, "lxml", parse_only=the_red_colored_line)
    text_about_switch_over = soup.get_text()

    # to get the actual number of switch over, I will assume that the number will be at the very end 
    # so I will strip the full stop from the end and use the last word
    # this will not be very robust but will demonstrate proof of concept

    stripped_sentence = text_about_switch_over.strip(".")
    last_word = stripped_sentence.split()[-1]


    number_of_switchover = w2n.word_to_num(str(last_word)) # it returns an int
    power_outage: datetime.timedelta = parser_constants.SWITCH_OVER_RATE * number_of_switchover


    # if everything goes well, it will return the values other that None
    if power_outage:
        report_data.power_outage = power_outage

    else:
        warnings.warn(f"No data was obtained from maintenance mail. Do well to check.", RuntimeWarning)

    return report_data


def ipqc_daily_report_parser(mail) -> production_data.IPQCReportData:
    logger.info("Parsing the IPQC Daily Report")

    report_data = production_data.IPQCReportData() 

    only_tables = SoupStrainer("table")
    tables_soup = BeautifulSoup(mail, "lxml", parse_only=only_tables)
    tables = tables_soup.find_all("table")


    for i, table in enumerate(tables, start=1):
        matrix = normalize_report_table(table)
     
        # the assumption is that table 1 is always for DRY SYRUP LINE
        if i == 1:
            start_prep = None # to ensure we don't get an unbound name
            stop_clean = None

            for row in matrix:
                if row[0].strip().lower().startswith("filling"):
                    # get the first filling operation start prep and stop clean
                    # we are assuming the earliest start time will appear first in the table
                    if start_prep is None:
                        start_prep = get_start_prep(str_to_time(row[4]))
    
                    # and the last stop time will appear last in the table
                    stop_clean = get_stop_clean(str_to_time(row[5])) or stop_clean
                    

            report_data.dry_syrup_line_start_prep = start_prep
            report_data.dry_syrup_line_stop_clean = stop_clean
            report_data.dry_syrup_line_remarks = "Not yet implemented"



        # the assumption is that table 2 is always for CAPSULE LINE
        if i == 2:
            filling1_yield = 0
            # to ensure the name is always bound
            filling1_start_prep = None
            filling1_stop_clean = None

            filling2_yield = 0
            # to ensure the name is always bound
            filling2_start_prep = None
            filling2_stop_clean = None

            for row in matrix:
                # if we are in the row(s) concerned with filling machine 1
                if row[0].strip().lower().startswith("filling 1"):
                    if filling1_start_prep is None:
                        filling1_start_prep = get_start_prep(str_to_time(row[4]))


                    # what if the last stop clean has a value but this one is invalid, use the last one
                    filling1_stop_clean =  get_stop_clean(str_to_time(row[5])) or filling1_stop_clean

                    if filling1_stop_clean is None:
                        # then no need to continue the next steps
                        continue

                    nos_capsule = row[3]
                    match = re.search(
                        r'\b\d[\d,]*(?=\s*capsules?\b)',
                        nos_capsule,
                        re.IGNORECASE
                    )

                    if match:
                        capsules = int(match.group().replace(",", ""))
                        filling1_yield += capsules


                # if we are in the row concerned with filling machine 2
                if row[0].strip().lower().startswith("filling 2"):
                
                    if filling2_start_prep is None:
                        filling2_start_prep = get_start_prep(str_to_time(row[4]))


                    # what if the last stop clean has a value but this one is invalid, use the last one
                    filling2_stop_clean =  get_stop_clean(str_to_time(row[5])) or filling2_stop_clean
                    
                    if filling2_stop_clean is None:
                        # then no need to continue the next steps
                        continue
                    
                    nos_capsule = row[3]

                    match = re.search(
                        r'\b\d[\d,]*(?=\s*capsules?\b)',
                        nos_capsule,
                        re.IGNORECASE
                    )

                    if match:
                        capsules = int(match.group().replace(",", ""))
                        filling2_yield += capsules



            report_data.capsule_line1_yield = filling1_yield
            report_data.capsule_line1_start_prep =  filling1_start_prep
            report_data.capsule_line1_stop_clean =  filling1_stop_clean
            report_data.capsule_line1_remarks = "Not yet implemented"

            report_data.capsule_line2_yield = filling2_yield
            report_data.capsule_line2_start_prep = filling2_start_prep
            report_data.capsule_line2_stop_clean = filling2_stop_clean
            report_data.capsule_line2_remarks = "Not yet implemented"


        # the assumption is that table 3 is for TABLET LINE
        if i == 3:
            compression_yield = 0
            sifting_start_prep = None
            compression_stop_clean = None

            for row in matrix:
                if row[0].strip().lower().startswith("sifting"):
                        sifting_start_prep = get_start_prep(str_to_time(row[4]))

                if row[0].strip().lower().startswith("compression"):
                    compression_stop_clean = get_stop_clean(str_to_time(row[5]))

                    if compression_stop_clean is None:
                        continue

                    nos_tablet = row[3]

                    match = re.search(
                    r'\b\d[\d,]*(?=\s*tablets?\b)',
                    nos_tablet,
                    re.IGNORECASE
                    )

                    if match:
                        tablets = int(match.group().replace(",", ""))
                        compression_yield += tablets



            report_data.tablet_line_yield = compression_yield
            report_data.tablet_line_start_prep = sifting_start_prep
            report_data.tablet_line_stop_clean = compression_stop_clean
            report_data.tablet_line_remarks = "Not yet implemented"


    return report_data


def daily_packaging_report_parser(mail):
    logger.info("Parsing the Daily Packaging Report")
    report_data = production_data.DailyPackagingReportData()

    soup = BeautifulSoup(mail, "lxml")
    dry_syrup = "DRY SYRUP"
    word_element = soup.find(string=re.compile(dry_syrup, re.IGNORECASE))

    if word_element:
        dry_syrup_table = word_element.find_next("table")
        if not dry_syrup_table:
            return report_data
        
        dry_syrup_matrix = normalize_report_table(dry_syrup_table)

        cartons_packed = 0

        for row in dry_syrup_matrix:
            if row[0].strip().lower().startswith("packaging"):
                if not row[3]:
                    # move to the next row if there are no values nos for this row
                    continue

                nos = row[3]

                match = re.search(
                r'\b\d+/\d+(?=\s*cartons?\b)',
                nos,
                re.IGNORECASE
                )

                if match:
                    bottles = float(match.group().replace("/", "."))
                    cartons_packed += bottles
                else:
                    warnings.warn("Check you nos in Daily Packaging report", RuntimeWarning)

        report_data.dry_syrup_yield = round(cartons_packed * 100)


    return report_data


def ors_production_shift_report_parser(mail) -> production_data.ORSProducionShiftReportData:
    logger.info("Parsing the ORS Production Shift Report")

    report_data = production_data.ORSProducionShiftReportData()

    soup = BeautifulSoup(mail, "lxml")
    process = "Processing Activities"
    word_element = soup.find(string=re.compile(process, re.IGNORECASE))

    if word_element:
        process_activities_table = word_element.find_next("table")
        process_activities_matrix = normalize_report_table(process_activities_table)

        
        start_times = []
        stop_times = []
        yield_kg = 0

        for row in process_activities_matrix:
            if row[0].strip().lower().startswith("filling"):
                start_time = str_to_time(row[3])
                stop_time = str_to_time(row[4])

                if stop_time is None or start_time is None:
                    continue
    
                start_times.append(start_time)
                stop_times.append(stop_time)
            

                nos = row[2]
                # what happens if the personnel mispells KG or the format in which he sent the result is wrong?
                # mail this
                match = re.search(
                    r'\(?\s*(\d+(?:\.\d+)?)\s*kg\s*\)?',
                    nos,
                    re.IGNORECASE
                )

                if match:
                    weight = float(match.group(1))
                    yield_kg += weight

                

        if start_times:
            start_prep = get_start_prep(min(start_times, key= lambda x: x.time()))
        else:
            start_prep = None

        if stop_times:
            print([str(x) for x in stop_times])
            stop_clean = get_stop_clean(max(stop_times, key= lambda x: x.time()))
            print(stop_clean)
        else:
            stop_clean = None


        yield_sachets = round(yield_kg * parser_constants.BATCH_SIZE_ORS_BOTTLES / parser_constants.BATCH_SIZE_ORS_KG)

        report_data.start_prep = start_prep
        report_data.stop_clean = stop_clean
        report_data.production_yield = yield_sachets
        report_data.remarks = "Not yet implemented"

        
    return report_data


def str_to_time(value: str) -> datetime.datetime | None:
    if value is None:
        return None

    value = value.strip()

    if not value:
        return None

    try:
        return datetime.datetime.strptime(value, "%H:%M")
    except ValueError:
        return None

def get_start_prep(start_time_obj: datetime.datetime | None):

    if start_time_obj is None:
        warnings.warn(f"Could not get the start_prep interval", RuntimeWarning)
        return None


    if start_time_obj.time() > parser_constants.SHIFT_START.time():
        start_prep = start_time_obj - parser_constants.SHIFT_START

        if start_time_obj.time() > parser_constants.BREAK_TIME.time():
            start_prep = start_prep - datetime.timedelta(hours=1)

        return start_prep

    return None

def get_stop_clean(stop_time_obj: datetime.datetime | None):
    print(str(stop_time_obj))
    if stop_time_obj is None:
        warnings.warn(f"Could not get the stop clean interval", RuntimeWarning)
        return None

    if stop_time_obj.time() > parser_constants.SHIFT_START.time():
        stop_clean = parser_constants.SHIFT_END - stop_time_obj

        if stop_time_obj.time() < parser_constants.BREAK_TIME.time():
            stop_clean = stop_clean - datetime.timedelta(hours=1)

        return stop_clean

    return None
