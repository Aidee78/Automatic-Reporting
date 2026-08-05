"""
Responsibility

Handle authentication with the Zoho Mail API.

It should know how to obtain and refresh access tokens, but nothing about emails.

It might contain
class ZohoAuthenticator:
    def get_access_token(self) -> str:
        ...

    def refresh_access_token(self) -> str:
        ...
It should know
Client ID
Client Secret
Refresh Token
Token Endpoint
Token expiration
It should NOT know
How to search for emails
How to parse email content
Excel
Production reports

"""
import requests

from ..config.settings import ZohoSettings
from ..mail import mail_constants

from ..logging.logger import get_logger

logger = get_logger(__name__)


class ZohoAuthenticator:
    """
    Performs OAuth2 authentication with Zoho
    """

    ZOHO_TOKEN_URL = mail_constants.ZOHO_TOKEN_URL

    def __init__(self, settings: ZohoSettings) -> None:
        """
        Initialise the authenticator.

        Args:
            settings: Zoho OAuth2 configuration.
        """

        self.settings = settings


    def exchange_auth_code_for_tokens(self) -> tuple[str, str]:
        logger.info("Exchanging AUTH_CODE for access and refresh tokens with Zoho Mail.")
        """
        Exchanges the temporary authorisation code for the access and refresh tokens from ZOHO.

        Returns the access and refresh tokens else raise error
        """

        # parameters to be passes along in the POST request
        params = {
            "code": self.settings.auth_code,
            "grant_type": "authorization_code",
            "client_id": self.settings.client_id,
            "client_secret": self.settings.client_secret,
            "redirect_uri": self.settings.redirect_uri
        }

        
        data = self.make_post_request(params)

        if "refresh_token" in data:
            logger.info("Successful exchange of AUTH_CODE for access and refresh tokens.")
            return (data["access_token"], data["refresh_token"])
            
        logger.info("Unsuccessful exchange of AUTH_CODE for access and refresh tokens.")
        
        raise RuntimeError("ZohoAuthenticator failed to fetch the initial access and refresh tokens")

    def refresh_access_token(self) -> str:
        logger.info("Refreshing access token with Zoho Mail.")
        """
        Uses the permanent refresh token to generate a new 1-hour access token.
        """
        params = {
            "refresh_token": self.settings.refresh_token,
            "grant_type": "refresh_token",
            "client_id": self.settings.client_id,
            "client_secret": self.settings.client_secret
        }

        data = self.make_post_request(params)

        if "access_token" in data:
            logger.info("Successful refresh of access token")
            return data["access_token"]
        
        logger.info("Unsuccessful refresh of access token")
        
        raise RuntimeError("ZohoAuthenticator failed to fetch the 1-hour access token")

    def make_post_request(self, params):

        response = requests.post(self.ZOHO_TOKEN_URL, params=params, timeout=mail_constants.RESPONSE_TIMEOUT)

        response.raise_for_status()
        data = response.json()

        return data