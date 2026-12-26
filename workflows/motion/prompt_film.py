"""Simple-prompt entry point for the connected Reel Kit assistant.

The assistant authors the story and source. This module makes a concrete project
and supplies the complete production handoff rather than pretending to be an LLM.
"""
import json
from pathlib import Path
import shlex
import sys
import uuid

HERE = Path(__file__).resolve().parent


def chosen(picks):
    """Validate gallery picks and keep only what the authoring assistant needs."""
    if not picks:
        return []
    sys.path.append(str(HERE / 'gallery'))
    from items import resolve
    return [{key: entry[key] for key in ('id', 'title', 'group', 'how', 'usage', 'source')} for entry in resolve(picks)]


def start(prompt, workspace, *, project=None, language='auto', picks=None):
    from library import brief_packet
    from studio import create_project
    selected = chosen(picks)
    packet = brief_packet(prompt, language)
    workspace = Path(workspace).resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError('Workspace must be a directory.')
    folder = (workspace / (project or ('film-' + uuid.uuid4().hex[:12]))).resolve()
    if folder == workspace or not folder.is_relative_to(workspace):
        raise ValueError('Project must stay inside the workspace.')
    result = create_project(folder, prompt, engine='remotion', language=packet['language'])
    runner = [sys.executable, str(HERE / 'production.py')]
    commands = {
        'setup': runner + ['setup', str(folder)],
        'proof': runner + ['render', str(folder), '--proof'],
        'final': runner + ['render', str(folder)],
    }
    instructions = (
        'Finish the film in this request; project creation is not delivery. '
        'Read DIRECTOR.md, BRAND-DIRECTION.md and LIVING-CINEMA.md; fill brand-plan.json from the actual brief. Choose original subject-specific artwork and transformations for this brand. Reuse construction principles, not coffee models, palette, copy or layout; use the cinematic recipe when relevant. Choose original copy, '
        'style and connected motion from the brief. Author BEATS.md and '
        'include a subject/internal-events/camera/handoff column for each beat. '
        'Make subjects act and change INSIDE the scene; moving its box or camera is not enough. '
        'Use live local canvases with SceneFrame and original evolving artwork such as ActiveScene where appropriate. '
        'Use CinematicSequence for connected shots when appropriate: incoming scenes must keep the same local clock during and after the transition. Review a locked-camera content-motion proof. Preserve detailed constraints and requested review stages. '
        'src/films/main/Film.tsx; export the frame count as duration. '
        'Use ReelText for every joined-script line; keep the whole run intact. '
        'Run setup, render a short proof using --frames around the hardest handoff, '
        'inspect actual frames, then render final. Compose Audio in the film or master '
        'a soundtrack with Cinetic stage.finish; record music terms in CREDITS.md. '
        'Review the decoded final including sound and supply its playable MP4 and editable '
        'source. After actual review and delivery, record status delivered and the final '
        'path in reel-kit-job.json. Do not ask the user for component names, fonts, colors '
        'or routine approvals. '
        'These source-authoring steps need the connected coding assistant’s file/terminal '
        'tools. A data-only MCP client can use preview_motion_film/render_motion_film, '
        'but must not claim it rendered the full Remotion source.'
    )
    if selected:
        instructions += (
            ' The user chose these in the preview gallery (see picks): use every one, keeping its '
            'look and motion while adapting copy, colours and timing to the brief. Read each source '
            'before using it. Atlas pieces import from ../../reel-kit/atlas, signals pieces from ../../reel-kit/signals. Studio, footage, beat, '
            'theme and caption picks belong to their own renderers: apply them there, or recreate '
            'the look in the film and say so.'
        )
    job = {
        'version': 1, 'status': 'needs_authored_film', 'prompt': prompt,
        'language': packet['language'], 'direction': packet['direction'],
        'engine': 'remotion', 'recommended_treatment': packet['recommended_treatment'],
        'instructions': instructions, 'brand_direction':packet['brand_direction'], 'motion_standard':packet['motion_standard'], 'commands': commands,
        'shell_commands': {name: shlex.join(args) for name, args in commands.items()},
        'picks': selected,
    }
    (folder / 'reel-kit-job.json').write_text(json.dumps(job, ensure_ascii=False, indent=2) + '\n')
    return {**result, **job, 'direction_packet': packet}
