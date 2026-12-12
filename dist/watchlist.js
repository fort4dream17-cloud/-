const displayNames = {
  "000120:KRX": "CJ대한통운",
  "000270:KRX": "기아",
  "000660:KRX": "SK하이닉스",
  "000810:KRX": "삼성화재",
  "002594:SHE": "BYD",
  "003670:KRX": "포스코퓨처엠",
  "005380:KRX": "현대차",
  "005490:KRX": "POSCO홀딩스",
  "005930:KRX": "삼성전자",
  "006400:KRX": "삼성SDI",
  "009420:KRX": "한올바이오파마",
  "009540:KRX": "HD한국조선해양",
  "010120:KRX": "LS ELECTRIC",
  "010140:KRX": "삼성중공업",
  "010950:KRX": "S-Oil",
  "011200:KRX": "HMM",
  "012330:KRX": "현대모비스",
  "012450:KRX": "한화에어로스페이스",
  "015760:KRX": "한국전력",
  "017670:KRX": "SK텔레콤",
  "030200:KRX": "KT",
  "032640:KRX": "LG유플러스",
  "034020:KRX": "두산에너빌리티",
  "035420:KRX": "네이버",
  "035720:KRX": "카카오",
  "042660:KRX": "한화오션",
  "042700:KRX": "한미반도체",
  "047810:KRX": "한국항공우주",
  "051910:KRX": "LG화학",
  "052690:KRX": "한전기술",
  "055550:KRX": "신한지주",
  "062040:KRX": "산일전기",
  "064350:KRX": "현대로템",
  "064550:KOSDAQ": "바이오니아",
  "068270:KRX": "셀트리온",
  "068760:KOSDAQ": "셀트리온제약",
  "0700:HKG": "텐센트",
  "071970:KRX": "HD현대마린엔진",
  "079550:KRX": "LIG넥스원",
  "082740:KRX": "HJ중공업",
  "086280:KRX": "현대글로비스",
  "086520:KOSDAQ": "에코프로",
  "096770:KRX": "SK이노베이션",
  "098460:KOSDAQ": "고영",
  "0992:HKG": "레노버",
  "103590:KRX": "일진전기",
  "105560:KRX": "KB금융",
  "108490:KOSDAQ": "로보티즈",
  "128940:KRX": "한미약품",
  "145020:KOSDAQ": "휴젤",
  "196170:KOSDAQ": "알테오젠",
  "207940:KRX": "삼성바이오로직스",
  "2308:TPE": "델타전자",
  "2317:TPE": "홍하이정밀",
  "2330:TPE": "TSMC",
  "237690:KOSDAQ": "에스티팜",
  "2382:TPE": "콴타컴퓨터",
  "2454:TPE": "미디어텍",
  "247540:KOSDAQ": "에코프로비엠",
  "267260:KRX": "HD현대일렉트릭",
  "272210:KRX": "한화시스템",
  "277810:KOSDAQ": "레인보우로보틱스",
  "285A:TYO": "키옥시아",
  "298040:KRX": "효성중공업",
  "300750:SHE": "CATL",
  "319400:KOSDAQ": "현대무벡스",
  "326030:KRX": "SK바이오팜",
  "329180:KRX": "HD현대중공업",
  "373220:KRX": "LG에너지솔루션",
  "3896:HKG": "킹소프트 클라우드",
  "4063:TYO": "신에츠화학",
  "454910:KRX": "두산로보틱스",
  "601138:SHA": "폭스콘 산업인터넷",
  "6501:TYO": "히타치",
  "6503:TYO": "미쓰비시전기",
  "6669:TPE": "위윈",
  "6701:TYO": "NEC",
  "6702:TYO": "후지쯔",
  "6857:TYO": "어드반테스트",
  "7011:TYO": "미쓰비시중공업",
  "7203:TYO": "도요타",
  "8035:TYO": "도쿄일렉트론",
  "9988:HKG": "알리바바",
  "ABBN:SWX": "ABB",
  "ABBV:NYSE": "애브비",
  "AIR:EPA": "에어버스",
  "AMAT:NASDAQ": "어플라이드 머티어리얼즈",
  "AMD:NASDAQ": "AMD",
  "AMGN:NASDAQ": "암젠",
  "AMT:NYSE": "아메리칸 타워",
  "AMZN:NASDAQ": "아마존",
  "ANET:NYSE": "아리스타 네트웍스",
  "APH:NYSE": "암페놀",
  "ARM:NASDAQ": "암 홀딩스",
  "ASML:AMS": "ASML",
  "AVGO:NASDAQ": "브로드컴",
  "AZN:LON": "아스트라제네카",
  "BA:LON": "BAE 시스템즈",
  "BA:NYSE": "보잉",
  "BE:NYSE": "블룸에너지",
  "BRK.B:NYSE": "버크셔 해서웨이",
  "CAT:NYSE": "캐터필러",
  "CCO:TSE": "카메코",
  "CEG:NASDAQ": "콘스텔레이션 에너지",
  "CLS:TSE": "셀레스티카",
  "COHR:NYSE": "코히런트",
  "COST:NASDAQ": "코스트코",
  "CRM:NYSE": "세일즈포스",
  "CRWV:NASDAQ": "코어위브",
  "CSCO:NASDAQ": "시스코",
  "CVX:NYSE": "셰브런",
  "DELL:NYSE": "델 테크놀로지스",
  "DHR:NYSE": "다나허",
  "DLR:NYSE": "디지털 리얼티",
  "DUK:NYSE": "듀크 에너지",
  "ENR:ETR": "지멘스 에너지",
  "EQIX:NASDAQ": "에퀴닉스",
  "FDX:NYSE": "페덱스",
  "GE:NYSE": "GE 에어로스페이스",
  "GEV:NYSE": "GE 베르노바",
  "GILD:NASDAQ": "길리어드 사이언스",
  "GM:NASDAQ": "제너럴 모터스",
  "GOOG:NASDAQ": "알파벳",
  "HPE:NYSE": "휴렛팩커드 엔터프라이즈",
  "INTC:NASDAQ": "인텔",
  "JNJ:NYSE": "존슨앤드존슨",
  "JPM:NYSE": "JP모건 체이스",
  "KLAC:NASDAQ": "KLA",
  "KO:NYSE": "코카콜라",
  "LITE:NASDAQ": "루멘텀",
  "LLY:NYSE": "일라이릴리",
  "LMT:NYSE": "록히드마틴",
  "LONN:SWX": "론자",
  "LRCX:NASDAQ": "램리서치",
  "MA:NYSE": "마스터카드",
  "META:NASDAQ": "메타",
  "MRNA:NASDAQ": "모더나",
  "MRVL:NASDAQ": "마벨 테크놀로지",
  "MSFT:NASDAQ": "마이크로소프트",
  "MU:NASDAQ": "마이크론",
  "NBIS:NASDAQ": "네비우스",
  "NEE:NYSE": "넥스트에라 에너지",
  "NFLX:NASDAQ": "넷플릭스",
  "NOVN:SWX": "노바티스",
  "NOVO-B:CPH": "노보 노디스크",
  "NVDA:NASDAQ": "엔비디아",
  "ORCL:NYSE": "오라클",
  "PFE:NYSE": "화이자",
  "PLTR:NASDAQ": "팔란티어",
  "QCOM:NASDAQ": "퀄컴",
  "REGN:NASDAQ": "리제네론",
  "RHM:ETR": "라인메탈",
  "RIO:LON": "리오틴토",
  "RO:SWX": "로슈",
  "RR:LON": "롤스로이스",
  "RTX:NYSE": "RTX",
  "RWE:ETR": "RWE",
  "SHEL:LON": "셸",
  "SMCI:NASDAQ": "슈퍼마이크로",
  "SNDK:NASDAQ": "샌디스크",
  "SU:EPA": "슈나이더 일렉트릭",
  "TMO:NYSE": "써모피셔 사이언티픽",
  "TMUS:NASDAQ": "T모바일",
  "TSLA:NASDAQ": "테슬라",
  "UNP:NYSE": "유니언 퍼시픽",
  "V:NYSE": "비자",
  "VRT:NYSE": "버티브",
  "VRTX:NASDAQ": "버텍스 파마슈티컬스",
  "VST:NYSE": "비스트라",
  "VZ:NYSE": "버라이즌",
  "WMT:NASDAQ": "월마트",
  "XOM:NYSE": "엑슨모빌"
};

