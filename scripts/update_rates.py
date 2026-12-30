#!/usr/bin/env python3
"""Fetches CBR (RUB per INR) and market AED->INR, writes rates.json. Run by GitHub Actions."""
import json, re, sys, urllib.request, datetime

OUT = sys.argv[1] if len(sys.argv) > 1 else 'rates.json'
MARKUP = 0.05        # UAE: top-up from a bank account or with own USDT
MARKUP_CASH = 0.05   # UAE: top-up with cash. The same for every method since 30.12.2026; the bot shows one rate when the two are equal
UA = {'User-Agent': 'Mozilla/5.0 (compatible; BarkatRates/1.0)'}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()

try:
    prev = json.load(open(OUT))
except Exception:
    prev = {}
out = dict(prev)
out['updated'] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

# CBR: rate valid today in Moscow
msk = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)
try:
    xml = get('https://www.cbr.ru/scripts/XML_daily.asp?date_req=' + msk.strftime('%d/%m/%Y')).decode('latin-1')
    d = re.search(r'<ValCurs[^>]*Date="(\d{2})\.(\d{2})\.(\d{4})"', xml).groups()
    block = next(b for b in xml.split('<Valute') if '<CharCode>INR</CharCode>' in b)
    nominal = int(re.search(r'<Nominal>(\d+)</Nominal>', block).group(1))
    value = float(re.search(r'<Value>([\d,\.]+)</Value>', block).group(1).replace(',', '.'))
    rub = value / nominal
    old = prev.get('ru', {}).get('rub_per_inr')
    if old and abs(rub / old - 1) > 0.15:
        print('RU jump > 15%, keeping previous', old, rub)
    else:
        out['ru'] = {'source': 'Central Bank of Russia', 'date': f'{d[2]}-{d[1]}-{d[0]}', 'rub_per_inr': round(rub, 6), 'inr_per_rub': round(1 / rub, 6)}
except Exception as ex:
    print('CBR failed:', ex)

# AED -> INR market (free, no key; ExchangeRate-API asks for attribution)
try:
    j = json.loads(get('https://open.er-api.com/v6/latest/AED'))
    inr = float(j['rates']['INR'])
    assert 10 < inr < 60
    out['ae'] = {'source': 'Exchange Rate API (market)', 'date': msk.strftime('%Y-%m-%d'), 'inr_per_aed_market': round(inr, 4), 'barkat_markup': MARKUP, 'inr_per_aed_barkat': round(inr * (1 + MARKUP), 4),
                 'barkat_markup_cash': MARKUP_CASH, 'inr_per_aed_barkat_cash': round(inr * (1 + MARKUP_CASH), 4)}
except Exception as ex:
    print('AED failed:', ex)

json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
