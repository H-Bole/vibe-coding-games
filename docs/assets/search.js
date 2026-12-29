const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const search = $('#game-search');
const smallScreen = matchMedia('(max-width:660px)');
function searchLabel() {
  search.placeholder = smallScreen.matches ? '搜索游戏' : '搜索游戏、玩法、模型';
}
searchLabel();
smallScreen.addEventListener('change', searchLabel);
const savedCount = $('#saved-count');
const toast = $('#toast');
let timeout;
function notify(text) {
  clearTimeout(timeout);
  toast.textContent = text;
  toast.hidden = false;
  timeout = setTimeout(() => toast.hidden = true, 2200);
}

function read(key, fallback) {
  try { return JSON.parse(localStorage.getItem('arcade:' + key)) ?? fallback; }
  catch { return fallback; }
}
function persist(key, value) {
  try { localStorage.setItem('arcade:' + key, JSON.stringify(value)); }
  catch { notify('浏览器未允许保存，本次选择仅在当前页面有效'); }
}

const saved = new Set(read('favorites', []));
const countSaved = () => savedCount.textContent = saved.size || '';
countSaved();
function theme(dark) {
  document.documentElement.classList.toggle('dark', dark);
  $('#theme').setAttribute('aria-label', dark ? '切换浅色模式' : '切换深色模式');
}
theme(read('dark', false));
$('#theme').onclick = () => {
  const dark = !document.documentElement.classList.contains('dark');
  theme(dark);
  persist('dark', dark);
};

document.addEventListener('keydown', event => {
  if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey &&
      event.target !== search && !$('dialog[open]')) {
    event.preventDefault();
    search.focus();
  }
});

const sites = $('.sites');
document.addEventListener('click', event => {
  if (!sites.contains(event.target)) sites.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && sites.open) {
    sites.open = false;
    sites.querySelector('summary').focus();
  }
});
document.addEventListener('error', event => {
  if (event.target.matches?.('.cover img, .scene img, .report-content img')) event.target.remove();
}, true);
all('.cover img, .scene img, .report-content img').forEach(img => {
  if (img.complete && !img.naturalWidth) img.remove();
});
if ($('.hero')) {
  const slides = all('.slide'), dots = all('.dots button');
  let current = 0;
  function show(index) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide,i) => {
      slide.hidden = i !== current;
      dots[i].setAttribute('aria-pressed', i === current);
    });
  }
  dots.forEach((dot,i) => dot.onclick = () => show(i));
  $('.slide-controls > button:first-child').onclick = () => show(current - 1);
  $('.slide-controls > button:last-child').onclick = () => show(current + 1);
  $('.slide-controls').hidden = slides.length <= 1;
}

if ($('.games')) {
  directory();
} else {
  search.onkeydown = event => {
    if (event.key === 'Enter') location.href = $('#hall').href + '?q=' + encodeURIComponent(search.value);
  };
}

