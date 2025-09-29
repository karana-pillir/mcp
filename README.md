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



### MCP Client (`gemini_gateway.py`)
The MCP client is a smart gateway that connects to the Paint MCP server (`paint_mcp_server.py`). It leverages Google Gemini for natural language understanding and can:
- Connect to the Paint MCP server via HTTP (default: `http://localhost:8000/mcp`).
- Dynamically discover all available tools (functions) from the Paint server.
- Interpret user input and generate structured tool calls for drawing and coloring shapes in Paint.
- Support multiple tool calls in a single user message (e.g., "Draw a square and a rectangle" will trigger both tools).
- Handle tool schemas, required fields, and prompt for missing information.
- Relay results (including images as data URIs) and natural language responses back to the user.

**Run the client:**
```bash
python gemini_gateway.py
```
You can interact with the assistant in the terminal. Type `exit` or `quit` to stop.

### MCP Server for Microsoft Paint (`paint_mcp_server.py`)
This server exposes tools for automating Microsoft Paint, allowing you to draw and color shapes programmatically. It:
- Provides tools such as `draw_square`, `draw_rectangle`, `draw_circle`, and `draw_triangle` to draw and color shapes in Paint.
- Supports specifying position, size, and color for each shape (with non-overlapping logic for multiple shapes).
- Can return a screenshot of the Paint window after drawing.
- Includes a `close_paint` tool to close Paint and save the final drawing.

**Run the Paint server:**
```bash
python paint_mcp_server.py
```




## Architecture Overview

```
User <-> Gemini Gateway (Client) <-> [MCP Servers: Paint, ...] <-> External APIs/Apps
```
- The client translates user intent into structured tool calls.
- The client can call multiple tools (even from different servers) in a single user message.
- Each server executes its tool calls and returns results (including images for Paint).


## Example Usage

1. Start the client:
    ```bash
    python gemini_gateway.py
    ```
2. Example conversation (Paint):
    - **You:** "Draw a red square of size 100 and a blue rectangle of width 200 and height 150. or Draw a house.red roof,light grey building,skyblue windows,a medium sized skyblue window at center of roof and a light brown door with small grey knob. draw at center of canvas"
    - **Assistant:** (Draws both shapes in Paint, returns a screenshot as a data URI, and describes the result.)

## Requirements

- Python 3.8+
- Required Python packages (see `requirements.txt`)
