#!/usr/bin/env python3
"""Reel Kit motion studio. The coding assistant directs; Cinetic renders."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from studio import create_project, preview, render, guidance, SCRIPTS,TOPICS,EXTRA_TOPICS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    make=sub.add_parser('make',help='Start a complete simple-prompt film job for the connected coding assistant')
    make.add_argument('prompt');make.add_argument('--workspace',type=Path,required=True)
    make.add_argument('--project');make.add_argument('--language',default='auto')
    make.add_argument('--pick',action='append',default=[],help='Gallery id to use (repeatable)')
    browse=sub.add_parser('browse',help='Search every animation and style that has a preview')
    browse.add_argument('query',nargs='?',default='');browse.add_argument('--group');browse.add_argument('--limit',type=int,default=30)
    new=sub.add_parser('new',help='Create an editable project from a brief')
    new.add_argument('project',type=Path);new.add_argument('--brief',required=True)
    new.add_argument('--starter',choices=['original','jump'],default='original')
    new.add_argument('--format',choices=['portrait','landscape'],default='portrait')
    new.add_argument('--ink',choices=['Cobalt','Coral','Lagoon'],default='Cobalt')
    new.add_argument('--engine',choices=['studio','remotion'],default='studio')
    new.add_argument('--language',choices=['auto','ckb','en','ar','fa','ku'],default='auto')
    for name in ('render','preview'):
        p=sub.add_parser(name);p.add_argument('plan',type=Path);p.add_argument('--out',required=True,type=Path)
        p.add_argument('--workspace',type=Path,help='Asset/output base for a plan saved by MCP (defaults to the plan directory)')
        if name=='preview':p.add_argument('--at',type=float,nargs='+',required=True)
    guide=sub.add_parser('guide');guide.add_argument('topic',choices=list(TOPICS)+list(EXTRA_TOPICS),default='overview',nargs='?')
    library=sub.add_parser('library');library.add_argument('query',nargs='?',default='');library.add_argument('--category');library.add_argument('--language',default='auto');library.add_argument('--limit',type=int,default=12)
    direct=sub.add_parser('brief');direct.add_argument('text');direct.add_argument('--language',default='auto');direct.add_argument('--treatment',default='auto')
    check=sub.add_parser('check');check.add_argument('movie',type=Path);check.add_argument('--silent',action='store_true')
    args=parser.parse_args()
    if args.command=='make':
        from prompt_film import start
        result=start(args.prompt,args.workspace,project=args.project,language=args.language,picks=args.pick)
    elif args.command=='browse':
        sys.path.append(str(Path(__file__).resolve().parent/'gallery'))
        from items import browse
        result=browse(args.query,args.group,args.limit)
    elif args.command=='new':
        size=(1080,1920) if args.format=='portrait' else (1920,1080)
        result=create_project(args.project.resolve(),args.brief,starter=args.starter,width=size[0],height=size[1],ink=args.ink,language=args.language,engine=args.engine)
    elif args.command=='guide':result=guidance(args.topic)
    elif args.command=='library':
        from library import search
        result=search(args.query,args.category,args.language,args.limit)
    elif args.command=='brief':
        from library import brief_packet
        result=brief_packet(args.text,args.language,args.treatment)
    elif args.command=='check':
        command=[sys.executable,str(SCRIPTS/'review.py'),str(args.movie.resolve()),'--out',str(args.movie.resolve().parent/(args.movie.stem+'-review')),'--html']
        if args.silent:command.append('--silent')
        return subprocess.call(command)
    else:
        path=args.plan.resolve(strict=True);workspace=args.workspace.resolve(strict=True) if args.workspace else path.parent
        plan=json.loads(path.read_text())
        # Output paths are relative to the plan's project directory.
        target=args.out if args.out.is_absolute() else workspace/args.out
        result=preview(plan,target,workspace,args.at) if args.command=='preview' else render(plan,target,workspace)
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0


if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError,RuntimeError,ImportError,subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
