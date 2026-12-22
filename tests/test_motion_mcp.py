"""Exercise the actual stdio MCP protocol rather than only calling Python wrappers."""
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT=Path(__file__).resolve().parents[1]


class MotionMCPTest(unittest.TestCase):
    def test_tools_project_preview_render_and_path_boundary(self):
        async def exercise(workspace):
            params=StdioServerParameters(command=sys.executable,args=[str(ROOT/'mcp_server/server.py')],
                                         env={**os.environ,'REEL_KIT_WORKSPACE':str(workspace)})
            async with stdio_client(params) as (read,write):
                async with ClientSession(read,write) as session:
                    await session.initialize()
                    tools={t.name for t in (await session.list_tools()).tools}
                    self.assertTrue({'render_reel','create_motion_project','motion_guidance','preview_motion_film','render_motion_film'}<=tools)
                    self.assertTrue({'motion_library','direct_motion_brief'}<=tools)
                    self.assertIn('start_motion_film',tools)
                    self.assertIn('review_content_motion',tools)
                    self.assertIn('make_video',{p.name for p in (await session.list_prompts()).prompts})
                    result=await session.call_tool('browse_styles',{'query':'seat counter','limit':3})
                    self.assertFalse(result.isError)
                    self.assertIn('SeatSweep',result.content[0].text)
                    prompt=await session.get_prompt('make_video',{'prompt':'A cinematic promo in Kurdish'})
                    self.assertIn('A cinematic promo in Kurdish',prompt.messages[0].content.text)
                    result=await session.call_tool('start_motion_film',{'prompt':'A cinematic promo in Kurdish','project':'prompt-film'})
                    self.assertFalse(result.isError)
                    job=json.loads((workspace/'prompt-film/reel-kit-job.json').read_text())
                    self.assertEqual(job['language'],'ckb')
                    self.assertEqual(job['recommended_treatment'],'cinematic')
                    self.assertEqual(job['brand_direction']['plan_file'],'brand-plan.json')
                    self.assertTrue((workspace/'prompt-film/BRAND-DIRECTION.md').is_file())
                    self.assertTrue((workspace/'prompt-film/src/reel-kit/MorphSurface.ts').is_file())
                    self.assertTrue((workspace/'prompt-film/src/reel-kit/CinematicWorld.tsx').is_file())
                    result=await session.call_tool('motion_guidance',{'topic':'overview'})
                    self.assertFalse(result.isError)
                    result=await session.call_tool('motion_library',{'query':'ink transformation','language':'ckb'})
                    self.assertFalse(result.isError)
                    result=await session.call_tool('direct_motion_brief',{'brief':'بیرۆکەکانم بکە بە ڤیدیۆ','language':'ckb'})
                    self.assertFalse(result.isError)
                    result=await session.call_tool('create_motion_project',{'project':'my-film','brief':'An idea gains momentum'})
                    self.assertFalse(result.isError)
                    self.assertTrue((workspace/'my-film/brief.md').exists())
                    p={'version':1,'width':240,'height':240,'fps':12,'scenes':[{'duration':.5,'elements':[{'type':'text','text':'Move','x':120,'y':120,'size':44}]}]}
                    result=await session.call_tool('preview_motion_film',{'plan':p,'output':'my-film/exports/proof.png','times':[.2]})
                    self.assertFalse(result.isError);self.assertTrue(any(c.type=='image' for c in result.content))
                    # A failed prior render may have saved its source plan already.
                    (workspace/'my-film/exports/film.motion.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
                    result=await session.call_tool('render_motion_film',{'plan':p,'output':'my-film/exports/film.mp4'})
                    self.assertFalse(result.isError)
                    self.assertTrue((workspace/'my-film/exports/film.mp4').exists())
                    self.assertEqual(json.loads((workspace/'my-film/exports/film.motion.json').read_text()),p)
                    result=await session.call_tool('review_motion_film',{'path':'my-film/exports/film.mp4','report_folder':'my-film/exports/review','silent':True})
                    self.assertFalse(result.isError)
                    report=json.loads((workspace/'my-film/exports/review/report.json').read_text())
                    self.assertEqual(report['errors'],[])
                    result=await session.call_tool('review_content_motion',{'path':'my-film/exports/film.mp4','regions':[{'name':'fixed interior','x':.1,'y':.1,'width':.8,'height':.8}]})
                    self.assertFalse(result.isError)
                    measured=json.loads(result.content[0].text)
                    self.assertFalse(measured['regions'][0]['motion_observed'])
                    result=await session.call_tool('create_motion_project',{'project':'../escape','brief':'No escape'})
                    self.assertTrue(result.isError)
                    result=await session.call_tool('start_motion_film',{'project':'../escape','prompt':'No escape'})
                    self.assertTrue(result.isError)
        with tempfile.TemporaryDirectory() as folder:asyncio.run(exercise(Path(folder)))


if __name__=='__main__':unittest.main()
