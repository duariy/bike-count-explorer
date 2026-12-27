"""Gets the bike counts and the weather from the City of Edmonton and writes data/rides.js.

Run: python3 build/build_rides.py

Two datasets, both open and neither needing a key:
  tq23-qn4m  Bike and Pedestrian Counts (Eco Counter), every 15 minutes since 2018
  s4ws-tdws  Weather Data (Daily) - Environment Canada

The 15-minute rows come to about 11 million, which is far more than this page
needs, so the daily totals are worked out by the city's own servers and only
those come down the wire. That keeps the build to a couple of minutes.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import analysis as a  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
API = 'https://data.edmonton.ca/resource/'
AGENT = 'bike-count-explorer-build (+https://github.com/duariy/bike-count-explorer)'
STATION = 'EDMONTON BLATCHFORD'   # the city centre station, running every day since 2000

COUNTS = """SELECT date_trunc_ymd(log_timestamp) AS d, counter_location_description AS loc,
  sum(total_cyclist_count) AS bikes, count(*) AS rows,
  avg(latitude) AS lat, avg(longitude) AS lon
  GROUP BY d, loc ORDER BY d LIMIT 400000"""

WEATHER = f"""SELECT date AS d, mean_temperature_c AS t, total_precipitation_mm AS mm
  WHERE station_name='{STATION}' AND date > '2018-01-01' ORDER BY d LIMIT 20000"""


def get(dataset, query):
    url = API + dataset + '.json?$query=' + urllib.parse.quote(' '.join(query.split()))
    for wait in (3, 10, 0):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': AGENT})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:   # the portal rate-limits in bursts; wait and try again
            err = e
            print(f'  {type(e).__name__}, retrying in {wait}s', file=sys.stderr)
            time.sleep(wait)
    raise err


def main():
    print('counts...', flush=True)
    raw = get('tq23-qn4m', COUNTS)
    print(f'  {len(raw):,} counter-days')

    print('weather...', flush=True)
    wx = get('s4ws-tdws', WEATHER)
    temps = a.clean_temperatures(wx)
    rain = {}
    for r in wx:
        day = str(r.get('d') or '')[:10]
        if day in temps:
            try:
                rain[day] = float(r.get('mm') or 0)
            except ValueError:
                pass
    print(f'  {len(temps):,} usable days of the {len(wx):,} in the file')

    days = a.valid_days(raw)
    dropped = len(raw) - len(days)
    keep = set(a.bike_counters(days))
    where = {}
    for r in raw:
        try:
            where[r['loc']] = (float(r['lat']), float(r['lon']))
        except (KeyError, TypeError, ValueError):
            pass

    per, wet = {}, {}
    for day, loc, bikes in days:
        t = temps.get(day)
        if t is None or loc not in keep:
            continue
        per.setdefault(loc, []).append((t, bikes))
        wet.setdefault(loc, []).append((t, rain.get(day, 0), bikes))

    members = a.panel(per)
    city = a.city_curve(per, members)
    print(f'  {len(keep)} bike counters, {len(members)} scored at both ends, '
          f'{dropped:,} part-days dropped')

    counters = []
    for loc in sorted(per):
        lat, lon = where.get(loc, (None, None))
        k = a.kept(per[loc])
        c = a.curve(per[loc])
        counters.append({
            'name': loc, 'lat': lat, 'lon': lon,
            'days': len(per[loc]),
            'kept': round(k['kept'], 4) if k else None,
            'warm': round(k['warm']) if k else None,
            'cold': round(k['cold']) if k else None,
            'curve': {str(b): round(v) for b, v in c.items()},
        })

    allwet = [row for loc in members for row in wet[loc]]
    seen = sorted({d for d, _, _ in days})
    out = {
        'counters': counters,
        'panel': members,
        'curve': {str(b): v for b, v in city.items()},
        'rain': a.rain_effect(allwet),
        'days': len(seen),
        'first': seen[0],
        'last': seen[-1],
        'dropped': dropped,
        'station': STATION.title(),
        'built': time.strftime('%Y-%m-%d'),
    }
    path = ROOT / 'data' / 'rides.js'
    path.write_text('const RIDES = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    print(f'wrote {path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB')

    warm = max(v for b, v in city.items() if b >= 15)
    cold = max(v for b, v in city.items() if b <= -15)
    print(f'\nacross the {len(members)} panel counters, a typical day sees '
          f'{warm:,} bikes at +15 or warmer and {cold:,} at -15 or colder.')


if __name__ == '__main__':
    main()
