"""Print the number of received Gmail messages from today.

Setup:
  1. Enable the Gmail API in a Google Cloud project.
  2. Download an OAuth client as gmail/credentials.json.
  3. Install dependencies:
       python -m pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
  4. Run this script. The first run opens a browser for Google authorization
     and saves a refreshable token in gmail/token.json.

The count uses the local timezone configured below and excludes sent messages
and drafts. Gmail's default search scope excludes Spam and Trash.
"""

from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


EMAIL_ADDRESS = "sinnud@gmail.com"
TIMEZONE = "America/Chicago"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
HERE = Path(__file__).resolve().parent
CREDENTIALS_FILE = HERE.parent / "userdata" / "gmailMcpServerCredential.json"
TOKEN_FILE = HERE / "token.json"


def get_credentials() -> Credentials:
    credentials = None
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                f"OAuth client file not found: {CREDENTIALS_FILE}\n"
                "Download a Desktop app OAuth client from Google Cloud and save it there."
            )
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )
        credentials = flow.run_local_server(port=0)

    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    return credentials


def count_today_messages() -> int:
    local_tz = ZoneInfo(TIMEZONE)
    today = datetime.now(local_tz).date()
    start = datetime.combine(today, time.min, tzinfo=local_tz)
    end = start + timedelta(days=1)

    # Gmail supports Unix timestamps in after:/before: search operators.
    query = (
        f"after:{int(start.timestamp())} before:{int(end.timestamp())} "
        "-in:sent -in:drafts"
    )

    service = build("gmail", "v1", credentials=get_credentials())
    count = 0
    page_token = None

    while True:
        response = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=500, pageToken=page_token)
            .execute()
        )
        count += len(response.get("messages", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            return count


if __name__ == "__main__":
    print(f"Received today: {count_today_messages()}")
