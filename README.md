# MCP (Model Context Protocol)

This repository contains the code for the Model Context Protocol (MCP) application.

## Setup

### Google Service Account

This project requires a `service_account.json` file for authentication with Google services. This file should **NOT** be committed to Git.

To obtain and configure your `service_account.json` file:

1.  Go to the Google Cloud Console.
2.  Navigate to "IAM & Admin" > "Service Accounts".
3.  Create a new service account or select an existing one.
4.  Under "Keys", click "Add Key" > "Create new key".
5.  Select "JSON" as the key type and click "Create".
6.  A `service_account.json` file will be downloaded to your computer.
7.  Place this `service_account.json` file in the root of the `mcp` directory.

### Installation

1.  Clone this repository:
    ```bash
    git clone https://github.com/karana-pillir/mcp.git
    cd mcp
    ```
2.  Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```

## Usage


## Components

### 1. MCP Client (`gemini_gateway.py`)
The MCP client acts as a gateway between a user and the MCP server, leveraging Google Gemini for natural language understanding and tool invocation. It:
- Connects to the MCP server using a subprocess and communicates via standard I/O.
- Uses Google Gemini (Generative AI) to interpret user input and generate structured JSON commands for email and calendar operations.
- Dynamically injects current time and timezone context into prompts.
- Handles tool schemas and required fields, prompting the user for missing information.
- Calls server tools (like `create_event`) and relays results back to the user in natural language.

**Run the client:**
```bash
python gemini_gateway.py mcp_server.py
```
You can interact with the assistant in the terminal. Type `exit` or `quit` to stop.

### 2. MCP Server (`mcp_server.py`)
The MCP server exposes tools for Google Calendar (and potentially Gmail) via the FastMCP protocol. It:
- Handles authentication with Google APIs using OAuth2 (requires `service_account.json` and `token.json`).
- Implements tools such as `create_event` for creating Google Calendar events with Google Meet links.
- Validates required fields and provides detailed error messages.
- Can be extended with additional tools for more operations.

**Run the server (standalone):**
```bash
python mcp_server.py
```
Or, it will be started automatically by the client script.

## Architecture Overview

```
User <-> Gemini Gateway (Client) <-> MCP Server <-> Google APIs
```
- The client translates user intent into structured tool calls.
- The server executes those tool calls using Google APIs and returns results.

## Example Usage

1. Start the client:
    ```bash
    python gemini_gateway.py mcp_server.py
    ```
2. Example conversation:
    - **You:** "Schedule a meeting with alice@example.com tomorrow at 3pm."
    - **Assistant:** (Asks for missing details, then creates the event and provides a Meet link.)

## Requirements

- Python 3.8+
- Google Cloud service account credentials (`service_account.json`)
- Required Python packages (see `requirements.txt`)

## Security Note
Do **not** commit your `service_account.json` or `token.json` to version control.
