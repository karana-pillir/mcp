from nt import system
import os
from dotenv import load_dotenv
import sys
import json
import asyncio
import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration
from google.generativeai import types
from typing import List, Dict, Any
from fastmcp import Client
from fastmcp.client.logging import LogMessage
from datetime import datetime
import pytz


# --- Config ---
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-2.5-flash"

# --- NEW: Define the MCP Server URL ---
MCP_SERVER_URL = "http://localhost:8000/mcp"

# --- TIMEZONE CONFIGURATION ---
USER_TIMEZONE_NAME = 'Asia/Kolkata'
TARGET_TIMEZONE = pytz.utc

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

async def run_client():
    # Ensure the API key is configured
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)
        
    genai.configure(api_key=GEMINI_API_KEY)
    print(f"Connecting to MCP server at {MCP_SERVER_URL}...")
    async with Client(MCP_SERVER_URL, log_handler=server_log_handler) as client:
        try:
            tools = await client.list_tools()
            print(tools)
        except Exception as e:
            print(f"❌ Error: Could not connect to the MCP server at {MCP_SERVER_URL}.")
            print(f"   Please ensure the server is running. Details: {e}")
            sys.exit(1)
        class MCPTool:
            def __init__(self, name, description, inputSchema, **kwargs):
                self.name = name
                self.description = description
                self.inputSchema = inputSchema

        def transform_mcp_tools_to_gemini_dict(mcp_tools: List[Any]) -> List[Dict[str, Any]]:
            """
            Converts a list of custom MCP Tool objects into the dictionary format 
            required by the Gemini API's 'tools' parameter, stripping the unsupported 
            'default' key and integrating its value into the 'description' field.
            """
            gemini_tools_list = []
            
            for t in mcp_tools:
                tool_name = getattr(t, 'name')
                tool_description = getattr(t, 'description')
                input_schema = getattr(t, 'inputSchema', {}).copy()
                properties = input_schema.get('properties', {})
                if properties:
                    for prop_name, prop_data in properties.items():
                        if 'default' in prop_data:
                            default_value = prop_data['default']
                            del prop_data['default']
                tool_declaration = {
                   "function_declarations": [
                       {
                            "name": tool_name,
                            "description": tool_description,
                            # Pass the modified schema dictionary directly
                            "parameters": input_schema 
                       }
                    ]
                }
                gemini_tools_list.append(tool_declaration)

            return gemini_tools_list

        tool_descriptions = transform_mcp_tools_to_gemini_dict(tools)
        print("✅ Successfully connected. Available tools:", [t.name for t in tools])
        print(json.dumps(tool_descriptions, indent=4))
        #-All final output time format for 'start_time' and 'end_time' MUST be a complete ISOString ending with 'Z' (e.g., '2025-09-27T15:00:00Z').
        static_instructions = """
    -You are an AI Assistant specializing in drawing shapes using a Microsoft Paint.
    -If the user provides multiple drawing instructions, you must execute multiple function calls in a single response, The close_paint function must be called only once at the very end of your response.
    -if you are drawing more than one make sure to not overlap the shapes. you can modify the start_x and start_y coordinates to avoid overlapping.
    -**start_x > 100** and **start_y > 300**,canvas width is 1924 and height is 955 do not exit that.
    FORMAT INTRUCTIONS:
    - The user mentioned color should be converted to hex code if not already in hex.
    -Always use the following format for intent and response if no clear intent then intent is none: 
       { "intent": "[tool name]", "response": "[clarifying question]" }"""
        model = genai.GenerativeModel(
            GEMINI_MODEL,
            system_instruction=static_instructions # Use the correct parameter
        )
        chat = model.start_chat(history=[])

        while True:
            # --- GET DYNAMIC TIME CONTEXT ---
            time_info = get_current_time_info(USER_TIMEZONE_NAME)
            user_input = input("You: ").strip()
            if user_input.lower() in ("exit", "quit"):
                break
#             [TIMEZONE CONVERSION RULE]
# - Today's Date (in user's timezone, {time_info['user_timezone_name']}): {time_info['current_date']}
# - You MUST convert the calculated start and end times from **user timezone** to **UTC/GMT** before calling a tool.
            dynamic_prompt = f"""User message: {user_input}"""
            tool_config = {
    "function_calling_config": {
        "mode": "ANY"   # or "ANY" or "NONE"
    }
}
            response = chat.send_message(dynamic_prompt, tools=tool_descriptions)  
            function_call = None
            print(response)
            response_parts = response.candidates[0].content.parts
            function_calls = []
            for part in response_parts:
                if part.function_call:
                    function_calls.append(part.function_call)
            tool_response=[] 
            print(function_calls)    
            if function_calls:
                for function_call in function_calls:
                    function_name = function_call.name
                    arguments = dict(function_call.args)
                    try:
                        print(f"🤖 **GATEWAY CALLING TOOL:** {function_name} with args: {arguments}") 
                        # arguments = json.loads(json.dumps(arguments))
                        result = await client.call_tool(function_name, arguments)
                        tool_result = result.data
                        print(tool_result)
                        if function_name != "close_paint":
                            tool_response.append({"tool_name":function_name,"result":tool_result})
                    except Exception as e:
                        print(f"❌ **Error executing tool {function_name} (Client Side):** {e}")
                print(tool_response)  
                feedback_prompt = f"""
The user requested a tool call and result is {tool_response}, Please generate a natural language response to the user based on this result."""
                feedback_resp = chat.send_message(feedback_prompt)
                print("\n---")
                print("Gemini:", feedback_resp.text)
                print("---\n")
                if function_name == 'close_paint':
                    chat.history=[]
            else:
                json_output = json.loads(response.text)
                print("Gemini:",json_output.get("response"))
                print(chat.history)
                continue
            


if __name__ == "__main__":
    asyncio.run(run_client())