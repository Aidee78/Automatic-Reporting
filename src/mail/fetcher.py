from datetime import date, datetime, timedelta, timezone

from .client import ZohoMailClient
from ..mail import mail_constants

from ..exceptions.mailing_errors import MailNotFoundError

from ..logging.logger import get_logger

logger = get_logger(__name__)

class ZohoMailFetcher:
    """
    Fetches emails from Zoho Mail.

    Responsible for retrieving email data only.
    Does not parse content or generate reports.
    """

    ACCOUNT_URL = mail_constants.ACCOUNT_URL

    def __init__(self, client: ZohoMailClient) -> None:

        self.client = client


    def get_mail_ids_by_subject(self, subject: str, target_start_date: date | None = None, target_end_date: date | None = None) -> tuple[str | None, str | None]:
        """
        Search emails by subject sent on the target_date.
        The code application is to be run in the morning so the mails it needs are yesterday's mail.
    
        Returns:
            The mail content
        """
    
        if target_start_date is None:
            todays_date = datetime.now(timezone.utc).date() # today's date, in case of forwarding
            yesterday_date = todays_date - timedelta(days=1) # yesterday's date when the mail was most likely received

            fromDate = yesterday_date.strftime("%d-%b-%Y")
            toDate = todays_date.strftime("%d-%b-%Y")

        elif target_start_date and target_end_date is not None:

            fromDate = target_start_date.strftime("%d-%b-%Y")
            toDate = target_end_date.strftime("%d-%b-%Y")

        else:
            # target_start_date and target_end_date is None:
            fromDate = target_start_date.strftime("%d-%b-%Y")
            toDate = target_start_date.strftime("%d-%b-%Y")


        # ------------------------------------------------------------------
        # Step 1: Search for matching emails
        #------------------------------------------------------------------

        messages_search_url = f"{self.ACCOUNT_URL}/{self.client.account_id}/messages/search"

        params = {
            "limit": mail_constants.MAIL_LIMIT,
            "includeto": "true",
            "searchKey": f'subject:"{subject}"::fromDate:{fromDate}::toDate:{toDate}'
            
        }
        
        payload = self.client.make_get_request(messages_search_url, params=params)


        if "data" not in payload or not payload["data"]:
            # if data is not in payload or if the search fails to find the mail requested

            raise MailNotFoundError(f"No {subject} found for {target_start_date}")

        
        messages = payload["data"]

        message_id = None
        folder_id = None

        logger.info(f"{len(messages) = }")

        for message in messages:
            # get the first mail ids that begin with the stated subject
            if message["subject"].startswith(subject):

                message_id = message["messageId"]
                folder_id = message["folderId"]

                break

        

        if message_id is None:
            raise MailNotFoundError(f"No {subject} found for {target_start_date}")
        

        return folder_id, message_id
        

    def get_mail_content(self, folder_id, message_id) -> str:

        mail_url = (
            f"{mail_constants.ZOHO_API_BASE}/accounts/{self.client.account_id}"
            f"/folders/{folder_id}"
            f"/messages/{message_id}/content"
        )

        payload = self.client.make_get_request(mail_url)
        return payload["data"]["content"]