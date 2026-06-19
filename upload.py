"""
Google Drive File Uploader.

This script provides functions and a command-line interface to upload files
to Google Drive using the Google Drive API v3.
"""

import argparse
import json
import mimetypes
import os

from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

# Scopes required to upload and manage files created by this application.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def get_credentials(credentials_path="credentials.json", token_path="token.json"):
    """
    Authenticates the user/service account and returns Google API credentials.

    Supports:
      1. Loading from existing token.json (if previously authorized via OAuth flow)
      2. Service Account JSON file (if credentials.json contains a service account key)
      3. OAuth Client ID JSON file (initiating a desktop application flow)
    """
    creds = None

    # 1. Attempt to load existing OAuth token
    if os.path.exists(token_path):
        try:
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
            print(f"Loaded existing OAuth token from '{token_path}'")
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Warning: Could not load token from '{token_path}': {e}. Re-authenticating.")
            creds = None

    # 2. If no valid OAuth token found, authenticate using the credentials JSON file
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired access token...")
            try:
                creds.refresh(Request())
            except GoogleAuthError as e:
                print(f"Error refreshing token: {e}. Re-authenticating.")
                creds = None

        if not creds:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Credentials file '{credentials_path}' not found.\n"
                    "Please place a valid credentials.json (OAuth Client ID or Service Account Key) "
                    "in the working directory or specify the path with --creds."
                )

            # Read the credentials JSON to determine the auth type
            with open(credentials_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Case A: Service Account Key
            if data.get("type") == "service_account":
                print("Authenticating as Service Account...")
                creds = service_account.Credentials.from_service_account_file(
                    credentials_path, scopes=SCOPES
                )
            # Case B: OAuth 2.0 Client ID (Desktop Application)
            else:
                print("No active token found. Launching local browser for OAuth 2.0...")
                flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)
                # Save the new token for future runs
                with open(token_path, "w", encoding="utf-8") as token:
                    token.write(creds.to_json())
                print(f"Authorization successful. Token saved to '{token_path}'.")

    return creds


def upload_file(file_path, folder_id=None, dest_name=None, credentials_path="credentials.json"):
    """
    Uploads a file to Google Drive.

    Parameters:
      file_path (str): Path to the local file to upload.
      folder_id (str): Optional Google Drive folder ID to upload the file to.
      dest_name (str): Optional destination name for the file in Google Drive.
      credentials_path (str): Path to credentials.json.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Local file '{file_path}' does not exist.")

    creds = get_credentials(credentials_path)

    # Automatically detect the file's MIME type
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "application/octet-stream"

    # Determine the destination filename
    filename = dest_name if dest_name else os.path.basename(file_path)

    # Define file metadata
    file_metadata = {
        "name": filename
    }

    # Set parent folder if provided
    if folder_id:
        file_metadata["parents"] = [folder_id]

    try:
        # Build the Drive API client
        service = build("drive", "v3", credentials=creds)

        # Prepare the file media upload (resumable=True for reliability/large files)
        media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)

        print(f"Uploading '{filename}' ({mime_type}) to Google Drive...")

        # Execute the upload
        # pylint: disable=no-member
        file = (
            service.files()
            .create(body=file_metadata, media_body=media, fields="id, name, webViewLink")
            .execute()
        )

        print("\n🎉 Upload Successful!")
        print(f"File Name: {file.get('name')}")
        print(f"File ID:   {file.get('id')}")
        print(f"View Link: {file.get('webViewLink')}")
        return file

    except HttpError as error:
        print(f"\n❌ Google Drive API error occurred: {error}")
        return None


def main():
    """
    Parse command-line arguments and run the file upload logic.
    """
    parser = argparse.ArgumentParser(
        description="Upload a local file to Google Drive using the Drive API v3."
    )
    parser.add_argument(
        "file_path",
        help="Path to the local file to upload."
    )
    parser.add_argument(
        "--folder-id",
        help="Optional destination Google Drive folder ID."
    )
    parser.add_argument(
        "--name",
        help="Optional destination file name (defaults to local file name)."
    )
    parser.add_argument(
        "--creds",
        default="credentials.json",
        help="Path to Google credentials JSON file (default: credentials.json)."
    )

    args = parser.parse_args()

    try:
        upload_file(
            file_path=args.file_path,
            folder_id=args.folder_id,
            dest_name=args.name,
            credentials_path=args.creds
        )
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
