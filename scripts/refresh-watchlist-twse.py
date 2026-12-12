"""Build a sparse TWSE close history for the dashboard's six return periods."""
import calendar
import concurrent.futures
import datetime as dt
import json
import math
from pathlib import Path
import urllib.request

OUTPUT = Path(__file__).resolve().parents[1] / 'dist/data/watchlist-twse.json'
LATEST = 'https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL'
HISTORY = 'https://www.twse.com.tw/rwd/en/afterTrading/MI_INDEX'


def request(url):
    with urllib.request.urlopen(url, timeout=25) as response:
        return json.load(response)


def price(value):
    try:
        parsed = float(str(value).replace(',', ''))
        return parsed if math.isfinite(parsed) and parsed > 0 else None
    except ValueError:
        return None


def month_offset(date, offset):
    year, month = divmod(date.year * 12 + date.month - 1 - offset, 12)
    month += 1
    return dt.date(year, month, min(date.day, calendar.monthrange(year, month)[1]))


def historical(target, cached):
    for lag in range(8):
        day = target - dt.timedelta(days=lag)
        if day.weekday() >= 5:
            continue
        iso = day.isoformat()
        if iso in cached:
            return iso, cached[iso]
        value = day.strftime('%Y%m%d')
        payload = request(f'{HISTORY}?date={value}&type=ALLBUT0999&response=json')
        if payload.get('stat') != 'OK':
            message = str(payload.get('stat', '')).lower()
            if any(marker in message for marker in ('no data', '沒有', '查無', 'not found')):
                continue
            raise ValueError('TWSE history reported an error for ' + iso)
        if payload.get('date') != value:
            raise ValueError('TWSE report date mismatch for ' + iso)
        for table in payload.get('tables', []):
            fields = table.get('fields') or []
            if 'Security Code' in fields and 'Closing Price' in fields:
                code, close = fields.index('Security Code'), fields.index('Closing Price')
                stocks = {row[code]: p for row in table['data'] if (p := price(row[close])) is not None}
                if stocks:
                    return iso, stocks
        raise ValueError('TWSE quote table missing for ' + iso)
    return None


def main():
    rows = request(LATEST)
    dates = {r['Date'] for r in rows}
    if len(dates) != 1:
        raise ValueError('Mixed TWSE trading dates')
    roc = dates.pop()
    latest = dt.date(int(roc[:-4]) + 1911, int(roc[-4:-2]), int(roc[-2:]))
    cached = json.loads(OUTPUT.read_text())['days'] if OUTPUT.exists() else {}
    if cached and latest.isoformat() < max(cached):
        raise ValueError('TWSE latest trading date regressed')
    days = {latest.isoformat(): {r['Code']: p for r in rows if (p := price(r['ClosingPrice'])) is not None}}
    if len(days[latest.isoformat()]) < 500:
        raise ValueError('TWSE closing snapshot incomplete')
    targets = [latest - dt.timedelta(days=7), *(month_offset(latest, m) for m in (1, 3, 6, 12)), dt.date(latest.year - 1, 12, 31)]
    # Keep the prior close independently for daily change.
    targets.append(latest - dt.timedelta(days=1))
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(historical, target, cached): target for target in set(targets)}
        for future, target in futures.items():
            try:
                item = future.result()
                if item:
                    days[item[0]] = item[1]
                else:
                    failures.append(target.isoformat())
            except (OSError, ValueError) as error:
                failures.append(target.isoformat())
                print(f'{target}: {error}')
    if failures and cached:
        raise RuntimeError('TWSE history incomplete; previous snapshot retained: ' + ', '.join(failures))
    payload = {'source': 'TWSE', 'basis': 'raw', 'asOf': latest.isoformat(), 'missingTargets': sorted(failures), 'days': days}
    temp = OUTPUT.with_suffix('.tmp')
    temp.write_text(json.dumps(payload, separators=(',', ':'), ensure_ascii=False) + '\n', encoding='utf-8')
    temp.replace(OUTPUT)
    print(f'TWSE {latest} / {len(days)} snapshots / missing: {failures}')


if __name__ == '__main__':
    main()
