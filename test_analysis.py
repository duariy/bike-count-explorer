"""Checks the sums. Run: python3 test_analysis.py

Nothing here touches the network. The made-up counters below are built so that
a wrong answer shows up as a wrong number, not as a crash.
"""
import json
import re
from pathlib import Path

import analysis as a

n = 0


def test(name):
    def wrap(f):
        global n
        f()
        n += 1
        print('ok  ' + name)
    return wrap


@test('the middle value, including the awkward cases')
def _():
    assert a.median([3, 1, 2]) == 2
    assert a.median([4, 1, 3, 2]) == 2.5
    assert a.median([7]) == 7
    assert a.median([]) is None


@test('broken weather rows are dropped, not guessed at')
def _():
    rows = [{'d': '2021-01-05T00:00:00.000', 't': '-14.2'},   # fine
            {'d': '57971-01-1', 't': '3.0'},                  # the year bug
            {'d': '2021-01-06T00:00:00.000', 't': None},      # no reading
            {'d': '2021-01-07T00:00:00.000', 't': ''},        # blank
            {'d': '2021-01-08T00:00:00.000', 't': '-999'},    # impossible
            {'d': '', 't': '5'}]                              # no date
    assert a.clean_temperatures(rows) == {'2021-01-05': -14.2}


@test('a switched-off counter is not a counter that saw nobody')
def _():
    rows = [{'d': '2021-06-01', 'loc': 'A', 'bikes': '250', 'rows': '96'},   # full day
            {'d': '2021-06-02', 'loc': 'A', 'bikes': '0', 'rows': '96'},     # real zero, kept
            {'d': '2021-06-03', 'loc': 'A', 'bikes': '4', 'rows': '24'},     # part day, dropped
            {'d': '2021-06-04', 'loc': 'A', 'bikes': '180', 'rows': '91'}]   # near enough
    out = a.valid_days(rows)
    assert [d for d, _, _ in out] == ['2021-06-01', '2021-06-02', '2021-06-04']
    assert ('2021-06-02', 'A', 0.0) in out, 'a real zero must survive'


@test('counters that only ever see pedestrians are left out')
def _():
    days = ([('2021-06-%02d' % (i % 28 + 1), 'street', 300.0) for i in range(400)]
            + [('2021-06-%02d' % (i % 28 + 1), 'footbridge', 0.0) for i in range(400)]
            + [('2021-06-01', 'brand new', 900.0)])
    assert a.bike_counters(days) == ['street']


@test('temperature bands, including the edges')
def _():
    assert a.band_of(-10) == -10
    assert a.band_of(-10.1) == -15
    assert a.band_of(0) == 0
    assert a.band_of(-0.1) == -5
    assert a.band_of(24.9) == 20
    assert a.band_of(99) is None and a.band_of(-99) is None


@test('a band holding two days is not a finding')
def _():
    pairs = [(18, 400.0)] * 6 + [(-20, 30.0)] * 2
    c = a.curve(pairs)
    assert c == {15: 400.0}, c


@test('riders fall as it gets colder, and the curve says so')
def _():
    pairs = ([(18, 400.0)] * 10 + [(8, 220.0)] * 10
             + [(-2, 90.0)] * 10 + [(-18, 28.0)] * 10)
    c = a.curve(pairs)
    assert [c[k] for k in sorted(c)] == [28.0, 90.0, 220.0, 400.0]


@test('a counter is only scored when both ends have enough days')
def _():
    warm = [(18, 400.0)] * 50
    cold = [(-14, 40.0)] * 30
    assert a.kept(warm) is None, 'no cold days: no score'
    assert a.kept(cold) is None, 'no warm days: no score'
    k = a.kept(warm + cold)
    assert k['kept'] == 0.1 and k['warm_days'] == 50 and k['cold_days'] == 30


@test('totals use one fixed set of counters, so growth is not mistaken for riders')
def _():
    both = [(18, 400.0)] * 50 + [(-14, 40.0)] * 30
    per = {'old': both, 'also old': both, 'opened in June': [(18, 999.0)] * 50}
    members = a.panel(per)
    assert members == ['also old', 'old']
    assert a.city_curve(per, members) == {-15: 80, 15: 800}


@test('rain is measured away from the cold, so the two do not mix')
def _():
    wet_summer = [(20, 9.0, 150.0)] * 25
    dry_summer = [(20, 0.0, 380.0)] * 25
    cold_dry = [(-20, 0.0, 20.0)] * 25        # must not drag the dry figure down
    r = a.rain_effect(dry_summer + wet_summer + cold_dry)
    assert r['dry'] == 380.0 and r['wet'] == 150.0
    assert r['dry_days'] == 25, 'cold days must stay out of it'
    assert a.rain_effect(dry_summer) is None, 'no wet days: no answer'


@test('the shipped data file agrees with itself')
def _():
    f = Path(__file__).parent / 'data' / 'rides.js'
    if not f.exists():
        print('    (no data file yet, skipped)')
        return
    d = json.loads(re.sub(r'^const RIDES =\s*|;\s*$', '', f.read_text().strip()))
    counters, curve = d['counters'], d['curve']
    assert len(counters) >= 20, 'too few counters to say anything'
    assert all(c['kept'] is None or 0 <= c['kept'] <= 1.5 for c in counters)
    assert all(-90 <= c['lon'] * 0 + c['lat'] <= 90 for c in counters)
    temps = sorted(int(t) for t in curve)
    assert temps == sorted(set(temps)) and len(temps) >= 8
    warm = max(curve[str(t)] for t in temps if t >= 15)
    cold = max(curve[str(t)] for t in temps if t <= -15)
    assert cold < warm, 'the whole finding is that cold days are quieter'
    assert d['panel'] and all(p in {c['name'] for c in counters} for p in d['panel'])
    print(f"    {len(counters)} counters, {d['days']} days, "
          f"{d['first']} to {d['last']}")


print(f'\n{n} tests passed.')
