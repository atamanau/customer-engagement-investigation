"""Generate Telora's synthetic website data. Contains investigation spoilers."""

import argparse
import csv
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]
START = date(2023, 1, 1)
END = date(2025, 7, 1)
SIZES = {"demo": 500_000, "full": 3_000_000}
MARKETS = ("GB", "DE", "FR", "ES", "IT", "NL")
WEIGHTS = (.24, .21, .18, .15, .13, .09)
EVENTS = "event_date event_timestamp event_name user_id session_id market device_category page_path page_category authentication_status event_category event_action event_label"
VISITS = "session_id session_date source medium campaign_id landing_page"
ADS = "campaign_id campaign_name market platform"
PUBLIC = ("/", "/mobile", "/devices", "/devices/offer", "/offers", "/support",
          "/prepaid", "/coverage", "/stores", "/broadband", "/roaming")
ACCOUNT = ("/account", "/account/bills", "/account/usage", "/account/plan",
           "/account/renewal", "/account/upgrade", "/account/add-ons",
           "/account/profile", "/account/payments", "/account/offers", "/account/rewards")


def schema(names):
    types = {"event_date": pa.date32(), "session_date": pa.date32(),
             "event_timestamp": pa.timestamp("us", tz="UTC")}
    return pa.schema([(name, types.get(name, pa.string())) for name in names.split()])


def flush(writer, rows):
    if rows:
        columns = [pa.array(values, type=field.type)
                   for field, values in zip(writer.schema, zip(*rows), strict=True)]
        writer.write_table(pa.Table.from_arrays(columns, schema=writer.schema))
        rows.clear()


