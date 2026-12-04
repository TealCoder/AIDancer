# Minecraft dance demo

The demo uses the 10 songs, 11 PNG backgrounds, and 11 skins from the Flask picker. Blender animates each skin and dance once. FFmpeg composites the animation over each background and adds the matching song. New videos use the scene's native 540 × 960 resolution at 30 fps, capped at 30 seconds. The eight saved videos keep their original settings.

From the repository root in PowerShell, using the local Python environment:

```powershell
.venv/Scripts/python.exe demo/build.py build
.venv/Scripts/python.exe -m http.server 8000 --bind 127.0.0.1 --directory demo/dist
```

Open `http://127.0.0.1:8000`. The default selection plays a saved clip, and the picker reports combinations that are still rendering. Reload to see new videos.

## Render and validate

The batch uses Blender 4.0 from its default Windows install path, or `blender` on `PATH`. Supply `--blender` to select a different executable. FFmpeg can come from `PATH`, the Python `imageio-ffmpeg` package, or an executable path passed with `--ffmpeg`.

```powershell
.venv/Scripts/python.exe demo/build.py render
.venv/Scripts/python.exe demo/build.py verify
```

`render` skips previously produced videos and can be restarted after interruption. To test one selection, add `--skin steve --background red-space --song house`. To list missing movies, use `list`. Blender logs are in `demo/.work/`.

After `verify` passes, serve the contents of `demo/dist/` from a static host that supports byte-range requests for MP4 playback. The files use relative URLs and can be served from a subdirectory. The Flask app and render tools are only needed in the source workspace.
