
# import os
# import sys
# import json
# import asyncio
# import google.generativeai as genai
# from fastmcp import Client
# from fastmcp.client.transports import StdioTransport
# from fastmcp.client.logging import LogMessage # For server log handling

# # --- Config ---
# # NOTE: Replace this with your actual Gemini API Key
# GEMINI_API_KEY = "AIzaSyC6ufM7DWYKWqeNJ3ET40J-uS4Y0r-3drE" 
# # Use the recommended, latest, and stable model
# GEMINI_MODEL = "gemini-2.5-flash"


# # --- SERVER LOG HANDLER FUNCTION ---
# async def server_log_handler(message: LogMessage):
#     """Prints logs received from the FastMCP server."""
#     level = message.level.upper()
#     msg = message.data.get('msg')
#     extra = message.data.get('extra')
    
#     # We use sys.stderr for server logs
#     log_line = f"[MCP SERVER LOG - {level}] {msg}"
    
#     if extra:
#         log_line += f" (EXTRA: {json.dumps(extra)})"

#     print(log_line, file=sys.stderr)


# async def run_client(server_path: str):
#     # Ensure the API key is configured
#     if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_ACTUAL_GEMINI_API_KEY":
#         print("Error: Please set a valid GEMINI_API_KEY.")
#         sys.exit(1)
        
#     genai.configure(api_key=GEMINI_API_KEY)

#     if not os.path.exists(server_path):
#         print(f"Error: Server file not found at {server_path}")
#         sys.exit(1)

#     # Start MCP server via StdioTransport
#     transport = StdioTransport(command=sys.executable, args=[server_path])

#     # Pass the log_handler to the Client constructor
#     async with Client(transport=transport, log_handler=server_log_handler) as client: 
#         tools = await client.list_tools()

#         # Prepare a human-readable description of each tool for Gemini
#         tool_descriptions = []
#         tool_schemas = {}
#         for t in tools:
#             schema = t.inputSchema or {}
#             # Record schema for validation
#             tool_schemas[t.name] = schema
#             tool_descriptions.append(
#                 f"Tool: {t.name}\nDescription: {t.description}\nRequired fields: {', '.join(schema.get('required', []))}\nOptional fields: {', '.join([k for k in schema.get('properties', {}) if k not in schema.get('required', [])])}"
#             )

#         print("Available tools:", [t.name for t in tools])
#         print(f"DEBUG: Tools available to check against JSON: {list(tool_schemas.keys())}") # Confirms registered tool names

#         chat = genai.GenerativeModel(GEMINI_MODEL).start_chat(history=[])

#         while True:
#             user_input = input("You: ").strip()
#             if user_input.lower() in ("exit", "quit"):
#                 break

#             # Build system prompt with all tool descriptions
#             system_prompt = f"""
# You are an AI assistant for Gmail and Google Calendar operations.
# You must respond in JSON. Use the following format:

# - send_email: {{ "to": "string", "subject": "string", "body": "string" }}
# - create_event: {{ "summary": "string", "description": "string", "start_time": "ISOString with Z for UTC (e.g., 2025-09-27T15:00:00Z)", "end_time": "ISOString with Z for UTC", "attendees": "array of emails" }}
# - list_events: {{ "time_range": "string" }}

# If any required fields are missing, ask the user for them in natural language before returning the JSON.
# If no clear intent, respond with {{ "intent": "none", "response": "[clarifying question]" }}

# Tools available:
# {chr(10).join(tool_descriptions)}

# User message: {user_input}
# """

#             # Send prompt to Gemini
#             response = chat.send_message(system_prompt)
            
#             intent = None
#             args = None
#             json_output = None
#             try:
#                 # json_output = json.loads(response.text)
#                   # 1. Clean the string by stripping whitespace and newlines
#                 json_string = response.text.strip()
                
#                 # 2. Try to remove the markdown code block wrappers (```json\n and \n```)
#                 if json_string.startswith('```'):
#                     # The replace count is 1 so it only replaces the first instance
#                     json_string = json_string.replace('```json', '', 1) 
#                     json_string = json_string.replace('```', '', 1)
                    
#                 # 3. Strip any residual whitespace/newlines again
#                 json_string = json_string.strip()
                
#                 # 4. Attempt to load the cleaned JSON
#                 json_output = json.loads(json_string)
#             except json.JSONDecodeError as e:
#                 print(response.text)
#                 continue

#             # --- TOOL PARSING LOGIC ---
         
#             if json_output.get("intent") == "none":
#                 print("Gemini:", json_output.get("response"))
#                 continue

#             # Look for a tool name as the top-level key
#             for tool_name in tool_schemas.keys():
#                 if tool_name in json_output:
#                     intent = tool_name
#                     args = json_output[tool_name]
#                     break

