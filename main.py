import json
import math
import os
import statistics


def active_daily(game):
    daily = list(game.get("daily_visits") or [])
    dsr = int(game.get("days_since_release") or len(daily))
    if dsr < len(daily):
        daily = daily[len(daily) - dsr:]
    while daily and daily[0] == 0:
        daily = daily[1:]
    return daily


def percentile(values, x):
    if not values:
        return 0.5
    below = sum(1 for v in values if v < x)
    return min(1.0, (below + 0.5) / len(values))


def despike(daily):
    clean = []
    last_spike = False
    for i, value in enumerate(daily):
        prev = [x for x in daily[max(0, i - 5):i] if x > 0]
        spike = False
        if len(prev) >= 2 and value > 800:
            if value > 4.0 * max(statistics.median(prev), 1.0):
                spike = True
        last_spike = spike
        if not spike:
            clean.append(value)
    return (clean or list(daily)), last_spike


def robust_growth(clean):
    if len(clean) < 4:
        return 0.0
    k = min(3, len(clean) // 2)
    first = statistics.median(clean[:k])
    last = statistics.median(clean[-k:])
    gap = len(clean) - k
    if first <= 0 or gap <= 0:
        return 0.0
    growth = (last / first) ** (1.0 / gap) - 1.0
    if len(clean) >= 6:
        recent = (sum(clean[-3:]) / 3.0) / max(sum(clean[-6:-3]) / 3.0, 1.0)
        growth = 0.5 * growth + 0.5 * (recent ** (1.0 / 3.0) - 1.0)
    return growth


def project(game, drift, fav_rates, sessions):
    visits = int(game.get("visits") or 0)
    daily = active_daily(game)
    if not daily:
        return float(visits), float(visits)
    dsr = int(game.get("days_since_release") or len(daily))
    fav_rate = int(game.get("favorites") or 0) / max(visits, 1)
    session = float(game.get("avg_session_min") or 0)
    stay = 0.6 * percentile(fav_rates, fav_rate) + 0.4 * percentile(sessions, session)
    clean, _ = despike(daily)
    level = max(statistics.median(clean[-3:]), 1.0)
    growth = max(-0.06, min(0.18, robust_growth(clean)))
    if dsr <= 5:
        level = max(level, 0.75 * clean[-1])
        if len(clean) >= 2:
            if clean[-1] / max(clean[0], 1.0) < 0.75:
                growth = min(growth, -0.03)
            else:
                growth = max(growth, 0.06 * (0.4 + 0.6 * stay))
        else:
            growth = max(growth, 0.06 * (0.3 + 0.7 * stay) * min(1.0, clean[-1] / 1000.0))
    if len(clean) >= 4:
        ups = sum(1 for a, b in zip(clean, clean[1:]) if b > a)
        consistency = ups / (len(clean) - 1)
    else:
        consistency = 0.5
    tau = 3.0 + 12.0 * stay + 8.0 * consistency
    drift_daily = drift ** (1.0 / 11.0) - 1.0
    total = float(visits)
    current = level
    for t in range(30):
        step = growth * math.exp(-t / tau) + drift_daily
        current = max(current * (1.0 + step), 0.0)
        total += current
    rank = total * (1.0 + 0.8 * max(growth, 0.0))
    return total, rank


def solve(snapshot):
    games = snapshot.get("games") or []
    eligible = [g for g in games if int(g.get("visits") or 0) < 25000]
    drifts = []
    for game in games:
        if int(game.get("visits") or 0) >= 25000:
            daily = list(game.get("daily_visits") or [])
            if len(daily) >= 6:
                drifts.append((sum(daily[-3:]) / 3.0) / max(sum(daily[:3]) / 3.0, 1.0))
    drift = statistics.median(drifts) if drifts else 1.0
    fav_rates = [int(g.get("favorites") or 0) / max(int(g.get("visits") or 0), 1) for g in eligible]
    sessions = [float(g.get("avg_session_min") or 0) for g in eligible]
    scored = []
    for game in eligible:
        total, rank = project(game, drift, fav_rates, sessions)
        scored.append((-rank, -total, str(game.get("id"))))
    scored.sort()
    if drift < 0.82:
        picks = [gid for _, neg_total, gid in scored if -neg_total >= 160000.0][:2]
    else:
        cap = 10 if drift > 1.15 else (8 if drift > 0.97 else 6)
        picks = [gid for _, neg_total, gid in scored if -neg_total >= 95000.0][:cap]
    return picks


def run_file(in_path, out_path):
    try:
        with open(in_path, "rb") as handle:
            snapshot = json.loads(handle.read().decode("utf-8-sig"))
        picks = solve(snapshot)
    except Exception:
        picks = []
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps({"ranked": picks}, separators=(",", ":")) + "\n")


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            run_file(os.path.join(in_dir, name), os.path.join(out_dir, name[:-3] + ".out"))
    elif len(os.sys.argv) >= 3:
        run_file(os.sys.argv[1], os.sys.argv[2])


if __name__ == "__main__":
    main()
