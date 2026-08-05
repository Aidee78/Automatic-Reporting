from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv, set_key


project_root = Path(__file__).resolve().parent.parent.parent
env_path = project_root/".env"
load_dotenv(env_path)



@dataclass(slots=True, frozen=True)
class ZohoSettings:
    client_id: str
    client_secret: str
    redirect_uri: str
    auth_code: str | None
    refresh_token: str | None
    access_token: str | None

    @classmethod
    def from_env(cls) -> "ZohoSettings":
        return cls(
            client_id=os.environ["ZOHO_CLIENT_ID"],
            client_secret=os.environ["ZOHO_CLIENT_SECRET"],
            redirect_uri=os.environ["ZOHO_REDIRECT_URI"],
            auth_code=os.getenv("ZOHO_AUTH_CODE"),
            refresh_token=os.getenv("ZOHO_REFRESH_TOKEN"),
            access_token=os.getenv("ZOHO_ACCESS_TOKEN"),
        )


def set_access_token(access_token):
    set_key(env_path, "ZOHO_ACCESS_TOKEN", access_token)

def set_refresh_token(refresh_token):
    set_key(env_path, "ZOHO_REFRESH_TOKEN", refresh_token)


def load_project_settings() -> ZohoSettings: # so as to always get the latest settings instead of a stale version
    return ZohoSettings.from_env()