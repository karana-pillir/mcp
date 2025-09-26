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

@mcp.tool(name="create_event") # Ensure the name is correct here
async def create_calendar_invite(
    summary: str,
    description: str = "",
    start_time: str = "",
    end_time: str = "",
    attendees: List[str] = [],
    calendar_id: str = "primary",
    # ADD CONTEXT PARAMETER FOR LOGGING
    ctx: Context = None 
) -> dict:
    """
    Create a Google Calendar event using user OAuth credentials.
    """
    if ctx:
        await ctx.info(f"Tool called with arguments: Summary='{summary}', Start='{start_time}'")
    
    # Check for missing data before Google API call
    if not summary or not start_time or not end_time:
        if ctx:
            await ctx.error("Required fields (summary, start_time, end_time) are missing. Aborting.")
        return {"error": "Missing required time or summary information."}
    print('tool is running')
    try:
        event = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start_time},
            "end": {"dateTime": end_time},
            "attendees": [{"email": a} for a in attendees],
            # Add conference data for Google Meet if attendees are present (Optional, but good practice)
            "conferenceData": {"createRequest": {"requestId": "fastmcp-meet-request"}} if attendees else None 
        }
        
        if ctx:
            await ctx.debug(f"Attempting to insert event into calendar '{calendar_id}'...")
            
        created = calendar_service.events().insert(
            calendarId=calendar_id,
            body=event,
            sendUpdates="all"
        ).execute()
        
        if ctx:
            await ctx.info(f"Event successfully created! ID: {created.get('id')}")
            
        return {
            "eventId": created.get("id"),
            "htmlLink": created.get("htmlLink"),
            "raw_response": created
        }
    except Exception as e:
        error_msg = f"Google Calendar API Error: {str(e)}"
        if ctx:
            await ctx.error(error_msg)
        return {"error": error_msg}

if __name__ == "__main__":
    mcp.run()