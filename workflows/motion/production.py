#!/usr/bin/env python3
"""Local production runner for assistant-authored Remotion films.

Run from a coding assistant or terminal: source is executable project code.
MCP's data renderer deliberately does not call this module.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent


def run(command, project):
    subprocess.run(command, cwd=project, check=True)


def manifest(project):
    project = Path(project).resolve(strict=True)
    meta = json.loads((project / 'reel-kit-project.json').read_text())
    if meta.get('engine') != 'remotion' or meta.get('version') != 1:
        raise ValueError('Use a Reel Kit Remotion project.')
    return project, meta


def cli(project):
    path = project / 'node_modules/@remotion/cli/remotion-cli.js'
    if not path.is_file():
        raise ValueError('Run production.py setup PROJECT first.')
    return ['node', str(path)]


def setup(project):
    project, _ = manifest(project)
    if not (project / 'node_modules/@remotion/cli/remotion-cli.js').is_file():
        run(['npm', 'install', '--ignore-scripts', '--no-audit', '--no-fund'], project)
    # Use the browser matched to Remotion, never an arbitrary system Chrome.
    run(cli(project) + ['browser', 'ensure'], project)


def render(project, *, proof=False, frames=None):
    project, meta = manifest(project)
    source = project / 'src/films/main/Film.tsx'
    if hashlib.sha256(source.read_bytes()).hexdigest() == meta['starter_sha256']:
        raise ValueError('The brief has not been authored yet. Write the original Film.tsx and BEATS.md first.')
    if frames and not proof:
        raise ValueError('--frames is only for a proof; delivery must include the whole film.')
    if frames:
        import re
        if not re.fullmatch(r'\d+-\d+', frames) or int(frames.split('-')[0]) > int(frames.split('-')[1]):
            raise ValueError('Use an inclusive frame range such as 230-280.')
    output = project / 'exports' / (('proof-' if proof else 'film-') + uuid.uuid4().hex[:12] + '.mp4')
    output.parent.mkdir(exist_ok=True)
    run(['npm', 'run', 'check'], project)
    command = cli(project) + ['render', 'src/index.ts', 'main', str(output),
                              '--concurrency=1', '--gl=angle', '--log=error']
    if proof:
        command += ['--scale=0.5']
    if frames:
        command += ['--frames=' + frames]
        first, last = map(int, frames.split('-'))
        if last - first + 1 < 60:
            # Sub-second motion samples are too short for gated loudness
            # measurement. Review them as visual proofs; score the full film.
            command += ['--muted']
    run(command, project)
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(output)]))
    audio = any(s.get('codec_type') == 'audio' for s in info['streams'])
    if audio:
        # Master the actual composed soundtrack, retaining the picture unchanged.
        from studio import load_engine
        load_engine()
        import stage
        video = next(s for s in info['streams'] if s.get('codec_type') == 'video')
        seconds = int(video['nb_frames']) / 60
        mastered = output.with_stem(output.stem + '-master')
        stage.finish(output, mastered, seconds, 60, (str(output), 0), fade=0,
                     lufs=-14.5, log=mastered.with_suffix('.sound.json'))
        output = mastered
    report = output.parent / (output.stem + '-review')
    from studio import SCRIPTS
    review = [sys.executable, str(SCRIPTS / 'review.py'), str(output), '--out', str(report),
              '--fps', '60', '--web', '--max-peak', '-1', '--html']
    if not proof:
        review += ['--size', f"{meta['width']}x{meta['height']}"]
    if not audio:
        review += ['--silent']
    run(review, project)
    review_data = json.loads((report / 'report.json').read_text())
    result = {'output': str(output), 'review': str(report / 'index.html'),
              'report': str(report / 'report.json'), 'has_audio': audio,
              'status': 'proof_needs_visual_review' if proof else 'needs_visual_and_sound_review',
              'source': str(source), 'errors': review_data['errors']}
    if not audio:
        result['next'] = ('Visual proof only. Review the complete film with sound before delivery.' if proof else
                          'Picture is silent. Add the score/sound and review the mastered MP4 before delivery, unless silence was requested.')
    (output.with_suffix('.production.json')).write_text(json.dumps(result, indent=2) + '\n')
    job_path = project / 'reel-kit-job.json'
    if job_path.is_file():
        job = json.loads(job_path.read_text())
        job['status'] = result['status']
        job['latest_proof' if proof else 'latest_render'] = result
        job_path.write_text(json.dumps(job, ensure_ascii=False, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    subs.add_parser('setup').add_argument('project', type=Path)
    r = subs.add_parser('render'); r.add_argument('project', type=Path)
    r.add_argument('--proof', action='store_true'); r.add_argument('--frames')
    args = parser.parse_args()
    if args.command == 'setup':
        setup(args.project)
    else:
        print(json.dumps(render(args.project, proof=args.proof, frames=args.frames), indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
