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

from mcp.server.fastmcp import FastMCP, Image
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
sys.path.insert(0, str(ROOT / 'workflows' / 'motion'))
import studio as motion_studio  # noqa: E402
from library import entries as motion_entries  # noqa: E402
sys.path.append(str(ROOT / 'workflows' / 'motion' / 'gallery'))

mcp = FastMCP('Reel Kit', instructions=(
    'For a request to make a video from a simple English or Kurdish prompt, use '
    'start_motion_film. The connected assistant chooses the script, style, fonts, '
    'camera, transitions and sound, then authors, proofs, renders and reviews the '
    'film without routine stage approvals. Plan real subject action inside scenes, '
    'use BRAND-DIRECTION.md to author subject-specific brand art and transformations, '
    'LIVING-CINEMA.md and stable local clocks through cinematic handoffs, '
    'and honor explicit style requests. Creating a project is not delivery. '
    'Full-library source production uses the coding assistant’s file/terminal '
    'tools and the supplied production commands. Data-only clients use the '
    'separate plan renderer and must not claim full source rendering.'
))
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
def start_motion_film(prompt: str, project: str | None = None,
                      language: Literal['auto','en','ckb','ar','fa','ku'] = 'auto',
                      picks: list[str] | None = None) -> dict:
    """Start making a finished original video from one simple Kurdish or English prompt. Use this first for prompt-to-video requests; no footage or technical choices required. Auto-selects output-language typography and motion direction, creates the full Cinetic project, and returns the complete author/proof/render/review handoff. The connected coding assistant must execute those steps and deliver the MP4, not stop at this packet. Does not itself call a language model or execute film source. picks are optional ids chosen from browse_styles or the preview gallery."""
    from prompt_film import start
    if project is not None:
        local_path(project,must_exist=False)
    return start(prompt,WORKSPACE,project=project,language=language,picks=picks)


@mcp.tool()
def browse_styles(query: str = '', group: str | None = None, limit: int = 30) -> dict:
    """Browse every animation, text style, transition, design style and footage look, each with what it does, how, its tech and a preview clip path. Show the user the previews (or docs/gallery/index.html) so they can choose, then pass the ids as picks to start_motion_film. Groups are listed in the result."""
    from items import browse
    result = browse(query, group, limit)
    for match in result['matches']:
        if match['preview']:
            match['preview'] = str(ROOT / match['preview'])
    result['gallery'] = str(ROOT / result['gallery'])
    return result


@mcp.prompt()
def make_video(prompt: str) -> str:
    """Make an original Reel Kit video from an English or Kurdish description, with live scene action and cinematic handoffs unless another style is requested."""
    return ('Use Reel Kit start_motion_film with the following prompt. Complete the '
            'returned authoring, proof, sound, render and decoded review steps in '
            'this request. Choose the creative details yourself and deliver a '
            'playable MP4 with editable source and credits. Prompt: ' + prompt)


@mcp.tool()
def list_styles() -> dict:
    """List available caption styles and explain their limitations."""
    return {'reel_looks': LOOKS, 'caption_styles': list(STYLES), 'animated_visual_beats': VISUAL_BEATS, 'motion_studio': {'tools': ['start_motion_film','direct_motion_brief','motion_library','motion_guidance','create_motion_project','preview_motion_film','render_motion_film','review_motion_film','review_content_motion'], 'scenes': ['canvas','jump'], 'transitions': list(motion_studio.TRANSITIONS), 'library_entries': sum(e['engine'] == 'remotion' for e in motion_entries()), 'engines': ['studio','remotion'], 'languages': ['en','ckb'], 'note': 'Create original films without footage. The assistant authors scenes from the prompt; call motion_guidance first.'}, 'instagram_safe_zone': {'canvas': '1080x1920', 'text_area': 'x=100..840, y=270..1248', 'note': 'Conservative approximation; platform UI varies. Check long text and the final video.'}, 'note': 'Reel looks apply video treatments and a default caption style; captions are SRT, not word-timed animations.'}


@mcp.tool()
def motion_guidance(topic: Literal['overview','direction','effects','type','tools','library','designs','camera','sound','kurdish','rendering'] = 'overview') -> dict:
    """Read built-in Cinetic Studio guidance before turning a prompt into an original film. The assistant directs and authors scenes; no local LLM or remote media upload is involved."""
    result=motion_studio.guidance(topic)
    result['reel_kit_workflow']=(ROOT/'skill/motion.md').read_text()
    result['plan_format']=(ROOT/'workflows/motion/README.md').read_text()
    return result


