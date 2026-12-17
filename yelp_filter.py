"""Filter the Yelp Open Dataset down to Philadelphia restaurants.

Reads the raw JSON files (one JSON object per line) from yelp_dataset/ and
writes three compressed CSV files to data_cache/:

  philly_restaurants.csv.gz   one row per restaurant
  philly_reviews.csv.gz       every review of those restaurants (with text)
  philly_users.csv.gz         every reviewer of those restaurants
  philly_friend_edges.csv.gz  friendships where both people are reviewers
  dataset_summary.csv         size of each raw file and counts for the report

The raw files are read line by line, so memory use stays low. Run it once
(about 10 to 15 minutes); the notebook reuses the cached files after that.
Usage:  python yelp_filter.py [path/to/yelp_dataset] [--summary-only]
"""
import csv, gzip, json, os, sys, time

RAW = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "yelp_dataset"
OUT = "data_cache"
os.makedirs(OUT, exist_ok=True)

def raw(name):
    return os.path.join(RAW, f"yelp_academic_dataset_{name}.json")

def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)

def lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)

def is_philly_restaurant(b):
    return ((b.get("city") or "").strip().lower() == "philadelphia"
            and "Restaurants" in [c.strip() for c in (b.get("categories") or "").split(",")])

def attr(b, key):
    a = b.get("attributes") or {}
    return a.get(key, "")

def filter_businesses():
    cols = ["business_id", "name", "address", "postal_code", "latitude", "longitude",
            "stars", "review_count", "is_open", "categories", "price_range", "byob"]
    keep = set()
    with gzip.open(os.path.join(OUT, "philly_restaurants.csv.gz"), "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for b in lines(raw("business")):
            if is_philly_restaurant(b):
                keep.add(b["business_id"])
                w.writerow([b["business_id"], b["name"], b.get("address", ""), b.get("postal_code", ""),
                            b["latitude"], b["longitude"], b["stars"], b["review_count"], b["is_open"],
                            b["categories"], attr(b, "RestaurantsPriceRange2"), attr(b, "BYOB")])
    log(f"restaurants: {len(keep):,}")
    return keep

def filter_reviews(biz):
    users = set()
    n = 0
    cols = ["review_id", "user_id", "business_id", "stars", "date", "useful", "text"]
    with gzip.open(os.path.join(OUT, "philly_reviews.csv.gz"), "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for i, r in enumerate(lines(raw("review"))):
            if r["business_id"] in biz:
                users.add(r["user_id"])
                w.writerow([r["review_id"], r["user_id"], r["business_id"], r["stars"],
                            r["date"], r["useful"], r["text"]])
                n += 1
            if i % 1_000_000 == 0:
                log(f"  reviews read: {i:,}, kept: {n:,}")
    log(f"reviews kept: {n:,}; reviewers: {len(users):,}")
    return users

def filter_users(users):
    cols = ["user_id", "review_count", "yelping_since", "elite_years", "fans", "average_stars", "n_friends_total"]
    edges = 0
    with gzip.open(os.path.join(OUT, "philly_users.csv.gz"), "wt", newline="", encoding="utf-8") as fu, \
         gzip.open(os.path.join(OUT, "philly_friend_edges.csv.gz"), "wt", newline="", encoding="utf-8") as fe:
        wu, we = csv.writer(fu), csv.writer(fe)
        wu.writerow(cols)
        we.writerow(["user_a", "user_b"])
        for i, u in enumerate(lines(raw("user"))):
            uid = u["user_id"]
            if uid in users:
                friends = [x.strip() for x in (u.get("friends") or "").split(",") if x.strip() and x.strip() != "None"]
                elite = [x for x in (u.get("elite") or "").split(",") if x.strip()]
                wu.writerow([uid, u["review_count"], u["yelping_since"], len(elite), u["fans"],
                             u["average_stars"], len(friends)])
                for v in friends:
                    if v in users and uid < v:    # each friendship once
                        we.writerow([uid, v])
                        edges += 1
            if i % 500_000 == 0:
                log(f"  users read: {i:,}")
    log(f"friend edges among reviewers: {edges:,}")

def summarize_raw():
    """Records and size of each raw file, plus business counts, for the report."""
    rows = []
    for name in ["business", "review", "user", "tip", "checkin"]:
        with open(raw(name), "rb") as f:
            n = sum(1 for _ in f)
        rows.append((f"{name}_records", n))
        rows.append((f"{name}_bytes", os.path.getsize(raw(name))))
    n_rest = n_philly = n_philly_rest = 0
    for b in lines(raw("business")):
        rest = "Restaurants" in [c.strip() for c in (b.get("categories") or "").split(",")]
        philly = (b.get("city") or "").strip().lower() == "philadelphia"
        n_rest += rest; n_philly += philly; n_philly_rest += rest and philly
    rows += [("restaurants_all_cities", n_rest), ("philadelphia_businesses", n_philly),
             ("philadelphia_restaurants", n_philly_rest)]
    with open(os.path.join(OUT, "dataset_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value"])
        w.writerows(rows)
    log("dataset summary written")

if __name__ == "__main__":
    log("start")
    if "--summary-only" not in sys.argv:
        biz = filter_businesses()
        users = filter_reviews(biz)
        filter_users(users)
    summarize_raw()
    log("done")
