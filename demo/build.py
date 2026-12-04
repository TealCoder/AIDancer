import argparse
import csv
from contextlib import contextmanager
from html import escape
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from uuid import uuid4


HERE = Path(__file__).resolve().parent
FLASK = HERE.parent / 'flask'
DIST = HERE / 'dist'
MOVIES = DIST / 'movies'
WORK = HERE / '.work'
DRIVE_MOVIES = HERE / 'drive-movies.json'
SAMPLE_MOVIE = 'suitguy_red-space_house.mp4'
DEFAULT_BLENDER = Path('C:/Program Files/Blender Foundation/Blender 4.0/blender.exe')


def inventory():
    choices = {
        'songs': sorted(path.stem for path in (FLASK / 'music').glob('*.mp3')),
        'backgrounds': sorted(path.stem for path in (FLASK / 'backgrounds').glob('*.png')),
        'skins': sorted(path.stem for path in (FLASK / 'models/skins').glob('*.png')),
    }
    required = [FLASK / 'dances' / f'test_{song}.pkl' for song in choices['songs']]
    required.extend(previews(choices))
    missing = [str(path.relative_to(FLASK)) for path in required if not path.is_file()]
    if missing or not all(choices.values()):
        raise SystemExit(f'Incomplete asset inventory: {", ".join(missing)}')
    return choices


def previews(choices):
    for prefix, group in [('bg', 'backgrounds'), ('skin', 'skins')]:
        for name in choices[group]:
            yield FLASK / 'previews' / f'{prefix}-{name}.png'


def combinations(choices):
    return list(itertools.product(choices['skins'], choices['backgrounds'], choices['songs']))


def movie_name(combo):
    return '_'.join(combo) + '.mp4'


def available(combo):
    path = MOVIES / movie_name(combo)
    return path.is_file() and path.stat().st_size > 0


def retry_sharing_violation(operation, *paths):
    for attempt in range(11):
        try:
            return operation(*paths)
        except OSError as error:
            if getattr(error, 'winerror', None) not in (32, 33) or attempt == 10:
                raise
            time.sleep(1)


@contextmanager
def render_workspace():
    # A normal directory inherits the demo's ACLs on Windows. Files retain
    # those ACLs when they are moved into the published movie directory.
    parent = WORK.resolve()
    folder = parent / f'render-{uuid4().hex}'
    folder.mkdir()
    try:
        yield folder
    finally:
        if folder.resolve().parent == parent and not folder.is_symlink():
            retry_sharing_violation(shutil.rmtree, folder)


def ffmpeg_path(explicit):
    binary = explicit or shutil.which('ffmpeg')
    if binary:
        return str(Path(binary).resolve())
    try:
        import imageio_ffmpeg
    except ImportError:
        raise SystemExit('Install imageio-ffmpeg or supply --ffmpeg with the executable path.')
    return imageio_ffmpeg.get_ffmpeg_exe()


def valid_movie(ffmpeg, path):
    result = subprocess.run([
        ffmpeg, '-hide_banner', '-v', 'info', '-xerror', '-i', str(path),
        '-map', '0:v:0', '-map', '0:a:0', '-c', 'copy', '-f', 'null', '-',
    ], capture_output=True, text=True, errors='replace')
    return (result.returncode == 0 and 'Video: h264' in result.stderr
            and 'Audio: aac' in result.stderr and 'yuv420p' in result.stderr)


def import_saved(choices, ffmpeg):
    MOVIES.mkdir(parents=True, exist_ok=True)
    for combo in combinations(choices):
        source = FLASK / 'movies' / movie_name(combo)
        if source.is_file() and not available(combo) and valid_movie(ffmpeg, source):
            with render_workspace() as folder:
                staged = folder / source.name
                shutil.copyfile(source, staged)
                retry_sharing_violation(staged.replace, MOVIES / source.name)


