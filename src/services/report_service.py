from datetime import datetime, time, timedelta
from pathlib import Path


from ..excel.workbook import WorkbookManager
from ..excel.updater import ProductionReportUpdater
from ..models.production_data import ProductionData
from ..mail.authentication import ZohoAuthenticator
from ..mail.client import ZohoMailClient
from ..mail.fetcher import ZohoMailFetcher
from ..mail import parser


from ..config import settings
from ..models import production_data

from ..exceptions.mailing_errors import MailNotFoundError

from ..logging import configure_logging, get_logger


configure_logging()

logger = get_logger(__name__)
logger.info("works?")



def main() -> None:
    report_date = datetime(2026, 7, 21)
    mail_target_date = report_date.date()
    
    logger.info(f"\n\nAutomation for the date {str(mail_target_date)} \n\n")    
    
    zoho_authenticator = ZohoAuthenticator(settings.load_project_settings())


    # get new access and refresh tokens if unavailable. for initial run
    if not settings.load_project_settings().refresh_token:

        access_token, refresh_token = zoho_authenticator.exchange_auth_code_for_tokens()
        settings.set_refresh_token(refresh_token)
        settings.set_access_token(access_token)

    # refresh the 1-hour access token
    else:

        access_token = zoho_authenticator.refresh_access_token()
        settings.set_access_token(access_token)


    zoho_mail_client = ZohoMailClient(access_token)
    zoho_mail_fetcher = ZohoMailFetcher(zoho_mail_client)


    
    try:
        maintenance_report_mail_ids = zoho_mail_fetcher.get_mail_ids_by_subject("MAINTENANCE REPORT", target_start_date=mail_target_date)
        maintenance_report_mail = zoho_mail_fetcher.get_mail_content(*maintenance_report_mail_ids)
        maintenance_report_data = parser.ors_production_shift_report_parser(maintenance_report_mail)
    except MailNotFoundError:
        logger.critical(f"Maintenance Report mail for {str(report_date)} not found")
        maintenance_report_data = production_data.MaintenanceReportData()
    
    try:
        ors_production_shift_report_mail_ids = zoho_mail_fetcher.get_mail_ids_by_subject("ORS PRODUCTION SHIFT REPORT", target_start_date=    mail_target_date)
        ors_production_shift_report_mail = zoho_mail_fetcher.get_mail_content(*ors_production_shift_report_mail_ids)
        ors_production_shift_data = parser.ors_production_shift_report_parser(ors_production_shift_report_mail)
    except MailNotFoundError:
        logger.critical(f"Ors mail for {str(report_date)}not found")
        ors_production_shift_data = production_data.ORSProducionShiftReportData()

    try:
        ipqc_daily_report_mail_ids = zoho_mail_fetcher.get_mail_ids_by_subject("IPQC DAILY REPORT (Processing Units)", target_start_date=    mail_target_date)
        ipqc_daily_report_mail = zoho_mail_fetcher.get_mail_content(*ipqc_daily_report_mail_ids)
        ipqc_daily_report_data = parser.ipqc_daily_report_parser(ipqc_daily_report_mail)
    except MailNotFoundError:
        logger.critical(f"IPQC daily report for {str(report_date)} not found")
        ipqc_daily_report_data = production_data.IPQCReportData()
    
    try:
        daily_packaging_report_mail_ids = zoho_mail_fetcher.get_mail_ids_by_subject("DAILY PACKAGING REPORT", target_start_date=    mail_target_date)
        daily_packaging_report_mail = zoho_mail_fetcher.get_mail_content(*daily_packaging_report_mail_ids)
        daily_packaging_report_data = parser.daily_packaging_report_parser(daily_packaging_report_mail)
    except MailNotFoundError:
        logger.critical(f"Daily Packaging Report for {str(report_date)} not found")
        daily_packaging_report_data = production_data.DailyPackagingReportData()
    


    power_outage = timedelta(minutes=5) * 0

    dry_syrup_record = ProductionData(
        date = report_date,
        line = "Dry Syrup",
        production_yield = daily_packaging_report_data.dry_syrup_yield or "",
        start_prep = ipqc_daily_report_data.dry_syrup_line_start_prep or "",
        stop_clean = ipqc_daily_report_data.dry_syrup_line_stop_clean or "",
        power_outage = power_outage,
        remarks = ipqc_daily_report_data.dry_syrup_line_remarks or ""
    )
    capsule_1_record = ProductionData(
        date = report_date,
        line = "Capsule 1",
        production_yield = ipqc_daily_report_data.capsule_line1_yield or "",
        start_prep = ipqc_daily_report_data.capsule_line1_start_prep or "",
        stop_clean = ipqc_daily_report_data.capsule_line1_stop_clean or "",
        power_outage = power_outage,
        remarks = ipqc_daily_report_data.capsule_line1_remarks or ""
    )
    capsule_2_record = ProductionData(
        date = report_date,
        line = "Capsule 2",
        production_yield = ipqc_daily_report_data.capsule_line2_yield or "",
        start_prep = ipqc_daily_report_data.capsule_line2_start_prep or "",
        stop_clean = ipqc_daily_report_data.capsule_line2_stop_clean or "",
        power_outage = power_outage,
        remarks = ipqc_daily_report_data.capsule_line2_remarks or ""
    )
    tablet_record = ProductionData(
        date = report_date,
        line = "Tablet",
        production_yield = ipqc_daily_report_data.tablet_line_yield or "",
        start_prep = ipqc_daily_report_data.tablet_line_start_prep or "",
        stop_clean = ipqc_daily_report_data.tablet_line_stop_clean or "",
        power_outage = power_outage,
        remarks = ipqc_daily_report_data.tablet_line_remarks or ""
    )
    ors_record = ProductionData(
        date = report_date,
        line = "ORS",
        production_yield = ors_production_shift_data.production_yield or "",
        start_prep = ors_production_shift_data.start_prep or "",
        stop_clean = ors_production_shift_data.stop_clean or "",
        power_outage = power_outage,
        remarks = ors_production_shift_data.remarks or ""
    )

    records = [
        dry_syrup_record,
        capsule_1_record,
        capsule_2_record,
        tablet_record,
        ors_record
    ]

    logger.info(f"\n {records}")

    workbook_path = Path(r"C:\Users\user\Documents\Internship\SAM-ACE\data extraction\Automated_POR\Phase 1\data\PR - Production Output Report.xlsx")

    with WorkbookManager(workbook_path) as manager:
        worksheet = manager.get_sheet("DATA")

        updater = ProductionReportUpdater(worksheet)

        for record in records:
            updater.insert_new_record(record)

        manager.save()


if __name__ == "__main__":
    main()