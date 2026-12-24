(() => {
  'use strict';
  document.querySelectorAll('.type-chart').forEach((chart, index) => {
    const tooltip = document.createElement('div');
    tooltip.className = 'type-point-tooltip';
    tooltip.id = 'type-tooltip-' + index;
    tooltip.setAttribute('role', 'tooltip');
    tooltip.hidden = true;
    chart.appendChild(tooltip);
    function hide() {
      tooltip.hidden = true;
      const active = chart.querySelector('.type-point-active');
      active?.classList.remove('type-point-active');
      active?.removeAttribute('aria-describedby');
    }
    function show(point) {
      hide();
      point.classList.add('type-point-active');
      point.setAttribute('aria-describedby', tooltip.id);
      tooltip.textContent = point.dataset.typeValue;
      tooltip.hidden = false;
      const bounds = chart.getBoundingClientRect();
      const dot = point.querySelector('.type-point-dot').getBoundingClientRect();
      const half = tooltip.offsetWidth / 2;
      tooltip.style.left = Math.max(half + 8, Math.min(bounds.width - half - 8, dot.x + dot.width / 2 - bounds.x)) + 'px';
      tooltip.style.top = Math.max(0, dot.y - bounds.y - tooltip.offsetHeight - 12) + 'px';
    }
    const svg = chart.querySelector('svg');
    const points = [...chart.querySelectorAll('[data-type-value]')];
    function nearest(event) {
      const matrix = svg.getScreenCTM();
      if (!matrix) return;
      const cursor = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
      let closest, distance = 16 / matrix.a;
      points.forEach(point => {
        const dot = point.querySelector('circle');
        const delta = Math.hypot(cursor.x - dot.cx.baseVal.value, cursor.y - dot.cy.baseVal.value);
        if (delta < distance) { closest = point; distance = delta; }
      });
      if (closest) show(closest);
      else hide();
    }
    svg.addEventListener('pointermove', nearest);
    svg.addEventListener('click', nearest);
    svg.addEventListener('pointerleave', hide);
    document.addEventListener('pointerdown', event => { if (!chart.contains(event.target)) hide(); });
    chart.querySelectorAll('[data-type-value]').forEach(point => {
      point.addEventListener('pointerenter', () => show(point));
      point.addEventListener('pointerleave', hide);
      point.addEventListener('focus', () => show(point));
      point.addEventListener('blur', hide);
      point.addEventListener('click', () => show(point));
      point.addEventListener('keydown', event => {
        if (event.key === 'Escape') hide();
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); show(point); }
      });
    });
  });
  const root = document.getElementById('demeter');
  const configElement = document.getElementById('demeter-config');
  if (!root || !configElement) return;
  const config = JSON.parse(configElement.textContent);
  const words = config.words;
  const panel = root.querySelector('#demeter-panel');
  const launch = root.querySelector('#demeter-launch');
  const detail = root.querySelector('.demeter-detail');
  const status = root.querySelector('[data-demeter-status]');
  const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
  const write = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* Storage may be unavailable. */ } };
  const margin = 16;
  const saved = read('demeter-position-v1');
  const position = {right: Number.isFinite(saved?.right) ? saved.right : 24, bottom: Number.isFinite(saved?.bottom) ? saved.bottom : 24};
  let drag = null;
  let suppressClick = false;
  const announce = text => { status.textContent = text; };
  const motion = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';

  function place() {
    const width = window.visualViewport?.width || innerWidth;
    const height = window.visualViewport?.height || innerHeight;
    const right = Math.max(margin, Math.min(Math.max(margin, width - root.offsetWidth - margin), position.right));
    const bottom = Math.max(margin, Math.min(Math.max(margin, height - root.offsetHeight - margin), position.bottom));
    root.style.right = right + 'px';
    root.style.bottom = bottom + 'px';
  }
  function setOpen(open, restoreFocus = false) {
    panel.hidden = !open;
    launch.setAttribute('aria-expanded', String(open));
    place();
    if (open) root.querySelector('[data-demeter-action]:not(:disabled)')?.focus({preventScroll: true});
    else if (restoreFocus) launch.focus({preventScroll: true});
  }
  launch.addEventListener('click', event => {
    if (suppressClick && event.detail !== 0) { suppressClick = false; return; }
    setOpen(panel.hidden);
  });
  root.querySelector('[data-demeter-close]').addEventListener('click', () => setOpen(false, true));
  root.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !panel.hidden) { event.stopPropagation(); setOpen(false, true); }
  });

  function pointerDown(event) {
    if (!event.isPrimary || event.button !== 0 || event.target.closest('[data-demeter-close]')) return;
    event.preventDefault();
    const rect = root.getBoundingClientRect();
    drag = {id: event.pointerId, x: event.clientX, y: event.clientY,
            right: document.documentElement.clientWidth - rect.right,
            bottom: document.documentElement.clientHeight - rect.bottom, moved: false};
    suppressClick = false;
    event.currentTarget.setPointerCapture(event.pointerId);
  }
  function pointerMove(event) {
    if (!drag || drag.id !== event.pointerId) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    drag.moved ||= Math.hypot(dx, dy) > 5;
    if (!drag.moved) return;
    root.classList.add('dragging');
    position.right = drag.right - dx;
    position.bottom = drag.bottom - dy;
    place();
  }
  function pointerEnd(event) {
    if (!drag || drag.id !== event.pointerId) return;
    suppressClick = drag.moved;
    if (drag.moved) {
      position.right = parseFloat(root.style.right);
      position.bottom = parseFloat(root.style.bottom);
      write('demeter-position-v1', position);
      announce(words.position_saved);
    }
    drag = null;
    root.classList.remove('dragging');
  }
  [launch, root.querySelector('[data-demeter-drag]')].forEach(handle => {
    handle.addEventListener('pointerdown', pointerDown);
    handle.addEventListener('pointermove', pointerMove);
    handle.addEventListener('pointerup', pointerEnd);
    handle.addEventListener('pointercancel', pointerEnd);
    handle.addEventListener('lostpointercapture', pointerEnd);
  });
  addEventListener('resize', place);
  window.visualViewport?.addEventListener('resize', place);
  new ResizeObserver(place).observe(panel);

  function applySize(value) {
    const sizes = {16: '', 18: '18px', 20: '20px'};
    if (!(value in sizes)) return;
    document.documentElement.style.setProperty('--reading-font-size', sizes[value]);
    write('demeter-reading-size-v1', Number(value));
  }
  const savedSize = read('demeter-reading-size-v1');
  if ([16, 18, 20].includes(savedSize)) applySize(savedSize);
  const searchDialog = document.getElementById('site-search-dialog');
  const searchInput = searchDialog.querySelector('input[type="search"]');
  const searchStatus = searchDialog.querySelector('.site-search-status');
  const searchResults = searchDialog.querySelector('.site-search-results');
  const indexUrl = new URL(config.search, location.href);
  let indexPromise, searchVersion = 0, searchReturnFocus;
  const fold = value => String(value || '').normalize('NFKC').toLocaleLowerCase();
  const loadIndex = () => indexPromise ||= fetch(indexUrl).then(response => {
    if (!response.ok) throw new Error('Search index unavailable');
    return response.json();
  }).catch(error => { indexPromise = null; throw error; });

  async function runSearch(query, tag = '') {
    const version = ++searchVersion;
    if (!searchDialog.open) { searchReturnFocus = document.activeElement; searchDialog.showModal(); }
    searchInput.value = query;
    searchStatus.textContent = words.search_loading;
    searchResults.replaceChildren();
    try {
      const entries = await loadIndex();
      if (version !== searchVersion) return;
      const terms = fold(query).split(/\s+/).filter(Boolean);
      const matches = entries.filter(entry => {
        const tags = entry.tags || [];
        const text = fold([entry.title, entry.description, ...tags, entry.text].join(' '));
        return (!tag || tags.includes(tag)) && terms.every(term => text.includes(term));
      }).sort((a, b) => String(b.date).localeCompare(String(a.date)));
      searchStatus.textContent = (tag ? '# ' + tag + ' · ' : '') + (matches.length ? matches.length + ' ' + words.search_count : words.search_empty);
      matches.forEach(entry => {
        const url = new URL(entry.href, indexUrl);
        if (url.origin !== location.origin) return;
        const item = document.createElement('li');
        const link = document.createElement('a'); link.href = url.href; link.textContent = entry.title;
        const excerpt = document.createElement('p'); excerpt.textContent = entry.description || '';
        const meta = document.createElement('small'); meta.textContent = [String(entry.date || '').slice(0, 10), ...(entry.tags || []).map(value => '# ' + value)].filter(Boolean).join(' · ');
        item.append(link, excerpt, meta); searchResults.appendChild(item);
      });
    } catch {
      if (version === searchVersion) searchStatus.textContent = words.search_error;
    }
  }
  document.querySelectorAll('[data-site-search]').forEach(form => form.addEventListener('submit', event => {
    event.preventDefault(); runSearch(form.querySelector('input[type="search"]').value.trim());
  }));
  searchDialog.querySelector('[data-search-close]').addEventListener('click', () => searchDialog.close());
  searchDialog.addEventListener('close', () => {
    ++searchVersion;
    const target = searchReturnFocus?.getClientRects().length ? searchReturnFocus : document.getElementById('site-search-input');
    target.focus({preventScroll: true});
  });
  document.querySelectorAll('[data-site-tag]').forEach(button => button.addEventListener('click', () => {
    runSearch('', button.dataset.siteTag);
  }));

  function jumpTo(target) {
    if (!target) return;
    setOpen(false);
    target.scrollIntoView({behavior: motion(), block: 'start'});
    const original = target.getAttribute('tabindex');
    target.tabIndex = -1; target.focus({preventScroll: true});
    target.addEventListener('blur', () => original === null ? target.removeAttribute('tabindex') : target.setAttribute('tabindex', original), {once: true});
  }
  const actions = {
    home: () => { location.href = config.home; },
    trends: () => jumpTo(document.querySelector('.type-chart')),
    records: () => jumpTo(document.querySelector('.type-records')),
    topics: async () => {
      detail.textContent = words.search_loading;
      try {
        const entries = await loadIndex();
        const topics = new Map();
        entries.forEach(entry => new Set(entry.tags || []).forEach(tag => topics.set(tag, (topics.get(tag) || 0) + 1)));
        detail.replaceChildren();
        if (!topics.size) { detail.textContent = words.topics_empty; return; }
        const list = document.createElement('div'); list.className = 'demeter-topics';
        [...topics].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).forEach(([tag, count]) => {
          const button = document.createElement('button'); button.type = 'button';
          const label = document.createElement('span'); label.textContent = tag;
          const number = document.createElement('small'); number.textContent = count;
          button.append(label, number);
          button.addEventListener('click', () => { setOpen(false); runSearch('', tag); });
          list.appendChild(button);
        });
        detail.appendChild(list); place();
      } catch { detail.textContent = words.search_error; }
    },
    top: () => { scrollTo({top: 0, behavior: motion()}); setOpen(false, true); announce(words.at_top); },
    bottom: () => { scrollTo({top: document.documentElement.scrollHeight, behavior: motion()}); setOpen(false, true); announce(words.at_bottom); },
    toc: () => {
      detail.replaceChildren();
      const headings = [...document.querySelectorAll('main h2, main h3')];
      if (!headings.length) { detail.textContent = words.no_sections; return; }
      const list = document.createElement('ol'); list.className = 'demeter-toc';
      headings.forEach(heading => {
        const item = document.createElement('li'), button = document.createElement('button');
        button.type = 'button'; button.textContent = heading.textContent;
        button.addEventListener('click', () => jumpTo(heading));
        item.appendChild(button); list.appendChild(item);
      });
      detail.appendChild(list); place();
    },
    font: () => {
      detail.replaceChildren();
      const label = document.createElement('label'); label.className = 'demeter-font-label'; label.textContent = words.font_size;
      const select = document.createElement('select');
      [[16, words.default_size], [18, words.large_size], [20, words.larger_size]].forEach(([value, text]) => {
        const option = document.createElement('option'); option.value = value; option.textContent = text; select.appendChild(option);
      });
      select.value = [16, 18, 20].includes(read('demeter-reading-size-v1')) ? read('demeter-reading-size-v1') : 16;
      select.addEventListener('change', () => applySize(select.value));
      label.appendChild(select); detail.appendChild(label); place();
    },
  };
  const targets = {toc: 'main h2, main h3', trends: '.type-chart', records: '.type-records'};
  root.querySelectorAll('[data-demeter-action]').forEach(button => {
    const action = button.dataset.demeterAction;
    button.disabled = Boolean(targets[action] && !document.querySelector(targets[action]));
    button.addEventListener('click', () => actions[action]());
  });

  const info = document.getElementById('site-info');
  document.querySelectorAll('[data-site-info-open]').forEach(button => button.addEventListener('click', () => info.showModal()));
  info.querySelectorAll('[data-site-info-close]').forEach(button => button.addEventListener('click', () => info.close()));
  info.addEventListener('click', event => {
    const rect = info.getBoundingClientRect();
    if (event.target === info && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) info.close();
  });
  const languagePicker = document.querySelector('[data-language-picker]');
  const languageToggle = languagePicker.querySelector('button');
  const languageOptions = languagePicker.querySelector('ul');
  function setLanguageOpen(open) {
    languageOptions.hidden = !open;
    languageToggle.setAttribute('aria-expanded', String(open));
  }
  languageToggle.addEventListener('click', () => setLanguageOpen(languageOptions.hidden));
  languageToggle.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown') { event.preventDefault(); setLanguageOpen(true); languageOptions.querySelector('a').focus(); }
  });
  document.addEventListener('click', event => { if (!languagePicker.contains(event.target)) setLanguageOpen(false); });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !languageOptions.hidden) { setLanguageOpen(false); languageToggle.focus(); event.preventDefault(); }
  });
  languagePicker.addEventListener('focusout', event => {
    if (!languagePicker.contains(event.relatedTarget)) setLanguageOpen(false);
  });
  place();
})();