def dictionary():
    categories = {}
    items = defaultdict(list)
    with (ROOT / "docs" / "tracking.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            page = row["page_path"]
            if row["event_name"] == "page_view":
                categories[page] = row["page_category"]
            else:
                items[page].append((row["event_name"], row["event_category"],
                                    row["event_action"], row["event_label"] or None))
    if set(categories) != set(PUBLIC + ACCOUNT + ("/sign-in",)):
        raise ValueError("Page map differs from the tracking dictionary")
    return categories, items


def campaigns(rng):
    names = {
        "account": ["Manage online", "My line", "Mon espace", "Mi cuenta", "Fai da te", "Mijn bundel"],
        "launch": ["Orion X"] * 6, "plans": ["Switch & save"] * 6,
        "travel": ["Summer abroad"] * 6, "renew": ["Your next plan"] * 6,
        "brand": ["Always closer"] * 6, "notice": ["Service news"] * 6,
    }
    rows, lookup = [], {}
    for kind, labels in names.items():
        for market, label in zip(MARKETS, labels, strict=True):
            for platform, source, medium in [("google_ads", "google", "cpc"),
                                             ("meta_ads", "instagram", "paid_social"),
                                             ("email", "newsletter", "email")]:
                if (kind == "notice") != (platform == "email"):
                    continue
                key = f"{rng.getrandbits(64):016x}"
                name = rng.choice([f"{market}_{medium}_{label}".lower(),
                                   f"{label} | {market} | {medium}", f"{market}-{label}-{source}"])
                rows.append((key, name, market, platform))
                lookup[kind, market, medium] = (source, medium, key)
    return rows, lookup


def daily_mix(day, market_index):
    offset = (day - date(2025, 1, 1)).days
    rollout = 18 + 16 * market_index
    return [
        .57, .11, .055, .034, .065 if day >= date(2023, 10, 1) else 0,
        .045 if day.month in (5, 6, 7, 8) else .008,
        .19 if 32 <= offset < 74 else 0,
        .24 if rollout <= offset < rollout + 17 else 0,
        .098 if day.month == 3 and day.day <= 12 else 0,
    ]


def generate(folder, size, seed):
    rng = random.Random(seed)
    rand, pick = rng.random, rng.choice
    np_rng = np.random.default_rng(seed)
    categories, items = dictionary()
    ads, lookup = campaigns(rng)
    with pq.ParquetWriter(folder / "campaigns.parquet", schema(ADS)) as out:
        flush(out, ads)

    days = [START + timedelta(days=i) for i in range((END - START).days)]
    weights = np.array([[w * (1 + .00025 * i) * (.84 if d.weekday() >= 5 else 1)
                         * sum(daily_mix(d, m)) * np_rng.lognormal(0, .06)
                         for m, w in enumerate(WEIGHTS)] for i, d in enumerate(days)])
    counts = np_rng.multinomial(size, weights.ravel() / weights.sum()).reshape(weights.shape)
    # Reusable browser pools vary in visit frequency. Other browsers appear only once.
    pools = []
    for m, weight in enumerate(WEIGHTS):
        market_pools = []
        for fraction in (.006, .13):
            pool = []
            for _ in range(round(size * weight * fraction)):
                device = rng.choices(["mobile", "desktop", "tablet"], [55 + m, 40 - m, 5])[0]
                pool.append((f"{rng.getrandbits(80):020x}", device))
            market_pools.append(pool)
        pools.append(market_pools)

    remembered = {}
    totals, signed = Counter(), Counter()
    events, visits = [], []
    with (pq.ParquetWriter(folder / "web_events.parquet", schema(EVENTS), compression="zstd") as ew,
          pq.ParquetWriter(folder / "session_acquisition.parquet", schema(VISITS), compression="zstd") as sw):
        for i, day in enumerate(days):
            midnight = (day - date(1970, 1, 1)).days * 86400
            tomorrow = day + timedelta(days=1)
            periods = (day.strftime("%Y-%m"), f"{day.year}-Q{(day.month-1)//3+1}")
            for m, market in enumerate(MARKETS):
                n = int(counts[i, m])
                kinds = rng.choices(["base", "plans", "brand", "renew", "account",
                                     "travel", "launch", "migration", "price"],
                                    daily_mix(day, m), k=n)
                # Two time slots permit repeat visits without overlapping browser sessions.
                for slot in range(2):
                    sample = kinds[slot::2]
                    groups = [rng.choices([0, 1, 2], [.16, .57, .27] if k != "brand"
                                          else [.04, .31, .65])[0] for k in sample]
                    browsers = [iter(rng.sample(pool, groups.count(j)))
                                for j, pool in enumerate(pools[m])]
                    for kind, group in zip(sample, groups, strict=True):
                        if group == 2:
                            uid = f"{rng.getrandbits(80):020x}"
                            device = pick(("mobile", "mobile", "desktop", "tablet"))
                        else:
                            uid, device = next(browsers[group])
                        sid = f"{rng.getrandbits(80):020x}"
                        second = int(rng.triangular(0, 40200, 35500) if not slot
                                     else rng.triangular(43200, 86400, 69000))
                        second = min(second, 86399)
                        start = midnight + second
                        active = remembered.get(uid, 0) > start
                        if kind == "base" or (kind in ("migration", "price") and rand() < .76):
                            source, medium = pick([("(direct)", "(none)")] * 4
                                                  + [("google", "organic")] * 4
                                                  + [("partner", "referral"), ("facebook", "social")])
                            campaign = None
                        elif kind in ("migration", "price"):
                            source, medium, campaign = lookup["notice", market, "email"]
                        else:
                            source, medium, campaign = lookup[kind, market, "cpc" if rand() < .61 else "paid_social"]
                            if rand() < .045:
                                campaign = None
                        if rand() < .018:
                            source, medium, campaign = "(unknown)", "(unknown)", None

                        landing, target, chance = {
                            "base": (pick(PUBLIC), pick(ACCOUNT), .14),
                            "plans": (pick(("/mobile", "/broadband")), "/account/plan", .08),
                            "brand": ("/", "/account", .05),
                            "renew": ("/offers", "/account/renewal", .48),
                            "account": ("/account" if active else "/sign-in", "/account", .63),
                            "travel": ("/roaming", "/account/add-ons", .29),
                            "launch": ("/devices/offer", "/account/upgrade", .54),
                            "migration": ("/account/plan", "/account/plan", .83),
                            "price": ("/account/bills", "/account/bills", .72),
                        }[kind]
                        intent = rand() < chance * (1.36, 1, .57)[group] * (1.09 - .035*m)
                        if kind == "base" and intent and rand() < .55:
                            landing = target
                        visits.append((sid, day, source, medium, campaign, landing))
                        seen = False
                        elapsed = 0

                        def emit(page, name, category=None, action=None, label=None):
                            nonlocal elapsed, seen
                            status = "logged in" if active else "logged out"
                            if rand() < (.19 if elapsed == 0 else .038):
                                status = "unknown"
                            if status == "logged in" or (name != "page_view" and page in ACCOUNT):
                                seen = True
                            events.append((tomorrow if second + elapsed >= 86400 else day,
                                           (start + elapsed) * 1_000_000, name, uid, sid, market,
                                           device, page, categories[page], status, category, action, label))
                            elapsed += rng.randint(2, 85)

                        def view(page):
                            emit(page, "page_view")
                            if page in ACCOUNT and not active:
                                return
                            visible = set()
                            for item in items[page]:
                                name, _, action, label = item
                                if label in ("sign_in", "sign_out"):
                                    continue
                                if name == "impression":
                                    if rand() < .71:
                                        emit(page, *item)
                                        visible.add(label)
                                elif label in ("personal_offer", "offer_banner", "renewal_options") and label not in visible:
                                    continue
                                elif rand() < (.17 if action == "submit" else .34):
                                    emit(page, *item)

                        view(landing)
                        if landing in ACCOUNT and not active:
                            view("/sign-in")
                        if intent:
                            if not active:
                                if landing not in ACCOUNT and landing not in ("/", "/devices/offer", "/sign-in"):
                                    view("/sign-in")
                                button = landing if landing in ("/", "/devices/offer") else "/sign-in"
                                emit(button, "interaction", "account", "click", "sign_in")
                                if rand() < (.79 if device == "mobile" else .86):
                                    active = True
                                    if group < 2:
                                        remembered[uid] = start + elapsed + rng.randint(12, 38)*86400
                                    view(target)
                            elif landing != target:
                                view(target)
                            if active and rand() < .42:
                                view(pick(ACCOUNT))
                        elif landing in PUBLIC:
                            for _ in range(pick((0, 0, 0, 1, 1, 2, 3, 4))):
                                view(pick(PUBLIC))
                        if active and rand() < .044:
                            view("/account")
                            emit("/account", "interaction", "account", "click", "sign_out")
                            remembered.pop(uid, None)
                            active = False
                            view("/")
                        totals.update(periods)
                        if seen:
                            signed.update(periods)
                if len(events) >= 80_000:
                    flush(ew, events)
                    flush(sw, visits)
        flush(ew, events)
        flush(sw, visits)
    with (folder / "dashboard.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["period", "sessions", "logged_in_sessions", "login_rate"])
        for key in sorted(totals):
            writer.writerow([key, totals[key], signed[key], signed[key] / totals[key]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scale", choices=SIZES)
    parser.add_argument("--seed", type=int, default=71359)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    dest = args.output or ROOT / "data" / args.scale
    if dest.exists():
        parser.error("Output already exists; choose a new directory with --output")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as temp:
        folder = Path(temp) / args.scale
        folder.mkdir()
        generate(folder, SIZES[args.scale], args.seed)
        folder.rename(dest)
    print(f"{args.scale}: {SIZES[args.scale]:,} sessions generated")
