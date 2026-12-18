# Optional tools and how they relate to this kit

These are the projects from the "Turn Claude into a Video Editor" list. Where the idea was useful, the kit now has its **own**
version (so nothing third-party is bundled and the licence stays MIT). The rest are listed with an install command **for you to
run yourself**, because they are other people's code and several write into `~/.claude/skills`. Read a repo before you run it.
Nothing about voice or transcription is here: the kit uses ElevenLabs Speech to Text.

Licences are what GitHub reported on 26 Nov 2026. Descriptions come from each project's README; I did not run them.

| Tool | What it adds | In this kit | To use the original |
|---|---|---|---|
| **[ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill)** (MIT) | 42 local ffmpeg tools: delivery checks, safe-zone sheets, HTML review page, export to editor timelines, stabilise, denoise, multicam | `qa/check.py` (delivery check + safe-zone sheet), `cut/export_timeline.py` (EDL) | `npx ffmpeg-skill` |
| **[HyperFrames](https://github.com/heygen-com/hyperframes)** (Apache-2.0) | HTML to deterministic video, a studio app, a block catalogue | Same idea as `graphics/` (the page draws every frame from the time alone). Not adopted: moving over would lose the RTL / Sorani work and the transparent-layer composite. Worth reading for ideas | `npx skills add heygen-com/hyperframes` |
| **[Ghost Editor](https://github.com/kurbaitaev/ghost-editor)** (MIT) | The nearest neighbour: raw take to reel, 19 styles, approve-before-render pages, "edit like this reel". Tested in English and Russian | We keep three designs and RTL support. Ideas to borrow: more designs (news captions, whiteboard, telestrator), a reference-reel mode | clone it into `~/.claude/skills/ghost-editor` and follow its `docs/INSTALL.md` |
| **[Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics)** (README says MIT; GitHub shows no licence file) | `motion-broll`: plan B-roll from the transcript, motion blur, compare page. `object-separation`: SAM 2.1 speaker cut-outs. `sound-effects` | Motion blur: `render.py --blur`. Planning from the transcript: `subs/outline.py` + the planning step in `skill/SKILL.md`. Cut-outs: **not added**, see below | `npx skills add Barty-Bart/motion-graphics` |
| **[three.js skills](https://github.com/CloudAI-X/threejs-skills)** (MIT) | Current three.js (r186) knowledge for Claude: geometry, materials, lights, animation, loaders | 3D scenes: `scene3d`, `shape3d`, `solid3d`, `lights3d` in `graphics/lib.js`; `three` is an npm dependency. Install this skill when you build your own scenes | `npx skills add cloudai-x/threejs-skills` |
| **[Motion Skills (iart.ai)](https://github.com/iart-ai/motion-skills)** (MIT) | 56 skills in 19 packs: kinetic type, data viz, lower thirds, b-roll, Manim, WebGL. The README also promotes their paid agent | Not bundled. Good for ideas; install a pack when you want one | `npx skills add iart-ai/<pack>` (for example `b-roll-skills`) |
| **[Claude Shorts](https://github.com/AgriciDaniel/claude-shorts)** (MIT) | Long video to many shorts: scores segments, reframes, Remotion captions. Leans on an NVIDIA GPU | Not needed: the kit takes one raw talking-head take to one reel. Useful only if you start cutting shorts out of long recordings | clone it and run its `setup.sh` / `install.sh` |
| **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** (Unlicense) | Download video from most sites | `tools/fetch_clip.sh` (a thin wrapper) | `brew install yt-dlp` |
| **[Awesome Claude video skills](https://github.com/zhuyansen/awesome-claude-video-skills)** (no licence shown) | A directory of about 180 video-skill repos, with a safety grade for each | A place to look when you want something new. Some entries are graded "CAUTION" | n/a |
| **[MotionClone](https://github.com/LPengYang/MotionClone)** (no licence shown; the list shows it twice, once under each author) | A research project (ICLR 2025): generate new AI video that copies the motion of a reference video | **Not added.** It is a GPU video generator, not an editor, and does not touch your footage | n/a |
| **Object separation** (in motion-graphics, SAM 2.1) | Cut the speaker out so graphics can sit behind them | **Not added on purpose.** The kit's rule is to never cut the speaker out: phone footage frays around hands and hair, and graphics behind the head look cheap. Keep the rule unless you decide otherwise for one video | see above |

If you install any of them, do it in a scratch folder first. They are not needed for anything the kit does.
