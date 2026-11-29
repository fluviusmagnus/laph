const view = document.querySelector('#view');
const toc = document.querySelector('#toc');
const sidebar = document.querySelector('#sidebar');
const tocToggle = document.querySelector('#toc-toggle');
const search = document.querySelector('#search');
const queryInput = document.querySelector('#query');
const searchStatus = document.querySelector('#search-status');
const defaultTitle = document.title;
const searchPageSize = 60;
const languages = { la: 'la', de: 'de', gr: 'el' };
const romanChapters = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII'.split(' ');
// Unambiguous German editorial wording found outside language tags in the Latin column.
const germanEditorial = new RegExp([
  String.raw`s\.\s+(?:auch\s+)?[IVX]+,\s*\d+(?:\s+Anm\.)?`,
  String.raw`nur\s+im\s+Perf\.\s+u\.\s+Plusq\.`,
  String.raw`(?:(?:od\.|oder|auch|nicht)\s+bloß|auch\s+bildlich|aber\s+nicht|seltener|oder|bloß|nicht|stärker|ohne)(?![\p{L}\p{M}\p{N}])`,
  String.raw`od\.`,
].map(pattern => String.raw`(?<![\p{L}\p{M}\p{N}])(?:${pattern})`).join('|'), 'giu');

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function appendPlainText(node, text, markEditorialGerman) {
  if (!markEditorialGerman) {
    node.append(text);
    return;
  }
  let start = 0;
  for (const match of text.matchAll(germanEditorial)) {
    node.append(text.slice(start, match.index));
    const span = element('span', 'marked', match[0]);
    span.lang = 'de';
    node.append(span);
    start = match.index + match[0].length;
  }
  node.append(text.slice(start));
}

function appendText(node, text, markEditorialGerman = false) {
  const marked = /<(la|de|gr)>(.*?)<\/\1>/gs;
  let start = 0;
  for (const match of text.matchAll(marked)) {
    appendPlainText(node, text.slice(start, match.index), markEditorialGerman);
    const span = element('span', 'marked', match[2]);
    span.lang = languages[match[1]];
    node.append(span);
    start = match.index + match[0].length;
  }
  appendPlainText(node, text.slice(start), markEditorialGerman);
  return node;
}

async function readCsv(file) {
  const response = await fetch(`../${file}`);
  if (!response.ok) throw new Error(`${file}（HTTP ${response.status}）`);
  const text = await response.text();
  // The data contract quotes every field. The sticky match also admits quoted newlines.
  const field = /"((?:[^"]|"")*)"(,|\r?\n|$)/y;
  const records = [];
  let record = [];
  while (field.lastIndex < text.length) {
    const match = field.exec(text);
    if (!match) throw new Error(`${file} 第 ${records.length + 1} 条的 CSV 格式有误`);
    record.push(match[1].replaceAll('""', '"'));
    if (match[2] !== ',') {
      records.push(record);
      record = [];
    }
  }
  const keys = records.shift();
  if (!keys || record.length || records.some(row => row.length !== keys.length)) {
    throw new Error(`${file} 的列数有误`);
  }
  return records.map(row => Object.fromEntries(keys.map((key, index) => [key, row[index]])));
}

function foldSearchText(text) {
  return text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replaceAll('ς', 'σ');
}

function searchKey(text) {
  return foldSearchText(text.replace(/<\/?(?:la|de|gr)>/g, '')).replace(/\s+/g, ' ').trim();
}

