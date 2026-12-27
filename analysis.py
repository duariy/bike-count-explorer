"""The sums behind the bike count explorer.

Everything here is a plain function over plain lists, so build_rides.py can stay
about fetching and test_analysis.py can check the numbers without the network.

The one idea worth knowing: a counter that is switched off is not a counter that
saw nobody. Treating an outage as a zero would invent a drop, and outages are
more common in winter, so the invented drop would land exactly where the real
question is. valid_days throws those days away instead.
"""

FULL_DAY = 96          # a working counter logs every 15 minutes
MIN_ROWS = 90          # allow a few missed logs before calling the day unusable
WARM = 15              # a warm day: mean temperature at or above this
COLD = -10             # a cold day: mean temperature at or below this
BANDS = list(range(-35, 30, 5))


def median(values):
    """The middle value. Returns None for an empty list rather than raising."""
    v = sorted(values)
    if not v:
        return None
    mid = len(v) // 2
    return v[mid] if len(v) % 2 else (v[mid - 1] + v[mid]) / 2


def clean_temperatures(rows):
    """{date: mean temperature} from the weather rows, skipping the broken ones.

    The city's weather file carries rows dated year 57971 and rows with no
    reading at all. Both are dropped rather than guessed at.
    """
    out = {}
    for r in rows:
        day = str(r.get('d') or '')[:10]
        if len(day) != 10 or not day[:4].isdigit():
            continue
        year = int(day[:4])
        if not 1990 <= year <= 2100:
            continue
        try:
            t = float(r['t'])
        except (KeyError, TypeError, ValueError):
            continue
        if -60 <= t <= 50:
            out[day] = t
    return out


def valid_days(rows, min_rows=MIN_ROWS):
    """Counter-days where the counter logged a near-complete day.

    Returns [(day, counter, bikes)]. A day the counter spent switched off is
    left out; a day it ran and counted nobody is kept, because that is a real
    zero and throwing it away would flatter the cold.
    """
    out = []
    for r in rows:
        try:
            logged = int(float(r['rows']))
            bikes = float(r['bikes'])
        except (KeyError, TypeError, ValueError):
            continue
        day = str(r.get('d') or '')[:10]
        if logged >= min_rows and bikes >= 0 and len(day) == 10:
            out.append((day, r['loc'], bikes))
    return out


def bike_counters(days, min_days=200, min_bikes=2000):
    """The counters that actually count bikes.

    Several of these sit on footbridges and park paths and record pedestrians
    only: every bike reading is zero for years. They are not evidence that
    nobody cycles there, so they are left out of every total.
    """
    total, seen = {}, {}
    for _, loc, bikes in days:
        total[loc] = total.get(loc, 0) + bikes
        seen[loc] = seen.get(loc, 0) + 1
    return sorted(loc for loc in total
                  if total[loc] >= min_bikes and seen[loc] >= min_days)


def band_of(t):
    """The 5-degree band a temperature falls in, or None if off the scale."""
    for lo in BANDS:
        if lo <= t < lo + 5:
            return lo
    return None


def curve(pairs):
    """{band: median bikes} from [(temperature, bikes)], thin bands dropped.

    A band holding two or three days tells you about those days and not about
    the weather, so bands with fewer than five are left out.
    """
    buckets = {}
    for t, bikes in pairs:
        lo = band_of(t)
        if lo is not None:
            buckets.setdefault(lo, []).append(bikes)
    return {lo: median(v) for lo, v in sorted(buckets.items()) if len(v) >= 5}


def kept(pairs, warm=WARM, cold=COLD):
    """What share of a warm day's riders are still there on a cold one.

    Returns None unless both ends have enough days to mean anything, so a
    counter installed last summer doesn't get a winter score it hasn't earned.
    """
    w = [b for t, b in pairs if t >= warm]
    c = [b for t, b in pairs if t <= cold]
    if len(w) < 40 or len(c) < 25:
        return None
    mw = median(w)
    if not mw:
        return None
    return {'warm': mw, 'cold': median(c), 'kept': median(c) / mw,
            'warm_days': len(w), 'cold_days': len(c)}


def panel(per_counter, warm=WARM, cold=COLD):
    """The counters scored at both ends, so totals compare like with like.

    The city adds counters every year. Adding up whatever was running on each
    day would mix 'more counters' in with 'more riders', so the headline totals
    only ever use this fixed set.
    """
    return sorted(loc for loc, pairs in per_counter.items()
                  if kept(pairs, warm, cold) is not None)


def city_curve(per_counter, members):
    """{band: total bikes across the panel} for a typical day at that temperature."""
    out = {}
    for loc in members:
        for lo, m in curve(per_counter[loc]).items():
            out[lo] = out.get(lo, 0) + m
    return {lo: round(v) for lo, v in sorted(out.items())}


def rain_effect(pairs_with_rain, min_temp=10, wet_mm=5):
    """Dry days against wet ones, above a temperature where cold isn't the story."""
    dry = [b for t, mm, b in pairs_with_rain if t >= min_temp and mm == 0]
    wet = [b for t, mm, b in pairs_with_rain if t >= min_temp and mm >= wet_mm]
    if len(dry) < 20 or len(wet) < 20:
        return None
    return {'dry': median(dry), 'wet': median(wet),
            'dry_days': len(dry), 'wet_days': len(wet)}