const ticker = row => row.key.split(':')[0];
const companyLabel = row => (displayNames[row.key] || row.name) + ' (' + ticker(row) + ')';

const storageKey = 'jh-global-watchlist-v1';
const pageSize = 40;
const periods = ['week', 'month', 'quarter', 'halfYear', 'year', 'ytd'];

function withReturns(row) {
  if (!Array.isArray(row.closes)) return row;
  const closes = new Map();
  for (const observation of row.closes) {
    if (typeof observation?.date !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(observation.date) ||
        !numeric(observation.close) || observation.close <= 0) continue;
    const date = new Date(observation.date + 'T00:00:00Z');
    if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== observation.date) continue;
    closes.set(observation.date, observation.close);
  }
  const series = [...closes].sort(([a], [b]) => a.localeCompare(b));
  if (series.length < 2) return row;
  const [date, close] = series.at(-1);
  const end = new Date(date + 'T00:00:00Z');
  const year = end.getUTCFullYear(), month = end.getUTCMonth(), day = end.getUTCDate();
  const monthsBack = months => new Date(Date.UTC(year, month - months,
    Math.min(day, new Date(Date.UTC(year, month - months + 1, 0)).getUTCDate())));
  const targets = [
    new Date(Date.UTC(year, month, day - 7)), monthsBack(1), monthsBack(3),
    monthsBack(6), monthsBack(12), new Date(Date.UTC(year - 1, 11, 31))
  ];
  const result = { ...row, returnDate: date };
  for (const [index, period] of periods.entries()) {
    const target = targets[index];
    const basis = series.findLast(([date]) => date <= target.toISOString().slice(0, 10));
    const age = basis ? (target - new Date(basis[0] + 'T00:00:00Z')) / 86400000 : Infinity;
    result[period] = age <= 7 ? close / basis[1] - 1 : null;
  }
  return result;
}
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
      row.append(element('span', companyLabel(company)), element('span', percent(company.day), company.day > 0 ? 'gain' : company.day < 0 ? 'loss' : ''));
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
    (!query || [displayNames[row.key], row.name, row.key, row.alias].some(value => String(value ?? '').toLowerCase().includes(query)))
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
    const link = element('a', companyLabel(row));
    link.href = 'https://www.google.com/finance/quote/' + encodeURIComponent(row.key);
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    identity.append(link, element('small', row.key.split(':')[1]));
    tr.append(identity, element('td', row.country), element('td', numeric(row.cap) ? number.format(row.cap / 1e9) : 'N/A'));
    for (const metric of ['day', ...periods]) tr.append(element('td', percent(row[metric]), row[metric] > 0 ? 'gain' : row[metric] < 0 ? 'loss' : ''));
    tr.append(element('td', (row.quoteTime || 'N/A') + (row.returnDate ? ' · 수익률 ' + row.returnDate + (row.returnSource ? ' · ' + row.returnSource : '') : '')));
    return tr;
  }));
  if (!hits.length) {
    const message = element('td', '검색 조건과 일치하는 종목이 없습니다.');
    message.colSpan = 11;
    fields.rows.insertRow().append(message);
  }
}

