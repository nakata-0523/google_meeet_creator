import os
import webbrowser
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.apps import meet_v2

# ===== 設定 =====
SCOPES = ["https://www.googleapis.com/auth/meetings.space.created"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def authenticate() -> Credentials:
    """OAuth認証を行い、認証情報を返す"""
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 トークンを更新中...")
            creds.refresh(Request())
        else:
            print("🔐 ブラウザでGoogle認証を行ってください...")
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w", encoding="utf-8") as token:
            token.write(creds.to_json())

        print("✅ 認証成功")

    return creds


def create_meeting_space() -> tuple[str, str, str]:
    """
    Google Meet の会議スペースを作成する

    Returns:
        tuple[str, str, str]:
            (space_name, meeting_uri, meeting_code)
    """
    creds = authenticate()

    client = meet_v2.SpacesServiceClient(credentials=creds)

    request = meet_v2.CreateSpaceRequest()
    response = client.create_space(request=request)

    space_name = response.name
    meeting_uri = response.meeting_uri
    meeting_code = response.meeting_code

    return space_name, meeting_uri, meeting_code


def open_meeting_link(url: str) -> None:
    """ブラウザで参加リンクを開く"""
    try:
        webbrowser.open_new_tab(url)
        print("🌐 ブラウザでGoogle Meetを開きました。")
    except Exception as e:
        print(f"⚠️ ブラウザを自動で開けませんでした: {e}")


def ask_yes_no(message: str) -> bool:
    answer = input(f"{message} [y/N]: ").strip().lower()
    return answer in ("y", "yes")


def main():
    print("=" * 60)
    print("   Google Meet ミーティング作成システム")
    print("=" * 60)

    try:
        print("\n📌 Google Meet の会議スペースを作成しています...")
        space_name, meeting_uri, meeting_code = create_meeting_space()

        print("\n✅ ミーティング作成完了")
        print(f"スペース名   : {space_name}")
        print(f"参加リンク   : {meeting_uri}")
        print(f"会議コード   : {meeting_code}")

        if ask_yes_no("\n今すぐブラウザで開きますか？"):
            open_meeting_link(meeting_uri)

    except Exception as e:
        print(f"\n❌ エラー: {e}")


if __name__ == "__main__":
    main()