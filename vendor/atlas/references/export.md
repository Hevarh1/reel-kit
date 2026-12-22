# Export the film

Use Python 3.9 or newer. Replace python3 with python where appropriate. From the extracted skill folder, run the following in a writable copy.

```sh
python3 scripts/build.py --out film.html
```

For a custom brief add `--brief changes.json`. Only changed keys are needed. Open film.html in a WebGL2 browser and press Play. No server, API keys or packages are needed to build the HTML. For a phone or a browser without graphics support, use a rendered MP4.

For MP4 use Node 22.13+ with npm, desktop Chrome or Chromium with WebGL2, and FFmpeg with libx264 and AAC. If package installation is permitted, install the renderer dependency in this copy. Set CHROME_PATH and FFMPEG_PATH in the environment if discovery fails. Use a new output filename each time.

```sh
npm install --no-save --no-package-lock puppeteer-core@26.1.0
node scripts/render.mjs film.html proof.mp4 640 24 1
node scripts/render.mjs film.html final.mp4 1920 60 5
```

Arguments after the two filenames are width, frame rate and temporal samples per frame. The master setting is 3840 60 6. All renders are 16 by 9. Use the proof first. An MP4 at 60 fps should contain 750 frames and 12.5 seconds of stereo audio. Use the same project copy for build and export because the encoder reads assets/mix.wav.

The prerecorded mix is included. To regenerate it after editing score.py, run that script from the copied assets directory with Python, NumPy and SciPy. It writes mix.wav in the current directory. Rebuild the HTML afterwards.

Atlas created the animation and original score. Afterhours is an invented event. The Stripe wordmark belongs to Stripe and is included for the illustrative concept. Use your own approved identity for other promotions. Three.js r187 is bundled under MIT and Inter under SIL OFL. Keep the two license files with redistributed project assets.