#             # If a valid tool intent was found
#             print(intent)
#             if intent:
#                 # Check for missing required fields
#                 missing = [
#                     f for f in tool_schemas[intent].get("required", [])
#                     if f not in args or args[f] in (None, "", [])
#                 ]
                
#                 if missing:
#                     # --- CRITICAL DEBUG: Tells you *why* the tool call is skipped ---
#                     print(f"⚠️ **CLIENT DEBUG:** Skipping tool call. Required fields missing: {missing}")
#                     continue

#                 # Safe to call MCP tool
#                 try:
#                     # Confirms tool call attempt
#                     print(f"🤖 **GATEWAY CALLING TOOL:** {intent} with args: {args}") 
                    
#                     result = await client.call_tool(intent, args)
#                     print(f"✅ **TOOL RESULT:** {result.data}")
#                 except Exception as e:
#                     print(f"❌ **Error executing tool {intent} (Client Side):** {e}")
#             else:
#                 # Fallback if the JSON was valid but didn't match any tool or "intent": "none"
#                 print("Gemini:", response.text)


# if __name__ == "__main__":
#     if len(sys.argv) < 2:
#         print("Usage: python gemini_gateway.py mcp_server.py")
#         sys.exit(1)
    
#     asyncio.run(run_client(sys.argv[1]))

import os
import sys
import json
import asyncio
import google.generativeai as genai
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from fastmcp.client.logging import LogMessage

# --- NEW IMPORTS AND CONFIG ---
from datetime import datetime
import pytz 

# --- Config ---
GEMINI_API_KEY = "AIzaSyC6ufM7DWYKWqeNJ3ET40J-uS4Y0r-3drE" 
GEMINI_MODEL = "gemini-2.5-flash"

# --- TIMEZONE CONFIGURATION ---
# The timezone your user is assumed to be in. Change this if needed.
USER_TIMEZONE_NAME = 'Asia/Kolkata' 
TARGET_TIMEZONE = pytz.utc          # Always convert the final time to UTC/GMT
# -----------------------------


# --- TIME INFO HELPER FUNCTION ---
def get_current_time_info(user_tz_name: str):
    """Calculates and formats current time info for the system prompt."""
    
    try:
        user_tz = pytz.timezone(user_tz_name)
    except pytz.exceptions.UnknownTimeZoneError:
        print(f"Warning: Unknown timezone '{user_tz_name}'. Defaulting to UTC.")
        user_tz = pytz.utc
        user_tz_name = 'UTC'
        
    now_user_tz = datetime.now(user_tz)
    now_gmt = now_user_tz.astimezone(TARGET_TIMEZONE)
    
    current_user_datetime = now_user_tz.strftime("%Y-%m-%dT%H:%M:%S")
    current_gmt_datetime = now_gmt.strftime("%Y-%m-%dT%H:%M:%S") + 'Z'
    
    return {
        "current_date": now_user_tz.strftime("%Y-%m-%d"),
        "user_timezone_name": user_tz_name,
        "target_timezone_name": TARGET_TIMEZONE.tzname(now_gmt),
        "user_reference": current_user_datetime,
        "gmt_reference": current_gmt_datetime
    }
# ---------------------------------


# --- SERVER LOG HANDLER FUNCTION ---
async def server_log_handler(message: LogMessage):
    """Prints logs received from the FastMCP server."""
    level = message.level.upper()
    msg = message.data.get('msg')
    extra = message.data.get('extra')
    
    log_line = f"[MCP SERVER LOG - {level}] {msg}"
    
    if extra:
        log_line += f" (EXTRA: {json.dumps(extra)})"

    print(log_line, file=sys.stderr)


