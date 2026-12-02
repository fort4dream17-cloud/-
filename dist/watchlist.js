const storageKey = 'jh-global-watchlist-v1';
const pageSize = 40;
const byId = id => document.getElementById(id);
const fields = Object.fromEntries(['file', 'status', 'content', 'sectors', 'sector', 'country', 'query', 'sort', 'rows', 'count', 'prev', 'next', 'page', 'detail'].map(id => [id, byId('watch-' + id)]));
const number = new Intl.NumberFormat('ko-KR', { maximumFractionDigits: 2 });
let data;
let page = 0;

const numeric = value => typeof value === 'number' && Number.isFinite(value);
const percent = value => numeric(value) ? (value > 0 ? '+' : '') + number.format(value * 100) + '%' : 'N/A';

function element(tag, label, className) {
  const node = document.createElement(tag);
  node.textContent = label;
  if (className) node.className = className;
  return node;
}

function validate(input) {
  if (input?.version !== 1 || typeof input.asOf !== 'string' || !Array.isArray(input.sectors) || !Array.isArray(input.companies)) throw new Error('지원되는 관심종목 JSON 파일을 선택하세요.');
  const sectors = new Set(input.sectors);
  const ids = new Set();
  for (const row of input.companies) {
    if (!row || !/^[A-Z0-9.%&_-]+:[A-Z0-9]+$/.test(row.key) || ids.has(row.key) ||
        typeof row.name !== 'string' || typeof row.country !== 'string' || !Array.isArray(row.sectors) ||
        row.sectors.some(sector => !sectors.has(sector))) throw new Error('원장에 잘못된 종목 또는 섹터 정보가 있습니다.');
    ids.add(row.key);
  }
  return input;
}

function ranked(rows, metric) {
  return [...rows].sort((a, b) => {
    const av = numeric(a[metric]) ? a[metric] : -Infinity;
    const bv = numeric(b[metric]) ? b[metric] : -Infinity;
    return av === bv ? a.name.localeCompare(b.name) : bv - av;
  });
}

function options(select, label, values) {
  select.replaceChildren(new Option(label, ''), ...values.map(value => new Option(value, value)));
}

function renderCards() {
  fields.sectors.replaceChildren(...data.sectors.map(sector => {
    const candidates = data.companies.filter(row => row.sectors.includes(sector) && numeric(row.cap));
    const button = element('button', '', 'watch-sector-card');
    button.type = 'button';
    const rows = element('div', '', 'watch-sector-rows');
    for (const company of ranked(candidates, 'cap').slice(0, 3)) {
      const row = element('span', '', 'watch-sector-row');
      row.append(element('span', company.name), element('span', percent(company.day), company.day > 0 ? 'gain' : company.day < 0 ? 'loss' : ''));
      rows.append(row);
    }
    if (!rows.childElementCount) rows.append(element('span', '시총 자료 없음'));
    button.append(element('strong', sector), rows);
    button.onclick = () => {
      fields.sector.value = sector;
      fields.country.value = '';
      fields.query.value = '';
      fields.sort.value = 'cap';
      refresh();
      fields.detail.scrollIntoView({block:'start'});
      fields.sector.focus({preventScroll:true});
    };
    return button;
  }));
}

function renderRows() {
  const query = fields.query.value.trim().toLowerCase();
  const hits = ranked(data.companies.filter(row =>
    (!fields.sector.value || row.sectors.includes(fields.sector.value)) &&
    (!fields.country.value || row.country === fields.country.value) &&
    (!query || [row.name, row.key, row.alias].some(value => String(value ?? '').toLowerCase().includes(query)))
  ), fields.sort.value);
  const pages = Math.max(1, Math.ceil(hits.length / pageSize));
  page = Math.min(page, pages - 1);
  fields.count.textContent = hits.length + '개 기업';
  fields.page.textContent = (page + 1) + ' / ' + pages;
  fields.prev.disabled = page === 0;
  fields.next.disabled = page + 1 >= pages;
  fields.rows.replaceChildren(...hits.slice(page * pageSize,(page + 1) * pageSize).map(row => {
    const tr = element('tr', '');
    const identity = element('td', '');
    const link = element('a', row.name);
    link.href = 'https://www.google.com/finance/quote/' + encodeURIComponent(row.key);
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    identity.append(link, element('small', row.key));
    tr.append(identity, element('td', row.country), element('td', numeric(row.cap) ? number.format(row.cap / 1e9) : 'N/A'));
    for (const metric of ['day','week','month']) tr.append(element('td', percent(row[metric]), row[metric] > 0 ? 'gain' : row[metric] < 0 ? 'loss' : ''));
    tr.append(element('td', row.quoteTime || 'N/A'));
    return tr;
  }));
  if (!hits.length) {
    const message = element('td', '검색 조건과 일치하는 종목이 없습니다.');
    message.colSpan = 7;
    fields.rows.insertRow().append(message);
  }
}

function refresh() {
  page = 0;
  renderRows();
}

function load(input) {
  data = validate(input);
  fields.status.textContent = data.asOf + ' 기준 스냅샷 · ' + data.companies.length + '개 기업 · 자동 갱신 미연결';
  options(fields.sector,'전체 섹터',data.sectors);
  options(fields.country,'전체 국가',[...new Set(data.companies.map(row => row.country))].sort((a,b) => a.localeCompare(b,'ko')));
  fields.content.hidden = false;
  renderCards();
  refresh();
}

fields.file.onchange = async () => {
  const file = fields.file.files[0];
  if (!file) return;
  try {
    const input = JSON.parse(await file.text());
    load(input);
    try { localStorage.setItem(storageKey, JSON.stringify(input)); }
    catch { fields.status.textContent += ' · 브라우저 저장 실패 (현재 화면에만 표시)'; }
  } catch (error) {
    fields.status.textContent = error.message;
  } finally { fields.file.value = ''; }
};
for (const field of ['sector','country','sort']) fields[field].onchange = refresh;
fields.query.oninput = refresh;
fields.prev.onclick = () => { page--; renderRows(); };
fields.next.onclick = () => { page++; renderRows(); };
try {
  const saved = localStorage.getItem(storageKey);
  if (saved) load(JSON.parse(saved));
} catch {
  fields.status.textContent = '저장된 원장을 읽을 수 없습니다. JSON 파일을 다시 불러오세요.';
}
