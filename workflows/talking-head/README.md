# Talking-head workflow

Use this workflow when the primary footage is a person speaking to camera. The existing tools remain in their original shared locations so existing projects and scripts continue to work:

1. Use `cut/` to detect pauses, select takes and create a clean cut.
2. Transcribe the clean audio and use `subs/` for word-timed caption chunks.
3. Use `graphics/` for animated captions, titles and motion graphics; use `compose/` to overlay them.
4. Polish the audio with `sound/` and check the result with `qa/`.

See [the full workflow](../../docs/talking-head-reference.md#the-full-workflow) for commands. For footage assembled from multiple clips, see [general reels](../general/README.md). The general workflow's twelve SRT caption presets can also be used for talking-head footage.
