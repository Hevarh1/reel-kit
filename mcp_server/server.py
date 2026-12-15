#!/usr/bin/env python3
"""Local stdio MCP interface for Reel Kit. Configure REEL_KIT_WORKSPACE first."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Literal

from animated import render_animated

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
workspace_setting = os.environ.get('REEL_KIT_WORKSPACE')
if not workspace_setting:
    raise SystemExit('Set REEL_KIT_WORKSPACE to the local folder containing your media.')
WORKSPACE = Path(workspace_setting).expanduser().resolve(strict=True)
if not WORKSPACE.is_dir():
    raise SystemExit('REEL_KIT_WORKSPACE must be an existing directory.')

sys.path.insert(0, str(ROOT / 'workflows' / 'general'))
from render import STYLES, LOOKS  # noqa: E402

mcp = FastMCP('Reel Kit')
VIDEO_EXTENSIONS = {'.mp4', '.mov', '.m4v', '.mkv', '.webm', '.avi'}
VISUAL_BEATS = ['kinetic','orbit','diagram','editorial','broadcast','scrapbook','terminal','comic','spotlight','stack']
AUDIO_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg', '.opus'}


def local_path(value: str, *, must_exist: bool = True, extensions: set[str] | None = None) -> Path:
    """Resolve a path inside the configured workspace, including through symlinks."""
    if not value or '\x00' in value:
        raise ValueError('A local file path is required.')
    raw = Path(value).expanduser()
    path = (raw if raw.is_absolute() else WORKSPACE / raw).resolve(strict=must_exist)
    if not path.is_relative_to(WORKSPACE) or path == WORKSPACE:
        raise ValueError('Paths must be inside REEL_KIT_WORKSPACE.')
    if extensions is not None and path.suffix.lower() not in extensions:
        raise ValueError('Unsupported file extension: ' + path.suffix)
    if must_exist and not path.is_file():
        raise ValueError('Path must be a regular file.')
    return path


class Clip(BaseModel):
    path: str = Field(description='Video path relative to the configured workspace')
    start: float = Field(default=0, ge=0, description='Start time in seconds')
    end: float | None = Field(default=None, gt=0, description='End time in seconds; omit for the full remaining clip')
    fit: Literal['cover', 'contain'] = 'cover'


class VisualBeat(BaseModel):
    kind: Literal['kinetic','orbit','diagram','editorial','broadcast','scrapbook','terminal','comic','spotlight','stack']
    a: float = Field(ge=0, description='Start time in seconds on the finished reel')
    b: float = Field(gt=0, description='End time in seconds on the finished reel')
    title: str = Field(default='', max_length=100)
    subtitle: str = Field(default='', max_length=160)


@mcp.tool()
def list_styles() -> dict:
    """List available caption styles and explain their limitations."""
    return {'reel_looks': LOOKS, 'caption_styles': list(STYLES), 'animated_visual_beats': VISUAL_BEATS, 'instagram_safe_zone': {'canvas': '1080x1920', 'text_area': 'x=100..840, y=270..1248', 'note': 'Conservative approximation; platform UI varies. Check long text and the final video.'}, 'note': 'Reel looks apply video treatments and a default caption style; captions are SRT, not word-timed animations.'}


@mcp.tool()
def inspect_video(path: str) -> dict:
    """Inspect a local video in the workspace; returns duration, dimensions, frame rate and audio presence."""
    video = local_path(path, extensions=VIDEO_EXTENSIONS)
    result = subprocess.run(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-show_streams', '-show_format', '-of', 'json', str(video)], capture_output=True, text=True, check=True, timeout=60)
    info = json.loads(result.stdout)
    streams = info.get('streams', [])
    video_stream = next((s for s in streams if s.get('codec_type') == 'video'), None)
    if video_stream is None:
        raise ValueError('The file has no video stream.')
    return {'path': str(video.relative_to(WORKSPACE)), 'duration_seconds': float(info['format']['duration']), 'width': video_stream.get('width'), 'height': video_stream.get('height'), 'frame_rate': video_stream.get('avg_frame_rate'), 'has_audio': any(s.get('codec_type') == 'audio' for s in streams)}


@mcp.tool()
def render_reel(clips: list[Clip], output: str, captions: str | None = None,
                style: str | None = None, music: str | None = None,
                music_volume: float = 0.2, fps: int = 30, look: str | None = None,
                visual_beats: list[VisualBeat] | None = None) -> dict:
    """Render a reel locally. visual_beats are timed scenes in seconds on the final sequence; keep titles short and review Instagram safe areas. Captions are an existing SRT. Never overwrites output."""
    if visual_beats:
        for beat in visual_beats:
            if not math.isfinite(beat.a) or not math.isfinite(beat.b) or beat.b <= beat.a:
                raise ValueError('Visual beat times must be finite and end after start.')
    if not clips:
        raise ValueError('Provide at least one clip.')
    if style is not None and style not in STYLES:
        raise ValueError('Unknown caption style; call list_styles.')
    if look is not None and look not in LOOKS:
        raise ValueError('Unknown reel look; call list_styles.')
    if not 1 <= fps <= 60 or not 0 <= music_volume <= 2:
        raise ValueError('fps must be 1–60 and music_volume must be 0–2.')
    target = local_path(output, must_exist=False, extensions={'.mp4'})
    if target.exists():
        raise ValueError('Output already exists; choose a new filename.')
    if not target.parent.is_dir():
        raise ValueError('The output directory must already exist.')
    entries = []
    for clip in clips:
        source = local_path(clip.path, extensions=VIDEO_EXTENSIONS)
        if clip.end is not None and clip.end <= clip.start:
            raise ValueError('Clip end must be greater than start.')
        entry = {'src': str(source), 'start': clip.start, 'fit': clip.fit}
        if clip.end is not None:
            entry['end'] = clip.end
        entries.append(entry)
    data = {'clips': entries, 'fps': fps}
    if style is not None:
        data['style'] = style
    if look is not None:
        data['look'] = look
    if captions:
        data['captions'] = str(local_path(captions, extensions={'.srt'}))
    if music:
        data['music'] = {'src': str(local_path(music, extensions=AUDIO_EXTENSIONS)), 'volume': music_volume}
    # Manifest contains only validated local paths. It is removed even if rendering fails.
    with tempfile.TemporaryDirectory(prefix='reel-mcp-') as directory:
        manifest = Path(directory) / 'edit.json'
        manifest.write_text(json.dumps(data), encoding='utf-8')
        intermediate = Path(directory) / 'base.mp4' if visual_beats else target
        result = subprocess.run([sys.executable, str(ROOT / 'workflows/general/render.py'), str(manifest), '--out', str(intermediate)], capture_output=True, text=True, timeout=3600)
        if result.returncode:
            raise RuntimeError('Render failed: ' + (result.stderr or result.stdout)[-3000:])
        if visual_beats:
            render_animated(sys.executable, intermediate, target, [beat.model_dump() for beat in visual_beats], fps, Path(directory))
    return {'output': str(target.relative_to(WORKSPACE)), 'message': 'Rendered locally.', 'captions': bool(captions), 'style': style or (LOOKS[look]['caption'] if look else 'clean'), 'look': look, 'animated_visual_beats': len(visual_beats or [])}


if __name__ == '__main__':
    mcp.run(transport='stdio')
