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

Further instructions on how to run and use the MCP application will be added here.
