# Home Assistant MCP Server

A lightweight MCP server for your own Home Assistant setup.

This repository contains a minimal MCP server implementation you can run on your home network to integrate and extend your Home Assistant instance.

**What's here**:
- `src/mcp_server.py`: Main MCP server program.
- `src/config.py`: Configuration for the server (edit for your environment).
- `src/tools/hass_tools.py`: Home Assistant helper utilities.
- `requirements.txt`: Python dependencies.

Getting started

1. Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

2. Edit configuration in `src/config.py` to match your Home Assistant URLs and credentials.

3. Run the MCP server from the project root:

```bash
python3 src/mcp_server.py
```

Notes

- This project is intended to run on a local machine or small server within your home network.
- Keep your Home Assistant tokens and credentials secure; prefer environment variables or a secrets manager.

Contributing

Feel free to open issues or PRs for improvements, bug fixes, or feature requests.

License

Use as you like; add a license file if you want to share this publicly.