function refresh() {
  page = 0;
  renderRows();
}

function load(input) {
  const valid = validate(input);
  sourceLedger = valid;
  historyInput.disabled = false;
  data = { ...valid, companies: valid.companies.map(withReturns) };
  fields.status.textContent = data.asOf + ' 기준 스냅샷 · ' + data.companies.length + '개 기업 · 시총은 조회 스냅샷';
  options(fields.sector,'전체 섹터',data.sectors);
  options(fields.country,'전체 국가',[...new Set(data.companies.map(row => row.country))].sort((a,b) => a.localeCompare(b,'ko')));
  fields.content.hidden = false;
  renderCards();
  applyHistory();
}

const historyInput = byId('watch-history');
const historyStatus = byId('watch-history-status');
let sourceLedger;
let history = new Map();
let publicHistory = {};

function parseHistory(text) {
  const [header, ...lines] = text.replace(/^\uFEFF/, '').trim().split(/\r?\n/);
  if (header !== 'key,date,close') throw new Error('CSV 첫 줄은 key,date,close여야 합니다.');
  const result = new Map();
  for (const [index, line] of lines.entries()) {
    if (!line.trim()) continue;
    const [rawKey, date, price, extra] = line.split(',').map(value => value.trim().replace(/^"([^"]*)"$/, '$1'));
    const key = rawKey.toUpperCase();
    const close = Number(price);
    const timestamp = new Date(date + 'T00:00:00Z');
    if (extra !== undefined || !/^[A-Z0-9.%&_-]+:[A-Z0-9]+$/.test(key) ||
        !/^\d{4}-\d{2}-\d{2}$/.test(date || '') || !numeric(timestamp.getTime()) ||
        timestamp.toISOString().slice(0, 10) !== date || !numeric(close) || close <= 0) {
      throw new Error('CSV ' + (index + 2) + '행의 티커, 날짜 또는 종가를 확인하세요.');
    }
    if (!result.has(key)) result.set(key, new Map());
    result.get(key).set(date, close);
  }
  return result;
}

