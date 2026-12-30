# Local MCP server

Connect Reel Kit to an MCP-compatible assistant using local stdio. For footage, the server offers `inspect_video`, `list_styles`, and `render_reel`. For original motion films it offers `direct_motion_brief`, `motion_library`, `motion_guidance`, `create_motion_project`, `preview_motion_film`, `render_motion_film` and `review_motion_film`. These expose the bundled Studio tools and searchable 192-entry Remotion library. The assistant interprets a brief, chooses the treatment and authors scenes; the server renders concrete data plans locally. Full Remotion/custom-source films use a coding agent with terminal access. It does not contain a language model, transcribe audio or automatically choose footage cuts. For word-timed talking-head graphics, the original scripts remain available separately.

## Install

Install Python 3.10+ and FFmpeg/FFprobe (with FFmpeg's `ass` filter for captions), then clone this repository. From the repository directory run:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r mcp_server/requirements.txt
.venv/bin/python -m playwright install chromium
(cd graphics && npm install)
```

For prompt-directed motion films, also install the optional motion renderer into
the same environment that runs this server:

```sh
.venv/bin/python -m pip install -r workflows/motion/requirements.txt
```

Restart the server after installing. Skia requires a supported Python/platform
wheel (the motion integration was tested with Python 3.14). See the
[motion workflow](../workflows/motion/README.md) for editable scene plans,
custom source, the complete library and tested Kurdish/English text paths.

Start a simple-prompt task with `start_motion_film(prompt)`. It chooses language
and motion direction, creates a full-library project and returns the complete
author/proof/sound/render/review handoff. The assistant must finish those steps
and deliver the MP4, rather than stopping at project creation. The `make_video`
MCP prompt offers the same workflow in clients with prompt-template support.
After updating this server, restart its MCP connection to load the new tools.

The returned commands use `workflows/motion/production.py`: setup installs the
project dependencies and matching headless browser; rendering type-checks,
renders one film at a time, masters composed audio and checks the decoded movie.
Full source is authored and executed with the coding assistant's own file and
terminal tools. The data-only endpoint remains separate from source execution.

Use `direct_motion_brief` for direction without creating a project. Search `motion_library`
by the job (for example light, reveal, camera or product UI), rather than asking
the user for effect names. Use `motion_guidance(topic="kurdish")` for joined
scripts, and `create_motion_project(engine="remotion", language="ckb")` for
the full React library and the safe browser text adapter. Remotion dependencies
are installed once in the generated project; project creation itself is offline.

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

## Browse styles and pick them

`browse_styles(query, group, limit)` searches the [style gallery](../docs/gallery/CATALOG.md):
animations, transitions, text styles, design layouts, footage looks, visual beats,
overlay themes and caption styles. Each result has an id, what it does, how it
works, what it is built with and the absolute path of its preview clip when one
exists, so the assistant can show it. Leave the arguments empty to see the groups.
Pass chosen ids as `start_motion_film(prompt, picks=[...])`.

## Privacy

The server itself runs on your computer, communicates with the assistant via stdio, and does not upload media. FFmpeg and FFprobe are restricted to local file and pipe protocols. Files and rendered outputs remain on the local machine. Temporary processing files are created locally and removed after rendering.

The assistant receives tool results such as file names and video metadata, and the conversation may be sent to its AI provider depending on the app and its settings. This server cannot control what the assistant or other tools share. Workspace path checks are a guardrail, not an operating-system sandbox: run it only with media you trust and use your operating system's permissions if stronger isolation is needed.

Rendering can take time and uses temporary disk space. Captions are supplied by you as SRT timed against the final sequence; the 12 styles are caption looks, not complete editing templates, and `karaoke` does not animate individual words. See [general reels](../workflows/general/README.md) for details.

Call `list_styles` to discover the ten `reel_looks`, their default captions, and the ten `animated_visual_beats`. Pass a look to `render_reel` using `look`; its `style` argument independently overrides the caption preset. Looks apply a grade, framing, graphic accents and short transitions per clip. See [general reels](../workflows/general/README.md#full-reel-looks).

## Animated visual beats

Ask your assistant to add animated scenes at specified times—for example, “Use an orbit scene from 1 to 4 seconds with the title Our idea, then a diagram from 5 to 8 seconds.” The `render_reel` tool accepts `visual_beats`, a list of objects with `kind`, `a`, `b`, `title`, and `subtitle`. Times refer to the final assembled reel. These are graphics composited over the video; they do not cut or transition the underlying clips. They use local temporary files and can take substantially longer to render.

Important overlay content is positioned toward a conservative Instagram-safe area, and the general workflow places SRT captions higher than before. Review the final video: long or multiline text, animated entrances, custom graphics, existing video text and interface variations can still collide with the app's controls. See [Instagram safe areas](../workflows/overlay-themes.md#instagram-safe-areas).

Prompt-driven films now include the Film Foundry living-cinema standard and
stable local shot clocks. Describe the subject in English or Kurdish; the
connected coding assistant chooses cinematic handoffs, authors internal subject
actions, renders and reviews the result. Explicit other styles still take
precedence. Restart an already-running MCP server once after updating this
checkout so Python imports and tool descriptions refresh. CLI make and direct
workspace instructions read the updated files immediately.

Brand descriptions now include an assistant-authored identity/subject/transformation
plan and renderer selection, with fresh 3D geometry bounds via MorphSurface.
Different brands receive original artwork and action; the coffee promo is a
construction reference. Restart an already-running server after this update to
refresh imported Python tools; the CLI/workspace reads the new files immediately.
