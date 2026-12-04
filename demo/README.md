# Minecraft dance demo

## Human Note

Everything in thi directory is AI generated and I haven't bothered to understand any of it. Why is there a "dist" directory for a static site? Whatever.

## Summary

The demo uses the 10 songs, 11 PNG backgrounds, and 11 skins from the Flask picker. Blender animates each skin and dance once. FFmpeg composites the animation over each background and adds the matching song. New videos use the scene's native 540 × 960 resolution at 30 fps, capped at 30 seconds. The eight saved videos keep their original settings.

From the repository root in PowerShell, using the local Python environment:

```powershell
.venv/Scripts/python.exe demo/build.py build
.venv/Scripts/python.exe -m http.server 8000 --bind 127.0.0.1 --directory demo/dist
```

Open `http://127.0.0.1:8000`. Click **Make Dance Movie** to show the selected Google Drive clip. Use **Open in Google Drive** if the embedded player is unavailable.

## Update the Drive links

Export the Drive listing as a TSV with `File Name`, `File ID`, and `URL` columns, then run:

```powershell
.venv/Scripts/python.exe demo/build.py build --drive-export 'C:/path/to/Drive listing.tsv'
```

The import checks coverage for every combination and saves the links in `demo/drive-movies.json`. When a filename occurs more than once, it uses the first row and reports the duplicate. Future builds use that saved catalog.

## Render and validate

The batch uses Blender 4.0 from its default Windows install path, or `blender` on `PATH`. Supply `--blender` to select a different executable. FFmpeg can come from `PATH`, the Python `imageio-ffmpeg` package, or an executable path passed with `--ffmpeg`.

```powershell
.venv/Scripts/python.exe demo/build.py render
.venv/Scripts/python.exe demo/build.py verify
```

`render` skips previously produced videos and can be restarted after interruption. To test one selection, add `--skin steve --background red-space --song house`. To list missing movies, use `list`. Blender logs are in `demo/.work/`.

Publish `demo/dist/` without its local `movies/` folder. Google Drive serves the videos and the static host serves the page, catalog, and previews. The page can be served from a subdirectory.
