"""A stable, simulated lost-and-found desk and its paired test queries."""
import json
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
TODAY = date(2026, 12, 21)  # fixed demo clock
LOCATIONS = {
    "Airport Terminal 3": "airport|terminal 3|t3",
    "North Station": "north station|north stop",
    "Central Library": "library|central library",
    "Downtown Plaza": "downtown|plaza",
    "High Street": "high street|main shopping street",
    "University Campus": "university|campus",
    "Waterfront Mall": "waterfront|harbor mall",
    "Riverside Park": "riverside|river park",
    "Airport Mall": "airport mall|terminal mall",
    "City Hall Station": "city hall|city hall station",
    "Public Beach": "beach|seaside",
    "Convention Center": "convention center|convention centre",
}
COLORS = {
    "Blue": "navy|cobalt|azure|indigo|ocean blue",
    "Black": "jet black|charcoal|ebony",
    "Brown": "tan|chestnut|chocolate|camel",
    "Green": "olive|mint|sage|forest green|teal",
    "Red": "crimson|scarlet|burgundy",
    "Purple": "lavender|violet|lilac",
    "Pink": "rose|blush",
    "Yellow": "mustard|lemon|golden",
    "White": "ivory|cream|pearl",
    "Grey": "gray|silver|slate",
    "Orange": "tangerine|coral",
}
# Category, search aliases, brands, paired descriptions in finder / owner language.
TYPES = {
    "Backpack": ("bag|rucksack|school bag|knapsack|back pack|schoolbag",
        "Nike Adidas Herschel Puma Jansport Fjallraven",
        "Broken zipper/damaged zip|Striped front pocket/stripes on the pouch|Star patch/star badge|Frayed strap/worn shoulder strap|Enamel pin/tiny metal badge|Missing buckle/lost its clip"),
    "Headphones": ("headset|earphones|over ear headphones|head phones|cans",
        "Sony Bose JBL Marshall Beats Sennheiser",
        "Scuffed headband/scratches on top|Torn left cushion/left ear pad ripped|Folding design/folds up|Braided cable/woven cord|Moon sticker/crescent decal|Padded case/soft carrying pouch"),
    "Wallet": ("purse|cardholder|billfold|card holder",
        "Fossil Bellroy Coach Levi's Timberland Guess",
        "Leather bifold/folding leather|Brass snap/gold button|Embossed initials/monogram|Zipped coin pocket/change pouch|Contrast stitching/white thread|Worn corner/rubbed edge"),
    "Keys": ("key|keyring|keychain|key ring|house keys",
        "Yale Abus Masterlock Honda Toyota Kia",
        "Star charm/star shaped keychain|Fabric lanyard/cloth loop|Round tag/circular fob|Heart pendant/heart keychain|Three brass keys/trio of gold keys|Rubber dinosaur/dino charm"),
    "Bottle": ("flask|tumbler|canteen|water bottle|thermos",
        "Stanley Owala HydroFlask Camelbak Nalgene Yeti",
        "Dented base/ding on bottom|Flip lid/pop up cap|Flower decals/floral stickers|Silicone sleeve/rubber cover|Carrying loop/handle|Built-in straw/sipping tube"),
    "Phone": ("smartphone|mobile|iphone|cellphone",
        "Apple Google Samsung Oppo Xiaomi OnePlus",
        "Cracked screen/shattered glass|Clear cover/transparent case|Cat sticker/kitten decal|Ring grip/round holder|Wrist strap/hand loop|Peeling protector/loose screen film"),
    "Umbrella": ("brolly|parasol|rain umbrella",
        "Fulton Totes Repel Blunt Uniqlo Knirps",
        "Wooden handle/timber grip|Polka dots/spotty pattern|Striped canopy/stripy top|Bent rib/damaged spoke|Floral print/flower pattern|Reflective edge/shiny border"),
    "Watch": ("wristwatch|smartwatch|timepiece|smart watch",
        "Casio Apple Garmin Seiko Fitbit Timex",
        "Rubber strap/silicone band|Scratched face/marked dial|Steel clasp/metal fastening|Square face/rectangular dial|Nylon band/woven strap|Engraved back/etching underneath"),
    "Sunglasses": ("shades|glasses|eyewear|sunnies",
        "Ray-Ban Oakley Prada Persol Gucci Polaroid",
        "Round lenses/circular glasses|Bent arm/crooked temple|Mirrored lenses/reflective shades|Tortoiseshell frame/mottled rims|Gold bridge/golden nose piece|Tinted lenses/dark glass"),
    "Laptop": ("notebook computer|computer|macbook|chromebook",
        "Dell Apple Lenovo Asus Acer HP",
        "Rocket sticker/spaceship decal|Chipped corner/dent on edge|Matte shell/non glossy finish|Canvas sleeve/fabric case|Worn keyboard/faded keys|Mountain decal/hill sticker"),
}
SPOTS = ["near the entrance", "by the information desk", "beside a bench",
         "near the exit", "in the seating area", "beside the signs"]