def import_drive(export, choices):
    expected = {movie_name(combo) for combo in combinations(choices)}
    movies = {}
    duplicates = set()
    with export.open(encoding='utf-8-sig', newline='') as file:
        rows = csv.DictReader(file, delimiter='\t')
        for row in rows:
            name = row['File Name']
            if name not in expected:
                continue
            file_id = row['File ID']
            url = urlsplit(row['URL'])
            if (not re.fullmatch(r'[\w-]+', file_id, re.ASCII)
                    or url.scheme != 'https' or url.netloc != 'drive.google.com'
                    or url.path != f'/file/d/{file_id}/view'):
                raise SystemExit(f'Invalid Drive link for {name}.')
            if name in movies:
                duplicates.add(name)
                continue
            movies[name] = url.geturl()
    missing = sorted(expected - movies.keys())
    if missing:
        raise SystemExit('Missing Drive links for:\n' + '\n'.join(missing))
    if len(movies) != len({urlsplit(url).path for url in movies.values()}):
        raise SystemExit('A Drive file ID was assigned to more than one movie.')
    DRIVE_MOVIES.write_text(json.dumps(movies, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    for name in sorted(duplicates):
        print(f'Duplicate Drive filename, using first row: {name}')


def drive_movies():
    return json.loads(DRIVE_MOVIES.read_text(encoding='utf-8')) if DRIVE_MOVIES.is_file() else None


def publish(choices):
    (DIST / 'previews').mkdir(parents=True, exist_ok=True)
    for path in previews(choices):
        shutil.copyfile(path, DIST / 'previews' / path.name)
    for name in ['app.js', 'style.css']:
        shutil.copyfile(HERE / name, DIST / name)
    html = (HERE / 'index.html').read_text(encoding='utf-8')
    movies = drive_movies()
    if movies:
        sample = escape(movies[SAMPLE_MOVIE], quote=True)
        html = html.replace('<!-- sample movie -->', f'<a href="{sample}">Watch the sample in Google Drive</a>')
    else:
        html = html.replace('<!-- sample movie -->', f'<video controls playsinline preload="none" '
                            f'aria-label="Sample dance movie" src="movies/{SAMPLE_MOVIE}"></video>')
    (DIST / 'index.html').write_text(html, encoding='utf-8')
    update_catalog(choices)


def update_catalog(choices):
    movies = drive_movies()
    combos = combinations(choices)
    ready = ([combo for combo in combos if movie_name(combo) in movies] if movies is not None
             else [combo for combo in combos if available(combo)])
    catalog = {**choices, 'ready': ready, 'driveMovies': movies}
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=WORK, delete=False) as file:
        file.write('window.danceCatalog = ' + json.dumps(catalog) + ';\n')
    retry_sharing_violation(Path(file.name).replace, DIST / 'catalog.js')
    print(f'{len(ready)}/{len(combinations(choices))} videos available', flush=True)


def render_frames(blender, skin, song, directory, log):
    command = [str(blender), '-b', '--python-exit-code', '1', '--python', 'dance_robot.py',
               '--', '--skin', skin, '--dance', song, '--transparent-frames', str(directory)]
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    with log.open('wb') as file:
        subprocess.run(command, cwd=FLASK, env=env, stdout=file, stderr=subprocess.STDOUT, check=True)
    frames = sorted(directory.glob('frame_*.png'))
    if not frames or frames != [directory / f'frame_{index:04d}.png' for index in range(1, len(frames) + 1)]:
        raise RuntimeError(f'Blender produced missing or noncontiguous frames. See {log}')


def encode(ffmpeg, frames, combo, output):
    _, background, song = combo
    duration = len(list(frames.glob('frame_*.png'))) / 30
    if not duration:
        raise RuntimeError('No frames to encode.')
    result = subprocess.run([
        ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
        '-loop', '1', '-framerate', '30', '-i', str(FLASK / 'backgrounds' / f'{background}.png'),
        '-framerate', '30', '-i', str(frames / 'frame_%04d.png'),
        '-i', str(FLASK / 'music' / f'{song}.mp3'),
        '-filter_complex', '[0:v]scale=540:960,setsar=1[bg];[bg][1:v]overlay=eof_action=endall:repeatlast=0[v]',
        '-map', '[v]', '-map', '2:a:0', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(duration), '-shortest',
        '-movflags', '+faststart',
        str(output),
    ], capture_output=True, text=True, errors='replace')
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f'FFmpeg exited with {result.returncode}')
    if not valid_movie(ffmpeg, output):
        raise RuntimeError(f'Invalid encoded video: {output.name}')


