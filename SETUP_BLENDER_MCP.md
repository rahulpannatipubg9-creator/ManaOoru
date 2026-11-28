# 🔧 Setup Blender MCP Server

This will allow me to create the KTM 390 Adventure bike directly in Blender through MCP!

## Step 1: Install Prerequisites

Make sure you have `uv` and `uvx` installed (Python package manager):

```bash
# Check if you have it
which uvx

# If not, install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Step 2: Configure MCP in Kiro

1. **Open Command Palette** in Kiro: `Cmd + Shift + P`
2. Search for: **"MCP: Edit Configuration"** or **"Open MCP Config"**
3. Add this configuration:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["mcp-for-blender"],
      "env": {
        "FASTMCP_LOG_LEVEL": "ERROR"
      },
      "disabled": false
    }
  }
}
```

## Step 3: Install Blender Plugin

The MCP server needs a plugin running inside Blender:

1. **Start Blender**
2. Open Blender's **Python Console** (Scripting workspace)
3. Run this command:

```python
import subprocess
import sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "mcp-for-blender"])
```

OR install via terminal:

```bash
# Find Blender's Python (usually at this location on Mac)
/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.11 -m pip install mcp-for-blender
```

## Step 4: Start the MCP Server in Blender

In Blender's **Python Console** or **Text Editor**, run:

```python
import asyncio
from mcp_for_blender.server import run_server

# Start the MCP server
asyncio.run(run_server())
```

## Step 5: Restart Kiro

1. Restart Kiro IDE
2. The Blender MCP tools will now be available!

## Step 6: I Can Now Create the Bike!

Once setup is complete, tell me:
> "Create the KTM 390 Adventure bike"

And I'll use the MCP tools to:
- ✅ Create all 110+ components directly in Blender
- ✅ Apply materials (orange, black, chrome)
- ✅ Position everything correctly
- ✅ Set up the complete hierarchy
- ✅ Add camera and lighting

---

## Alternative: Simpler Method

If MCP setup is complex, I can also:

1. **Generate the Python script** (already done ✓)
2. **You run it in Blender** (just click Run Script button)
3. **I can then guide you** on refinements

The Python script method is faster and doesn't require MCP configuration.

---

## Verify MCP is Working

After setup, in Kiro chat, ask me:
> "List available MCP servers"

You should see "blender" listed with tools like:
- `create_object`
- `add_material`
- `set_transform`
- etc.

---

## Troubleshooting

**Error: "uvx not found"**
- Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Restart terminal

**Error: "Blender MCP not connecting"**
- Make sure Blender is running
- Make sure the MCP server script is running inside Blender
- Check Kiro's MCP panel for connection status

**Simpler alternative?**
- Just use the Python script method - open Blender, run the script I created!

---

Need help with any step? Let me know!
