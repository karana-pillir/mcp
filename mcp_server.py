# import os
# import json
# import webbrowser
# from typing import List

# from fastmcp import FastMCP

# from google_auth_oauthlib.flow import InstalledAppFlow
# from googleapiclient.discovery import build
# from google.oauth2.credentials import Credentials
# from google.auth.transport.requests import Request

# # --- Config ---
# OAUTH_FILE = "service_account.json"  # your installed app JSON
# TOKEN_FILE = "token.json"        # store access/refresh token
# SCOPES = ["https://www.googleapis.com/auth/calendar"]

# # --- Authenticate user ---
# def get_credentials():
#     creds = None
#     # Load saved tokens if exist
#     if os.path.exists(TOKEN_FILE):
#         creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

#     # If no valid credentials, do OAuth flow
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(OAUTH_FILE, SCOPES)
#             creds = flow.run_local_server(port=0)
#         # Save the credentials for next run
#         with open(TOKEN_FILE, "w") as f:
#             f.write(creds.to_json())

#     return creds

# creds = get_credentials()
# calendar_service = build("calendar", "v3", credentials=creds)

# # --- FastMCP Server ---
# mcp = FastMCP("calendar_mcp_server")

# @mcp.tool(name="create_event")
# def create_calendar_invite(
#     summary: str,
#     description: str = "",
#     start_time: str = "",
#     end_time: str = "",
#     attendees: List[str] = [],
#     calendar_id: str = "primary"
# ) -> dict:
#     """
#     Create a Google Calendar event using user OAuth credentials.
#     """
#     try:
#         event = {
#             "summary": summary,
#             "description": description,
#             "start": {"dateTime": start_time},
#             "end": {"dateTime": end_time},
#             "attendees": [{"email": a} for a in attendees],
#         }
#         created = calendar_service.events().insert(
#             calendarId=calendar_id,
#             body=event,
#             sendUpdates="all"
#         ).execute()
#         return {
#             "eventId": created.get("id"),
#             "htmlLink": created.get("htmlLink"),
#             "raw_response": created
#         }
#     except Exception as e:
#         return {"error": str(e)}

# if __name__ == "__main__":
#     mcp.run()
import os
import json
import webbrowser
import uuid
from typing import List

# Import Context for logging
from fastmcp import FastMCP, Context 

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

# ... (rest of imports and get_credentials function) ...
from fastmcp import FastMCP


OAUTH_FILE = "service_account.json"  # your installed app JSON
TOKEN_FILE = "token.json"        # store access/refresh token
SCOPES = ["https://www.googleapis.com/auth/calendar"]

def get_credentials():
     creds = None
    # Load saved tokens if exist
     if os.path.exists(TOKEN_FILE):
         creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

     # If no valid credentials, do OAuth flow
     if not creds or not creds.valid:
         if creds and creds.expired and creds.refresh_token:
             creds.refresh(Request())
         else:
             flow = InstalledAppFlow.from_client_secrets_file(OAUTH_FILE, SCOPES)
             creds = flow.run_local_server(port=0)
         # Save the credentials for next run
         with open(TOKEN_FILE, "w") as f:
             f.write(creds.to_json())

     return creds

creds = get_credentials()
calendar_service = build("calendar", "v3", credentials=creds)

# --- FastMCP Server ---
mcp = FastMCP("calendar_mcp_server")
# always ask the user **all the arguments**

@mcp.tool(name="create_event")
async def create_calendar_invite(
    summary: str,
    start_time: str,
    end_time: str,
    description: str = "",
    attendees: List[str] = [],
    calendar_id: str = "primary",
    ctx: Context = None
) -> dict:
    """Create a Google Calendar event with a Google Meet link (even if no attendees). 
    Args():
        summary: The **title** of the calendar event
        start_time: The **start time** of the event
        end_time: The **end time** of the event
        description(str): Detailed notes or description for the event
        attendees(List[str]): A list of email addresses of people to invite"""
    if ctx:
        await ctx.info(f"Tool called with arguments: Summary='{summary}', Start='{start_time}'")

    # Required fields check
    if not summary or not start_time or not end_time:
        if ctx:
            await ctx.error("Required fields (summary, start_time, end_time) are missing. Aborting.")
        return {"error": "Missing required time or summary information."}

    try:
        # Always request Meet link
        event = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start_time},
            "end": {"dateTime": end_time},
            "attendees": [{"email": a} for a in attendees] if attendees else [],
            "conferenceData": {
                "createRequest": {
                    "requestId": str(uuid.uuid4())  # required unique requestId
                }
            }
        }

        if ctx:
            await ctx.debug(f"Inserting event into calendar '{calendar_id}' with Meet link...")

        created = calendar_service.events().insert(
            calendarId=calendar_id,
            body=event,
            conferenceDataVersion=1,  # required for Meet link
            sendUpdates="all"
        ).execute()

        # Extract Meet link
        meet_link = None
        if "conferenceData" in created:
            entry_points = created["conferenceData"].get("entryPoints", [])
            for ep in entry_points:
                if ep.get("entryPointType") == "video":
                    meet_link = ep.get("uri")

        if ctx:
            await ctx.info(f"Event created! ID: {created.get('id')}, Meet: {meet_link}")

        return {
            "eventId": created.get("id"),
            "htmlLink": created.get("htmlLink"),
            "meetLink": meet_link,
            "raw_response": created
        }

    except Exception as e:
        error_msg = f"Google Calendar API Error: {str(e)}"
        if ctx:
            await ctx.error(error_msg)
        return {"error": error_msg}

if __name__ == "__main__":
    # mcp.run()
     mcp.run(transport="http", host="localhost", port=8000, path="/mcp")