def render(choices, args, ffmpeg):
    blender = args.blender or (DEFAULT_BLENDER if DEFAULT_BLENDER.is_file() else shutil.which('blender'))
    if not blender or not Path(blender).is_file():
        raise SystemExit('Supply the Blender executable with --blender.')
    blender = Path(blender).resolve()
    groups = [(skin, song) for skin in choices['skins'] for song in choices['songs']
              if (args.skin is None or args.skin == skin) and (args.song is None or args.song == song)]
    failures = []
    for skin, song in groups:
        pending = [(skin, bg, song) for bg in choices['backgrounds']
                   if (args.background is None or args.background == bg) and not available((skin, bg, song))]
        if not pending:
            continue
        start = time.monotonic()
        print(f'Rendering {skin} / {song} for {len(pending)} background(s)', flush=True)
        log = WORK / f'{skin}_{song}.log'
        with render_workspace() as folder:
            try:
                render_frames(blender, skin, song, folder, log)
            except (subprocess.CalledProcessError, RuntimeError) as error:
                failures.extend(pending)
                print(f'{error}. See {log}', flush=True)
                continue
            for combo in pending:
                output = folder / movie_name(combo)
                try:
                    encode(ffmpeg, folder, combo, output)
                    retry_sharing_violation(output.replace, MOVIES / output.name)
                except (OSError, RuntimeError) as error:
                    failures.append(combo)
                    print(f'{output.name}: {error}', flush=True)
        print(f'Finished group in {time.monotonic() - start:.1f}s', flush=True)
        update_catalog(choices)
    if failures:
        raise SystemExit(f'{len(failures)} renders failed. Run again to retry missing movies.')


def main():
    choices = inventory()
    parser = argparse.ArgumentParser(description='Build or render the static Minecraft dance demo.')
    parser.add_argument('command', choices=['build', 'list', 'render', 'verify'])
    parser.add_argument('--ffmpeg', type=Path)
    parser.add_argument('--blender', type=Path)
    parser.add_argument('--drive-export', type=Path, help='Import the Drive listing TSV before building')
    parser.add_argument('--skin', choices=choices['skins'])
    parser.add_argument('--song', choices=choices['songs'])
    parser.add_argument('--background', choices=choices['backgrounds'])
    args = parser.parse_args()
    if args.drive_export is not None:
        if args.command != 'build':
            parser.error('--drive-export requires the build command')
        import_drive(args.drive_export, choices)
    if args.command == 'build' and DRIVE_MOVIES.is_file():
        WORK.mkdir(exist_ok=True)
        publish(choices)
        return
    if args.command == 'list':
        missing = [movie_name(combo) for combo in combinations(choices) if not available(combo)]
        print('\n'.join(missing))
        print(f'{len(missing)} movies missing.')
        return
    ffmpeg = ffmpeg_path(args.ffmpeg)
    if args.command == 'verify':
        invalid = [movie_name(combo) for combo in combinations(choices)
                   if not available(combo) or not valid_movie(ffmpeg, MOVIES / movie_name(combo))]
        if invalid:
            print('\n'.join(invalid))
            raise SystemExit(f'{len(invalid)} videos missing or invalid.')
        print(f'All {len(combinations(choices))} videos verified.')
        return
    WORK.mkdir(exist_ok=True)
    import_saved(choices, ffmpeg)
    publish(choices)
    if args.command == 'render':
        render(choices, args, ffmpeg)


if __name__ == '__main__':
    main()