function directory() {
  const container = $('.games');
  const dialog = $('dialog');
  const filters = all('.filters button');
  const pictured = $('#pictured');
  const genre = $('#genre'), model = $('#model'), order = $('#order');
  const normal = s => s.normalize('NFKC').toLowerCase().replace(/[-‐‑–—\s]/g, '');
  const games = all('.game').map(card => {
    const {key, group, genre, family, aliases} = card.dataset;
    const title = card.querySelector('h3').textContent;
    const terms = normal([title, aliases, genre, family, card.querySelector('.description').textContent,
      card.querySelector('dl').textContent].join('|'));
    return {key, group, genre, family, card, title, terms, playable: !!card.querySelector('.play')};
  });
  const batch = 20;
  let limit = batch;
  let group = 'all';
  let matches, playable, selected;
  let favorites = location.hash === '#favorites';
  const query = new URLSearchParams(location.search).get('q');
  if (query) search.value = query;

  function update(resetLimit = true) {
    if (resetLimit) limit = batch;
    const words = search.value.trim().split(/\s+/).map(normal);
    matches = games.filter(g =>
      (!favorites || saved.has(g.key)) &&
      (!pictured.checked || g.card.querySelector('.cover img')) &&
      (group === 'all' || group === g.group) &&
      (!genre.value || g.genre === genre.value) &&
      (!model.value || g.family === model.value || (g.family === '混合' && model.value !== '其他')) &&
      words.every(word => g.terms.includes(word))
    );
    if (order.value === 'old') matches.reverse();
    if (order.value === 'name') matches.sort((a,b) => a.title.localeCompare(b.title, 'zh-CN', {numeric:true}));
    playable = matches.filter(g => g.playable);
    const visible = matches.slice(0, limit);
    for (const game of visible) {
      game.card.querySelector('.save').setAttribute('aria-pressed', saved.has(game.key));
    }
    container.replaceChildren(...visible.map(game => game.card));
    for (const button of filters) button.setAttribute('aria-pressed', button.dataset.group === group);
    $('#empty').hidden = matches.length > 0;
    $('#empty').textContent = favorites && !saved.size ? '还没有收藏。点击封面上的爱心，把想玩的游戏留在这台设备上。' : '没有匹配的游戏，换个关键词或重置筛选试试。';
    $('#more').hidden = matches.length <= limit;
    $('#more').textContent = '加载更多　' + visible.length + ' / ' + matches.length;
    $('.result').hidden = !favorites && !pictured.checked && !search.value && !genre.value && !model.value && group === 'all';
    $('#result-count').textContent = (favorites ? '我的收藏 · ' : '筛选结果 · ') + matches.length + ' 款';
    $('#reset').textContent = favorites ? '返回全部游戏' : '重置筛选';
    $('#hall').setAttribute('aria-current', !favorites ? 'page' : 'false');
    $('#saved').setAttribute('aria-current', favorites ? 'page' : 'false');
    $('#reroll').hidden = playable.length < 2;
    $('.library-heading .random').disabled = !playable.length;
  }

  function reset(toFavorites) {
    favorites = toFavorites;
    group = 'all';
    genre.value = model.value = search.value = '';
    pictured.checked = false;
    order.value = 'new';
    update();
    $('#directory').scrollIntoView({block: 'start'});
  }

  $('#saved').onclick = event => {
    event.preventDefault();
    if (!favorites) history.pushState(null, '', '#favorites');
    reset(true);
  };
  $('#reset').onclick = () => {
    history.replaceState(null, '', location.pathname);
    reset(false);
  };
  window.addEventListener('hashchange', () => {
    if ((location.hash === '#favorites') !== favorites && location.hash !== '#top') reset(location.hash === '#favorites');
  });

  function open(game, random = false) {
    selected = game;
    const copy = game.card.cloneNode(true);
    copy.querySelector('details').open = true;
    copy.querySelector('summary').textContent = '开发资料';
    copy.querySelector('h3').id = 'dialog-title';
    copy.querySelector('.save').setAttribute('aria-pressed', saved.has(game.key));
    $('#detail').replaceChildren(copy);
    $('#reroll').hidden = !random || playable.length < 2;
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
  }

  function save(button, key) {
    const adding = !saved.has(key);
    if (adding) saved.add(key);
    else saved.delete(key);
    notify(adding ? '已收藏到本机' : '已取消收藏');
    persist('favorites', [...saved]);
    countSaved();
    button.setAttribute('aria-pressed', adding);
    const original = games.find(g => g.key === key).card;
    original.querySelector('.save').setAttribute('aria-pressed', adding);
    if (favorites) update(false);
  }

  document.addEventListener('click', event => {
    const card = event.target.closest('.game');
    if (!card || event.target.closest('a')) return;
    const button = event.target.closest('.save');
    if (button) return save(button, card.dataset.key);
    if (dialog.open) return;
    event.preventDefault();
    open(matches.find(g => g.card === card));
  });
  dialog.onclose = () => $('#detail').replaceChildren();
  $('#close').onclick = () => dialog.close();
  dialog.onclick = e => { if (e.target === dialog) dialog.close(); };
  for (const button of all('.random')) button.onclick = () => {
    const pool = playable.length > 1 ? playable.filter(g => g !== selected) : playable;
    if (pool.length) open(pool[Math.floor(Math.random() * pool.length)], true);
  };
  for (const button of filters) button.onclick = () => {
    group = button.dataset.group;
    update();
  };
  for (const field of [genre, model, order, pictured]) field.onchange = () => update();
  search.oninput = () => update();
  search.onkeydown = event => {
    if (event.key === 'Enter') $('#directory').scrollIntoView();
  };
  $('#more').onclick = () => { limit += batch; update(false); };
  function view(mode) {
    container.classList.toggle('list', mode === 'list');
    for (const button of all('[data-view]')) button.setAttribute('aria-pressed', button.dataset.view === mode);
  }
  for (const button of all('[data-view]')) button.onclick = () => {
    view(button.dataset.view);
    persist('view', button.dataset.view);
  };
  view(read('view', 'grid'));
  update();
  if (favorites || query) requestAnimationFrame(() => $('#directory').scrollIntoView());
}
document.documentElement.classList.add('js');
