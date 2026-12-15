# Local MCP server

Connect Reel Kit to an MCP-compatible assistant using local stdio. The server offers `inspect_video`, `list_styles`, and `render_reel`. Rendering combines clips in order with optional SRT captions, optional music and ten full reel looks. It does not transcribe audio or automatically choose cuts. For word-timed talking-head graphics, the original scripts remain available separately.

## Install

Install Python 3.10+ and FFmpeg/FFprobe (with FFmpeg's `ass` filter for captions), then clone this repository. From the repository directory run:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp_server/requirements.txt
```

On Windows use `.venv\Scripts\python.exe` in place of `.venv/bin/python`. Choose or create a local folder for the videos and outputs the assistant may use. Put your media, optional music and optional SRT captions inside it.

## Connect your assistant

Add a local stdio server to your MCP-compatible app. The precise settings location depends on the app. This common JSON shape is an example; replace both absolute paths with paths on your computer:

```json
{
  "mcpServers": {
    "reel-kit": {
      "command": "/absolute/path/to/reel-kit/.venv/bin/python",
      "args": ["/absolute/path/to/reel-kit/mcp_server/server.py"],
      "env": {
        "REEL_KIT_WORKSPACE": "/absolute/path/to/my-reel-files"
      }
    }
  }
}
```

Restart the assistant if needed. Ask it, for example: “Inspect `clip1.mp4` and `clip2.mp4`, combine them in that order, use the travel reel look and `captions.srt`, and save `finished.mp4`.” Paths are relative to the configured workspace. The server refuses paths outside it and does not overwrite existing output files. The output directory must already exist. Video and audio inputs must use a supported common media extension.

## Privacy

The server itself runs on your computer, communicates with the assistant via stdio, and does not upload media. FFmpeg and FFprobe are restricted to local file and pipe protocols. Files and rendered outputs remain on the local machine. Temporary processing files are created locally and removed after rendering.

The assistant receives tool results such as file names and video metadata, and the conversation may be sent to its AI provider depending on the app and its settings. This server cannot control what the assistant or other tools share. Workspace path checks are a guardrail, not an operating-system sandbox: run it only with media you trust and use your operating system's permissions if stronger isolation is needed.

Rendering can take time and uses temporary disk space. Captions are supplied by you as SRT timed against the final sequence; the 12 styles are caption looks, not complete editing templates, and `karaoke` does not animate individual words. See [general reels](../workflows/general/README.md) for details.

Call `list_styles` to discover the ten `reel_looks` and their default captions. Pass a look to `render_reel` using `look`; its `style` argument independently overrides the caption preset. Looks apply a grade, framing, graphic accents and short transitions per clip. See [general reels](../workflows/general/README.md#full-reel-looks).