function highlightMatches(phrase, terms) {
  const text = phrase.textContent;
  const offsets = [];
  let folded = '';
  // Map the folded text to original spans so marks retain spelling and accents.
  for (const cluster of text.matchAll(/\P{M}\p{M}*|\p{M}+/gu)) {
    const part = foldSearchText(cluster[0]);
    const span = [cluster.index, cluster.index + cluster[0].length];
    for (let index = 0; index < part.length; index++) offsets.push(span);
    folded += part;
  }
  const matches = [];
  for (const term of terms) {
    for (let index = folded.indexOf(term); index !== -1; index = folded.indexOf(term, index + 1)) {
      matches.push([offsets[index][0], offsets[index + term.length - 1][1]]);
    }
  }
  if (!matches.length) return;
  const ranges = [];
  for (const [start, end] of matches.sort((a, b) => a[0] - b[0])) {
    const last = ranges.at(-1);
    if (last && start <= last[1]) last[1] = Math.max(last[1], end);
    else ranges.push([start, end]);
  }

  const walker = document.createTreeWalker(phrase, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  let offset = 0;
  for (const node of nodes) {
    const content = node.data;
    const fragment = document.createDocumentFragment();
    let cursor = 0;
    for (const [start, end] of ranges) {
      if (end <= offset) continue;
      if (start >= offset + content.length) break;
      const from = Math.max(0, start - offset);
      const to = Math.min(content.length, end - offset);
      fragment.append(content.slice(cursor, from), element('mark', '', content.slice(from, to)));
      cursor = to;
    }
    if (cursor) {
      fragment.append(content.slice(cursor));
      node.replaceWith(fragment);
    }
    offset += content.length;
  }
}

function chapterOf(code) {
  return code.split('.')[0];
}

function parentOf(code) {
  if (/[0-9][a-z]$/.test(code)) return code.slice(0, -1);
  return code.includes('.') ? chapterOf(code) : '';
}

function sectionHash(code) {
  return `#section-${code}`;
}

function sectionLink(section, className, withNumber = true) {
  const anchor = element('a', className);
  anchor.href = sectionHash(section.class);
  if (withNumber && section.class !== 'Anhang') {
    anchor.append(element('span', 'toc-number', section.class));
  }
  const title = appendText(element('span'), section.zh || section.de);
  title.lang = section.zh ? 'zh-Hans' : 'de';
  anchor.append(title);
  return anchor;
}

function buildToc(sections) {
  for (const chapter of sections.filter(section => !section.class.includes('.'))) {
    const children = sections.filter(section => section !== chapter && chapterOf(section.class) === chapter.class);
    if (!children.length) {
      toc.append(sectionLink(chapter, 'toc-link toc-standalone'));
      continue;
    }
    const group = element('details', 'toc-group');
    const summary = element('summary');
    summary.append(element('span', 'toc-number', `${chapter.class} `));
    const title = appendText(element('span'), chapter.zh || chapter.de);
    title.lang = chapter.zh ? 'zh-Hans' : 'de';
    summary.append(title);
    const list = element('ul');
    for (const section of [chapter, ...children]) {
      if (section === chapter && !section.entries.length) continue;
      const item = element('li');
      const isSubsection = /[a-z]$/.test(section.class);
      const link = sectionLink(section, isSubsection ? 'toc-link subsection' : 'toc-link');
      item.append(link);
      list.append(item);
    }
    group.append(summary, list);
    toc.append(group);
  }
}

function setTocOpen(open) {
  sidebar.classList.toggle('is-open', open);
  tocToggle.setAttribute('aria-expanded', String(open));
}

function selectToc(code) {
  toc.querySelector('[aria-current]')?.removeAttribute('aria-current');
  const link = toc.querySelector(`a[href="${sectionHash(code)}"]`);
  if (!link) return;
  link.setAttribute('aria-current', 'location');
  const group = link.closest('details');
  if (group) group.open = true;
  const bounds = sidebar.getBoundingClientRect();
  const item = link.getBoundingClientRect();
  if (item.top < bounds.top || item.bottom > bounds.bottom) {
    sidebar.scrollTop += item.top - bounds.top - bounds.height / 3;
  }
}

function heading(title, { chapter, german, meta, plain = false } = {}) {
  const header = element('header', 'section-heading');
  const titles = element('div');
  if (chapter) titles.append(appendText(element('p', 'chapter-name'), chapter));
  const h1 = element('h1');
  if (plain) h1.textContent = title;
  else appendText(h1, title);
  titles.append(h1);
  if (german) {
    const original = appendText(element('p', 'german-title'), german);
    original.lang = 'de';
    titles.append(original);
  }
  header.append(titles);
  if (meta) header.append(element('p', 'section-meta', meta));
  return header;
}

function comparison() {
  const table = element('table', 'comparison');
  table.setAttribute('role', 'table');
  table.setAttribute('aria-label', '拉丁语、中文、德语对照');
  const head = table.createTHead();
  head.setAttribute('role', 'rowgroup');
  const row = head.insertRow();
  row.setAttribute('role', 'row');
  for (const label of ['拉丁语', '中文', '德语']) {
    const cell = element('th', '', label);
    cell.scope = 'col';
    cell.setAttribute('role', 'columnheader');
    row.append(cell);
  }
  table.createTBody().setAttribute('role', 'rowgroup');
  return table;
}

function phraseCell(label, lang, className, text, placeholder) {
  const cell = element('td', className);
  cell.setAttribute('role', 'cell');
  const mobileLabel = element('span', 'cell-label', label);
  mobileLabel.setAttribute('aria-hidden', 'true');
  const body = element('div');
  const phrase = element('p', text ? 'phrase' : 'phrase missing');
  if (text) {
    phrase.lang = lang;
    appendText(phrase, text, lang === 'la');
  } else {
    phrase.textContent = placeholder;
  }
  body.append(phrase);
  cell.append(mobileLabel, body);
  return cell;
}

function addNote(entry, actions, tbody) {
  const note = element('tr', 'note-row');
  note.id = `note-${entry.id}`;
  note.hidden = true;
  const cell = note.insertCell();
  cell.colSpan = 3;
  const list = element('dl', 'note-content');
  for (const [label, lang, text] of [['中文脚注', 'zh-Hans', entry.noteZh], ['原书脚注', 'de', entry.note]]) {
    const group = element('div');
    const body = element('dd');
    if (text) {
      body.lang = lang;
      appendText(body, text);
    } else {
      body.append(element('span', 'missing', '中文脚注暂缺'));
    }
    group.append(element('dt', '', label), body);
    list.append(group);
  }
  cell.append(list);
  const toggle = element('button', 'note-toggle', '脚注');
  toggle.type = 'button';
  toggle.setAttribute('aria-controls', note.id);
  toggle.setAttribute('aria-expanded', 'false');
  toggle.addEventListener('click', () => {
    note.hidden = !note.hidden;
    toggle.setAttribute('aria-expanded', String(!note.hidden));
  });
  actions.append(toggle);
  tbody.append(note);
}

function addEntry(tbody, entry, index, sectionsByCode, terms = []) {
  const row = element('tr', index % 2 ? 'entry alt' : 'entry');
  row.id = `entry-${entry.id}`;
  row.tabIndex = -1;
  row.setAttribute('role', 'row');
  const xref = entry.flags.includes('xref');
  const latin = phraseCell('拉丁语', 'la', 'latin', entry.la, '');
  const chinese = phraseCell('中文', 'zh-Hans', 'chinese', entry.zh, xref ? '参见条目指引' : entry.de ? '中文暂缺' : '—');
  const german = phraseCell('德语', 'de', 'german', entry.de, xref ? '—' : '原书无德译');
  row.append(latin, chinese, german);
  tbody.append(row);

  const actions = element('div', 'row-actions');
  const permalink = element('a', 'permalink', `#${entry.id}`);
  permalink.href = `#${row.id}`;
  permalink.setAttribute('aria-label', `第 ${entry.id} 条的链接`);
  actions.append(permalink);
  if (terms.length) {
    for (const phrase of row.querySelectorAll('.phrase[lang]')) highlightMatches(phrase, terms);
    const section = sectionsByCode.get(entry.class);
    actions.append(sectionLink(section, 'permalink', false));
  }
  if (xref) {
    const reference = /\b([IVX]+),\s*(\d+)\b/.exec(entry.la);
    if (reference) {
      const chapter = romanChapters.indexOf(reference[1]) + 1;
      const target = sectionsByCode.get(`${chapter}.${reference[2]}`);
      if (target) {
        const link = element('a', 'permalink', `转到 ${target.class}`);
        link.href = sectionHash(target.class);
        actions.append(link);
      }
    }
  }
  if (entry.note || entry.noteZh) addNote(entry, actions, tbody);
  latin.lastElementChild.append(actions);
}

function sectionNavigation(previous, next) {
  const nav = element('nav', 'section-nav');
  nav.setAttribute('aria-label', '相邻章节');
  for (const [section, direction, label] of [[previous, 'prev', '← 上一节'], [next, 'next', '下一节 →']]) {
    if (!section) continue;
    const link = sectionLink(section, '', false);
    link.rel = direction;
    link.prepend(element('span', '', label));
    nav.append(link);
  }
  return nav;
}

async function initialize() {
  const [source, translations, sections] = await Promise.all(['de.csv', 'zh.csv', 'toc.csv'].map(readCsv));
  const sectionsByCode = new Map(sections.map(section => [section.class, { ...section, entries: [] }]));
  const translationById = new Map(translations.map(row => [row.id, row]));
  const entries = source.map(row => {
    const translation = translationById.get(row.id);
    const zh = translation?.zh || '';
    const section = sectionsByCode.get(row.class);
    if (!section) throw new Error(`目录缺少 ${row.class} 节`);
    const entry = {
      ...row, zh, noteZh: translation?.note_zh || '',
      flags: row.info.split(';'), searchText: searchKey([row.la, zh, row.de].join(' ')),
    };
    section.entries.push(entry);
    return entry;
  });
  const entriesById = new Map(entries.map(entry => [entry.id, entry]));
  const orderedSections = [...sectionsByCode.values()];
  const readable = orderedSections.filter(section => section.entries.length);
  if (!readable.length) throw new Error('没有可显示的短语');
  buildToc(orderedSections);
  let readingHash = sectionHash(readable[0].class);

  function showSection(code, entry) {
    const section = sectionsByCode.get(code) || readable[0];
    document.title = location.hash ? `${section.zh || section.de} · LaPh 拉丁语短语手册` : defaultTitle;
    const chapter = sectionsByCode.get(chapterOf(section.class));
    const index = readable.indexOf(section);
    const title = heading(section.zh || section.de, {
      chapter: chapter !== section ? `第 ${chapter.class} 章 ${chapter.zh || chapter.de} / ${section.class}` : '',
      german: section.zh ? section.de : '',
      meta: `原书第 ${section.page} 页${section.entries.length ? ` · ${section.entries.length} 条` : ''}`,
    });
    if (section.entries.length) {
      const table = comparison();
      section.entries.forEach((row, position) => addEntry(table.tBodies[0], row, position, sectionsByCode));
      view.replaceChildren(title, table, sectionNavigation(readable[index - 1], readable[index + 1]));
    } else {
      const list = element('ul', 'subsections');
      for (const child of orderedSections.filter(row => parentOf(row.class) === section.class)) {
        const item = element('li');
        item.append(sectionLink(child, 'toc-link'));
        list.append(item);
      }
      view.replaceChildren(title, list);
    }
    selectToc(section.class);
    if (entry) {
      const target = document.getElementById(`entry-${entry.id}`);
      target.classList.add('is-target');
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: 'start' });
    } else {
      window.scrollTo(0, 0);
    }
  }

  function showSearch(query) {
    const terms = [...new Set(foldSearchText(query).split(/\s+/u).filter(Boolean))];
    const results = terms.length ? entries.filter(entry => terms.every(term => entry.searchText.includes(term))) : [];
    document.title = '搜索 · LaPh 拉丁语短语手册';
    toc.querySelector('[aria-current]')?.removeAttribute('aria-current');
    const count = `全书共找到 ${results.length} 条`;
    const header = heading(`搜索“${query}”`, { plain: true });
    const actions = element('div', 'search-actions');
    const exit = element('a', 'search-exit', '返回阅读');
    exit.href = history.state?.readingHash || readingHash;
    exit.addEventListener('click', event => {
      if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
        document.querySelector('#reading').focus({ preventScroll: true });
      }
    });
    actions.append(element('p', 'section-meta', count), exit);
    header.append(actions);
    view.replaceChildren(header);
    searchStatus.textContent = `搜索“${query}”。${count}。`;
    window.scrollTo(0, 0);
    if (!results.length) {
      const empty = element('div', 'search-empty');
      empty.append(element('p', '', '全书没有找到匹配的短语。'),
        element('p', 'message', '请检查拼写，或试试更短的关键词。'));
      view.append(empty);
      return;
    }
    const table = comparison();
    view.append(table);
    const more = element('button', 'more');
    more.type = 'button';
    let visible = 0;
    function appendNextPage(moveFocus) {
      const start = visible;
      const end = Math.min(start + searchPageSize, results.length);
      for (; visible < end; visible++) addEntry(table.tBodies[0], results[visible], visible, sectionsByCode, terms);
      more.textContent = `再显示 ${Math.min(searchPageSize, results.length - visible)} 条`;
      if (moveFocus) document.getElementById(`entry-${results[start].id}`).focus();
      if (visible === results.length) more.remove();
    }
    appendNextPage(false);
    if (visible < results.length) {
      more.addEventListener('click', () => appendNextPage(true));
      view.append(more);
    }
  }

  function route(event) {
    const hash = location.hash.slice(1);
    if (event && (hash === 'reading' || hash === 'about')) return;
    setTocOpen(false);
    if (hash.startsWith('search=')) {
      const query = new URLSearchParams(hash).get('search').trim();
      if (query) {
        queryInput.value = query;
        showSearch(query);
        return;
      }
    }
    queryInput.value = '';
    queryInput.setCustomValidity('');
    searchStatus.textContent = '';
    const entry = hash.startsWith('entry-') ? entriesById.get(hash.slice(6)) : undefined;
    const code = entry?.class || (hash.startsWith('section-') ? hash.slice(8) : '');
    readingHash = entry ? `#entry-${entry.id}` : sectionHash(sectionsByCode.has(code) ? code : readable[0].class);
    showSection(code, entry);
    if (hash === 'about' || hash === 'reading') document.getElementById(hash).scrollIntoView();
  }

  search.addEventListener('submit', event => {
    event.preventDefault();
    const query = queryInput.value.trim();
    if (!query) {
      queryInput.setCustomValidity('请输入搜索关键词。');
      queryInput.reportValidity();
      return;
    }
    const hash = `#${new URLSearchParams({ search: query })}`;
    if (location.hash !== hash) {
      const returnHash = location.hash.startsWith('#search=') ? history.state?.readingHash || readingHash : readingHash;
      history.pushState({ readingHash: returnHash }, '', hash);
    }
    route();
  });
  toc.addEventListener('click', event => {
    if (!event.target.closest('a') || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    setTocOpen(false);
    document.querySelector('#reading').focus({ preventScroll: true });
  });
  window.addEventListener('hashchange', route);
  queryInput.disabled = false;
  search.querySelector('button').disabled = false;
  route();
}

queryInput.addEventListener('input', () => queryInput.setCustomValidity(''));
tocToggle.addEventListener('click', () => setTocOpen(!sidebar.classList.contains('is-open')));
sidebar.addEventListener('keydown', event => {
  if (event.key === 'Escape' && sidebar.classList.contains('is-open')) {
    setTocOpen(false);
    tocToggle.focus();
  }
});
document.querySelector('.skip').addEventListener('click', event => {
  event.preventDefault();
  document.querySelector('#reading').focus();
});
initialize().catch(error => {
  const guidance = location.protocol === 'file:' ? '请通过本地 HTTP 服务打开此页。' : error.message;
  const message = element('p', 'message', `无法读取短语和目录。${guidance}`);
  message.setAttribute('role', 'alert');
  view.replaceChildren(message);
});
