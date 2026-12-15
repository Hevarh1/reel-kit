# Local MCP server

Connect Reel Kit to an MCP-compatible assistant using local stdio. The server offers `inspect_video`, `list_styles`, and `render_reel`. Rendering combines clips in order with optional SRT captions, optional music, ten reel looks, and timed animated visual beats. It does not transcribe audio or automatically choose cuts. For word-timed talking-head graphics, the original scripts remain available separately.

## Install

Install Python 3.10+ and FFmpeg/FFprobe (with FFmpeg's `ass` filter for captions), then clone this repository. From the repository directory run:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp_server/requirements.txt
.venv/bin/python -m playwright install chromium
(cd graphics && npm install)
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

Call `list_styles` to discover the ten `reel_looks`, their default captions, and the ten `animated_visual_beats`. Pass a look to `render_reel` using `look`; its `style` argument independently overrides the caption preset. Looks apply a grade, framing, graphic accents and short transitions per clip. See [general reels](../workflows/general/README.md#full-reel-looks).

## Animated visual beats

Ask your assistant to add animated scenes at specified times—for example, “Use an orbit scene from 1 to 4 seconds with the title Our idea, then a diagram from 5 to 8 seconds.” The `render_reel` tool accepts `visual_beats`, a list of objects with `kind`, `a`, `b`, `title`, and `subtitle`. Times refer to the final assembled reel. These are graphics composited over the video; they do not cut or transition the underlying clips. They use local temporary files and can take substantially longer to render.

Important overlay content is positioned toward a conservative Instagram-safe area, and the general workflow places SRT captions higher than before. Review the final video: long or multiline text, animated entrances, custom graphics, existing video text and interface variations can still collide with the app's controls. See [Instagram safe areas](../workflows/overlay-themes.md#instagram-safe-areas).