async def run_client(server_path: str):
    # Ensure the API key is configured
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)
        
    genai.configure(api_key=GEMINI_API_KEY)

    if not os.path.exists(server_path):
        print(f"Error: Server file not found at {server_path}")
        sys.exit(1)

    # Start MCP server via StdioTransport
    transport = StdioTransport(command=sys.executable, args=[server_path])

    # Pass the log_handler to the Client constructor
    async with Client(transport=transport, log_handler=server_log_handler) as client: 
        tools = await client.list_tools()

        # Prepare tool schemas
        tool_descriptions = []
        tool_schemas = {}
        for t in tools:
            schema = t.inputSchema or {}
            tool_schemas[t.name] = schema
            tool_descriptions.append(
                f"Tool: {t.name}\nDescription: {t.description}\nRequired fields: {', '.join(schema.get('required', []))}\nOptional fields: {', '.join([k for k in schema.get('properties', {}) if k not in schema.get('required', [])])}"
            )

        print("Available tools:", [t.name for t in tools])
        print(f"DEBUG: Tools available to check against JSON: {list(tool_schemas.keys())}") 

        chat = genai.GenerativeModel(GEMINI_MODEL).start_chat(history=[])

        while True:
            # --- GET DYNAMIC TIME CONTEXT ---
            time_info = get_current_time_info(USER_TIMEZONE_NAME)
            # ------------------------------

            user_input = input("You: ").strip()
            if user_input.lower() in ("exit", "quit"):
                break

            # Build system prompt with all dynamic time and tool descriptions
            system_prompt = f"""
You are an AI assistant for Gmail and Google Calendar operations.

CURRENT TIME CONTEXT:
- Today's Date (in user's timezone, {time_info['user_timezone_name']}): {time_info['current_date']}
- Current Date/Time (in user's timezone, {time_info['user_timezone_name']}): {time_info['user_reference']}
- **Current Date/Time (in required output timezone, {time_info['target_timezone_name']}): {time_info['gmt_reference']}**

INSTRUCTIONS:
1. If the user provides a time, ASSUME that time is in the user's timezone, **{time_info['user_timezone_name']}**.
2. You MUST convert the calculated start and end times from **{time_info['user_timezone_name']}** to **UTC/GMT** before populating the JSON.
3. The final output time format for 'start_time' and 'end_time' MUST be a complete ISOString ending with 'Z' (e.g., '2025-09-27T15:00:00Z').
4. you should ask the end time and particpants(attendees)

You must respond ONLY with JSON. Use the following format:

- send_email: {{ "to": "string", "subject": "string", "body": "string" }}
- create_event: {{ "summary": "string", "description": "string", "start_time": "ISOString with Z for UTC (e.g., 2025-09-27T15:00:00Z)", "end_time": "ISOString with Z for UTC", "attendees": "array of emails" }}
- list_events: {{ "time_range": "string" }}

If any required fields are missing, ask the user for them in natural language before returning the JSON.
If no clear intent, respond with {{ "intent": "none", "response": "[clarifying question]" }}

Tools available:
{chr(10).join(tool_descriptions)}

User message: {user_input}
"""
            # Send prompt to Gemini
            response = chat.send_message(system_prompt)
            
            intent = None
            args = None
            json_output = None
            
            try:
                # 1. Clean the string by stripping whitespace and newlines
                json_string = response.text.strip()
                
                # 2. Try to remove the markdown code block wrappers (```json\n and \n```)
                if json_string.startswith('```'):
                    # The replace count is 1 so it only replaces the first instance
                    json_string = json_string.replace('```json', '', 1) 
                    json_string = json_string.replace('```', '', 1)
                    
                # 3. Strip any residual whitespace/newlines again
                json_string = json_string.strip()
                
                # 4. Attempt to load the cleaned JSON
                json_output = json.loads(json_string)
                
            except json.JSONDecodeError as e:
                # If decoding fails, print the raw text and error details for debugging
                #print("Gemini: [JSON Clean & Decode Failed. Raw Response Below]")
                #print(response.text)
                #print(f"Error Details: {e}")
                continue

            # --- TOOL PARSING LOGIC ---
            
            if json_output.get("intent") == "none":
                print("Gemini:", json_output.get("response"))
                continue

            # Look for a tool name as the top-level key
            for tool_name in tool_schemas.keys():
                if tool_name in json_output:
                    intent = tool_name
                    args = json_output[tool_name]
                    break

            # If a valid tool intent was found
            if intent:
                # Check for missing required fields
                missing = [
                    f for f in tool_schemas[intent].get("required", [])
                    if f not in args or args[f] in (None, "", [])
                ]
                
                if missing:
                    print(f"⚠️ **CLIENT DEBUG:** Skipping tool call. Required fields missing: {missing}")
                    continue

                # Safe to call MCP tool
                try:
                    print(f"🤖 **GATEWAY CALLING TOOL:** {intent} with args: {args}") 
                    
                    result = await client.call_tool(intent, args)
                    #print(f"✅ **TOOL RESULT:** {result.data}")
                    tool_result = result.data
                    #print(f"✅ Tool result: {tool_result}")

                    # --- Send tool result back to Gemini for a text-based reply ---
                    feedback_prompt = f"""
The user requested a tool call: {intent}.
The arguments were: {json.dumps(args)}
The tool result was: {json.dumps(tool_result)}

Please generate a natural language response to the user based on this result.
"""
                    feedback_resp = chat.send_message(feedback_prompt)
                    print("\n---")
                    print("Gemini:", feedback_resp.text)
                    print("---\n")
                except Exception as e:
                    print(f"❌ **Error executing tool {intent} (Client Side):** {e}")
            else:
                # Fallback if the JSON was valid but didn't match any tool or "intent": "none"
                print("Gemini:", response.text)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python gemini_gateway.py mcp_server.py")
        sys.exit(1)
    
    # Check for pytz dependency before running
    try:
        import pytz
    except ImportError:
        print("Error: The 'pytz' library is required for timezone functionality. Please install it using: pip install pytz")
        sys.exit(1)
        
    asyncio.run(run_client(sys.argv[1]))

