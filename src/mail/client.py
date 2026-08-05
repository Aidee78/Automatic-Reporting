import requests

from ..mail import mail_constants


class ZohoMailClient:
    ZOHO_API_BASE = mail_constants.ZOHO_API_BASE
    ACCOUNT_URL = mail_constants.ACCOUNT_URL

    def __init__(self, access_token) -> None:
        self.access_token = access_token
        self.account_id = self.get_account_id()


    def get_account_id(self) -> str:
        """
        gets the account id
        """

        headers = {
            "Authorization": f"Zoho-oauthtoken {self.access_token}"
        }

        response = requests.get(self.ACCOUNT_URL, headers=headers, timeout=mail_constants.RESPONSE_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        if data.get("status", {}).get("code") != 200:
            raise RuntimeError("ZohoMailClient could not get account id")
        
        return data["data"][0]["accountId"]
    

    def make_get_request(self, messages_url, params = None):
        headers = {
            "Authorization": f"Zoho-oauthtoken {self.access_token}"
        }
        
        response = requests.get(
            messages_url,
            headers=headers,
            params=params,
            timeout=mail_constants.RESPONSE_TIMEOUT
        )
        print(response.url)
        response.raise_for_status()

        payload = response.json()

        return payload