function csvRows(text) {
  const rows = [];
  let row = [], field = '', quoted = false;
  const input = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < input.length; i++) {
    const char = input[i];
    if (char === '"') {
      if (quoted && input[i + 1] === '"') { field += '"'; i++; }
      else quoted = !quoted;
    } else if (char === ',' && !quoted) {
      row.push(field); field = '';
    } else if (char === '\n' && !quoted) {
      row.push(field.replace(/\r$/, '')); rows.push(row); row = []; field = '';
    } else field += char;
  }
  if (quoted) throw new Error('CSV의 따옴표가 닫히지 않았습니다.');
  if (field || row.length) rows.push([...row, field.replace(/\r$/, '')]);
  return rows;
}

function importSingleListing(header, rows, filename) {
  const match = filename.match(/^([A-Z0-9.%&_-]+)__([A-Z0-9]+)\.csv$/i);
  if (!match) throw new Error('개별 종목 CSV 파일명은 티커__거래소.csv 형식이어야 합니다.');
  const key = (match[1] + ':' + match[2]).toUpperCase();
  const columns = header.map(label => label.trim().toLowerCase());
  const dateIndex = columns.indexOf('date');
  const priceIndex = ['close/last','close','closing price'].map(label => columns.indexOf(label)).find(index => index >= 0);
  if (dateIndex < 0 || priceIndex === undefined) throw new Error('CSV에 Date와 Close 또는 Close/Last 열이 필요합니다.');
  const records = ['key,date,close'];
  for (const row of rows) {
    if (!row.some(value => value.trim())) continue;
    let date = (row[dateIndex] ?? '').trim();
    const usDate = date.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (usDate && columns[priceIndex] === 'close/last') {
      date = usDate[3] + '-' + usDate[1].padStart(2,'0') + '-' + usDate[2].padStart(2,'0');
    }
    const close = (row[priceIndex] ?? '').trim().replace(/^\$/, '').replace(/,/g, '');
    records.push([key,date,close].join(','));
  }
  if (records.length === 1) throw new Error('개별 종목 파일에 종가가 없습니다.');
  return parseHistory(records.join('\n'));
}

function normalizeHistory(text, filename = '') {
  const firstLine = text.replace(/^\uFEFF/, '').split(/\r?\n/, 1)[0];
  if (firstLine === 'key,date,close') return parseHistory(text);
  const [header, ...rows] = csvRows(text);
  const columns = ['TradDt', 'Src', 'Sgmt', 'FinInstrmTp', 'TckrSymb', 'SctySrs', 'ClsPric'];
  const indices = columns.map(column => header?.indexOf(column) ?? -1);
  if (indices.includes(-1)) return importSingleListing(header ?? [], rows, filename);
  const records = ['key,date,close'];
  for (const row of rows) {
    const [date, source, segment, type, ticker, series, close] = indices.map(index => row[index]);
    if (source !== 'NSE' || segment !== 'CM' || type !== 'STK' || series !== 'EQ' || !close?.trim()) continue;
    if (!ticker || !/^[A-Z0-9.%&_-]+$/.test(ticker)) continue;
    if (Number(close) > 0) records.push(ticker + ':NSE,' + date + ',' + close);
  }
  if (records.length === 1) throw new Error('NSE 파일에서 정규 주식 종가를 찾지 못했습니다.');
  return parseHistory(records.join('\n'));
}