FEATURED = [
    ("Backpack", "Blue", "Nike", 0, 0),
    ("Headphones", "Black", "Sony", 1, 1),
    ("Wallet", "Brown", "Fossil", 2, 0),
    ("Keys", "Yellow", "Yale", 3, 0),
    ("Bottle", "Green", "Owala", 4, 2),
    ("Umbrella", "Red", "Fulton", 5, 0),
    ("Watch", "Orange", "Garmin", 6, 0),
    ("Sunglasses", "Purple", "Prada", 7, 2),
    ("Laptop", "Grey", "Apple", 8, 0),
    ("Phone", "Pink", "Google", 9, 2),
]


def record(uid, kind, color, brand, location, day, detail, spot):
    return dict(id=uid, kind=kind, color=color, brand=brand, location=location,
                day=day.isoformat(), detail=detail, spot=spot)


def document(row):
    return (f"{row['color']} {row['brand']} {row['kind']}. {row['detail']}. "
            f"Found {row['spot']} at {row['location']} on {row['day']}.")


def generate():
    rng = random.Random(8035)
    rows, queries, used = [], [], set()
    places = list(LOCATIONS)
    while len(rows) < 5000:
        n = len(rows)
        if n < len(FEATURED):
            kind, color, brand, loc, mark = FEATURED[n]
            age = n // 3
        else:
            kind, color = rng.choice(list(TYPES)), rng.choice(list(COLORS))
            brand = rng.choice(TYPES[kind][1].split())
            loc, mark, age = rng.randrange(len(places)), rng.randrange(6), rng.randint(4, 89)
        key = kind, color, brand, loc, mark
        if key in used:
            continue
        used.add(key)
        detail, paraphrase = TYPES[kind][2].split("|")[mark].split("/")
        day = TODAY - timedelta(days=age)
        row = record(f"FND-{n+1:04d}", kind, color, brand, places[loc], day,
                     detail, rng.choice(SPOTS))
        rows.append(row)
        # Keep evaluation examples out of the hand-selected home page items.
        if n % 50 == 26:
            i = len(queries)
            what = TYPES[kind][0].split("|")[0]
            where = LOCATIONS[places[loc]].split("|")[0]
            shade = COLORS[color].split("|")[0]
            prompts = [
                f"Left my {shade} {brand} {what} at {where}. It has a {paraphrase}.",
                f"Missing {color} {kind} near {places[loc]} with {paraphrase}",
                f"Has anyone seen a {brand} {what} around {where}? {paraphrase}",
                f"{shade} {what} by {brand}, {paraphrase}, last seen {where}",
                f"I lost a {color} {brand} {kind} on {day} at {where}",
            ]
            queries.append(dict(query=prompts[i % len(prompts)], expected=row["id"]))
    return rows, queries


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    rows, queries = generate()
    for name, data in [("reports", rows), ("queries", queries)]:
        (DATA / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
        print(name, len(data))