@mcp.tool()
def motion_library(query: str = '', category: str | None = None, language: str = 'auto', limit: int = 12) -> dict:
    """Find motion building blocks by what the brief needs: typography, transitions, camera, UI, objects, backgrounds, designs or Studio effects. Includes joined-script cautions. The assistant chooses and adapts them; Remotion pieces require a Remotion project."""
    from library import search
    return search(query,category,language,limit)


@mcp.tool()
def review_content_motion(path: str, regions: list[dict]) -> dict:
    """Check pixel evolution INSIDE fixed scene regions of a locked-camera proof. The assistant supplies normalized x/y/width/height and a name for each region; the user need not name coordinates. Helps catch static content inside moving boxes. Requires a fixed camera/frame: it does not track or subtract camera motion, and cannot judge narrative quality. Inspect actual subject/state changes too."""
    from content_motion import inspect
    return inspect(local_path(path,extensions=VIDEO_EXTENSIONS),regions)


@mcp.tool()
def direct_motion_brief(brief: str, language: Literal['auto','en','ckb','ar','fa','ku'] = 'auto', treatment: str = 'auto') -> dict:
    """Turn a simple brief into a production packet: language/font defaults, treatment choices, relevant library candidates and the creative steps the assistant must perform. This is direction guidance, not an automatic language-model generator."""
    from library import brief_packet
    return brief_packet(brief,language,treatment)


@mcp.tool()
def create_motion_project(project: str, brief: str, starter: Literal['original','jump'] = 'original',
                          format: Literal['portrait','landscape'] = 'portrait',
                          ink: Literal['Cobalt','Coral','Lagoon'] = 'Cobalt',
                          language: Literal['auto','en','ckb','ar','fa','ku'] = 'auto',
                          engine: Literal['studio','remotion'] = 'studio') -> dict:
    """Create a new editable film project inside the workspace. Original projects preserve the brief and await scenes authored by the assistant. Jump is the real upstream five-second ink reference, with fixed outlined text."""
    folder=local_path(project,must_exist=False)
    if not folder.parent.is_dir():raise ValueError('Project parent directory must already exist.')
    width,height=(1080,1920) if format=='portrait' else (1920,1080)
    result=motion_studio.create_project(folder,brief,starter=starter,width=width,height=height,ink=ink,language=language,engine=engine)
    result['project']=str(folder.relative_to(WORKSPACE))
    if engine=='studio':result['plan']=str((folder/'plan.json').relative_to(WORKSPACE))
    return result


@mcp.tool()
def preview_motion_film(plan: dict, output: str, times: list[float]) -> Image:
    """Render 1–16 concrete frames of the assistant-authored motion plan and return the PNG sheet for visual review. output is a fresh PNG inside the workspace. Read motion_guidance for the plan schema. Requires motion dependencies."""
    target=local_path(output,must_exist=False,extensions={'.png'})
    motion_studio.preview(plan,target,WORKSPACE,times)
    return Image(path=str(target))


@mcp.tool()
def render_motion_film(plan: dict, output: str) -> dict:
    """Render an original film from an assistant-authored data plan, without source-code execution. Supports vector layers, animated text/images, native Jump, Cinetic transitions, local music and contact effects. Saves the source plan alongside the fresh MP4; never overwrites. Read motion_guidance first."""
    target=local_path(output,must_exist=False,extensions={'.mp4'})
    motion_studio.check_output(target,WORKSPACE,'.mp4')
    motion_studio.validate(plan,WORKSPACE)
    source=target.with_suffix('.motion.json')
    # Validate companion paths as carefully as the movie destination, including symlinks.
    local_path(str(source),must_exist=False,extensions={'.json'})
    encoded=json.dumps(plan,ensure_ascii=False,indent=2)+'\n'
    if source.exists():
        if source.read_text(encoding='utf-8')!=encoded:
            raise FileExistsError('A different source plan already exists; choose a fresh output filename.')
    else:
        with source.open('x',encoding='utf-8') as file:file.write(encoded)
    result=motion_studio.render(plan,target,WORKSPACE)
    result['output']=str(target.relative_to(WORKSPACE));result['source_plan']=str(source.relative_to(WORKSPACE))
    result['asset_base']=str(WORKSPACE)
    return result


@mcp.tool()
def review_motion_film(path: str, report_folder: str, silent: bool = False) -> dict:
    """Check the encoded motion film with Cinetic Studio: timestamps, frames, color tags, audio loudness and true peak. Writes sheets and an HTML review into a fresh workspace folder. Set silent for an intentionally silent film; playback and listening still need human/agent review."""
    movie=local_path(path,extensions={'.mp4','.mov','.m4v'})
    folder=local_path(report_folder,must_exist=False)
    result=motion_studio.review(movie,folder,WORKSPACE,silent)
    result['report_folder']=str(folder.relative_to(WORKSPACE))
    return result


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
