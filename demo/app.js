const catalog = window.danceCatalog;
const form = document.querySelector('#picker');
const song = document.querySelector('#song');
const movie = document.querySelector('#movie');
const drivePlayer = document.querySelector('#drive-player');
const driveLink = document.querySelector('#drive-link');
const status = document.querySelector('#status');
const dialog = document.querySelector('#generating');
const progress = dialog.querySelector('progress');
const percentage = dialog.querySelector('output');
const makeMovie = form.querySelector('button');
const ready = new Set(catalog.ready.map(combo => JSON.stringify(combo)));
const initial = catalog.ready.find(combo => combo.join('/') === 'suitguy/red-space/house')
  ?? catalog.ready[0] ?? [catalog.skins[0], catalog.backgrounds[0], catalog.songs[0]];

function label(name) {
  return name.replaceAll('-', ' ');
}

function addChoices(container, names, field, prefix, selected) {
  for (const name of names) {
    const card = document.createElement('label');
    const radio = document.createElement('input');
    radio.type = 'radio';
    radio.name = field;
    radio.value = name;
    radio.required = true;
    radio.checked = name === selected;

    const image = document.createElement('img');
    image.src = `previews/${prefix}-${encodeURIComponent(name)}.png`;
    image.alt = '';
    image.loading = 'lazy';

    const title = document.createElement('span');
    title.textContent = label(name);
    card.append(radio, image, title);
    container.append(card);
  }
}

for (const name of catalog.songs) {
  song.add(new Option(label(name), name, false, name === initial[2]));
}
addChoices(document.querySelector('#backgrounds'), catalog.backgrounds, 'background', 'bg', initial[1]);
addChoices(document.querySelector('#skins'), catalog.skins, 'skin', 'skin', initial[0]);
form.hidden = false;

dialog.addEventListener('cancel', event => event.preventDefault());
movie.addEventListener('error', () => {
  movie.hidden = true;
  status.textContent = 'The movie could not be loaded. Try again.';
});

form.addEventListener('submit', event => {
  event.preventDefault();
  if (makeMovie.disabled) return;

  const selections = new FormData(form);
  const combo = ['skin', 'background', 'song'].map(field => selections.get(field));
  const filename = `${combo.join('_')}.mp4`;
  const driveUrl = catalog.driveMovies?.[filename];
  movie.pause();
  movie.hidden = true;
  drivePlayer.hidden = true;
  drivePlayer.removeAttribute('src');
  driveLink.hidden = true;
  if (!ready.has(JSON.stringify(combo))) {
    status.textContent = 'This combination is still being prepared. Try another selection.';
    return;
  }

  status.textContent = '';
  makeMovie.disabled = true;
  progress.value = 0;
  percentage.value = '0%';
  dialog.showModal();
  const start = performance.now();

  function tick(now) {
    const complete = Math.min(100, Math.floor((now - start) / 30));
    progress.value = complete;
    percentage.value = `${complete}%`;
    if (complete < 100) {
      requestAnimationFrame(tick);
      return;
    }

    if (driveUrl) {
      const preview = new URL(driveUrl);
      preview.pathname = preview.pathname.replace(/\/view$/, '/preview');
      drivePlayer.src = preview.href;
      driveLink.href = driveUrl;
      drivePlayer.hidden = false;
      driveLink.hidden = false;
    } else {
      movie.src = `movies/${encodeURIComponent(filename)}`;
      movie.hidden = false;
    }
    dialog.close();
    makeMovie.disabled = false;
    makeMovie.focus({ preventScroll: true });
    status.textContent = 'Your dance movie is ready.';
  }

  requestAnimationFrame(tick);
});