function applyHistory() {
  if (!sourceLedger) return;
  let matched = 0;
  data.companies = sourceLedger.companies.map(row => {
    const prices = history.get(row.key);
    if (!prices && !row.closes?.length) {
      const [ticker, exchange] = row.key.split(':');
      const krx = ['KRX', 'KOSDAQ'].includes(exchange);
      const bars = krx ? publicHistory.krx?.stocks?.[ticker] : exchange === 'TPE'
        ? Object.entries(publicHistory.twse?.days ?? {}).map(([date, stocks]) => [date, stocks[ticker]]) : null;
      const closes = bars?.filter(([, close]) => numeric(close) && close > 0).map(([date, close]) => ({date, close}));
      if (closes?.length) {
        matched++;
        return withReturns({...row, closes, returnSource: krx ? 'KRX 원종가' : 'TWSE 원종가'});
      }
    }
    if (!prices) return withReturns(row);
    matched++;
    const closes = Array.from(prices, ([date, close]) => ({ date, close }));
    return withReturns({ ...row, closes, returnSource: 'CSV 종가' });
  });
  const available = data.companies.filter(row => periods.some(period => numeric(row[period]))).length;
  historyStatus.textContent = '과거 종가 연결 ' + matched + '개 · 기간 수익률 표시 ' + available + '개';
  renderCards();
  refresh();
}

function historyStorage(mode, text) {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('jh-global-watchlist-history', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('files');
    request.onerror = () => reject(request.error);
    request.onsuccess = () => {
      const db = request.result;
      const tx = db.transaction('files', mode);
      const store = tx.objectStore('files');
      const operation = mode === 'readwrite' ? store.put(text, 'closes') : store.get('closes');
      tx.oncomplete = () => { db.close(); resolve(operation.result); };
      tx.onabort = () => { db.close(); reject(tx.error); };
    };
  });
}

historyInput.onchange = async () => {
  const files = Array.from(historyInput.files);
  if (!files.length) return;
  historyInput.disabled = true;
  try {
    const selected = new Set(sourceLedger.companies.map(row => row.key));
    const next = new Map();
    for (const file of files) {
      for (const [key, prices] of normalizeHistory(await file.text(), file.name)) {
        if (!selected.has(key)) continue;
        if (!next.has(key)) next.set(key, new Map());
        for (const [date, close] of prices) next.get(key).set(date, close);
      }
    }
    if (!sourceLedger.companies.some(row => next.has(row.key))) throw new Error('원장과 일치하는 거래소·티커가 없습니다.');
    for (const [key, prices] of next) {
      if (!history.has(key)) history.set(key, new Map());
      for (const [date, close] of prices) history.get(key).set(date, close);
    }
    applyHistory();
    const records = ['key,date,close'];
    for (const [key, prices] of history) for (const [date, close] of prices) records.push([key,date,close].join(','));
    try { await historyStorage('readwrite', records.join('\n')); }
    catch { historyStatus.textContent += ' · 브라우저 저장 실패 (현재 화면에만 표시)'; }
  } catch (error) {
    historyStatus.textContent = error.message;
  } finally {
    historyInput.value = '';
    historyInput.disabled = false;
  }
};

historyStorage('readonly').then(text => {
  if (text && !history.size && !historyInput.disabled) {
    history = parseHistory(text);
    applyHistory();
  } else if (text && !sourceLedger) {
    history = parseHistory(text);
  }
}).catch(() => {});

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

if (location.protocol === 'https:' || location.protocol === 'http:') {
  Promise.allSettled(Object.entries({krx:'index-price-history.json', twse:'watchlist-twse.json'}).map(async ([market, path]) => {
    const response = await fetch(new URL('data/' + path, location.href));
    if (!response.ok) throw new Error(market + ' close history unavailable');
    publicHistory[market] = await response.json();
  })).then(() => applyHistory());
}
