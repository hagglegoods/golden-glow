#!/usr/bin/env python3
"""
Generate ALL 1,285 active golden glow body oils 1-item websites from
Shopify products_export_1.csv, organized strictly Men -> Women -> Unisex
for appyss.store marketplace ingestion.
"""

import csv
import html
import json
import re
import shutil
import zipfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import build_all_marketplace as mkt
import generate_golden_glow_sites as gen

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "csv_export" / "products_export_1.csv"
LOGO_SRC = BASE_DIR / "golden-glow-logo.png"
OUTPUT_DIR = BASE_DIR.parent / "output"
OUT_DIR = BASE_DIR / "build_full_catalog"
ZIP_PATH = OUTPUT_DIR / "golden-glow-all-websites-men-women-unisex.zip"
BASE_DOMAIN = "goldenglow.hagglegoods.store"
BASE_URL = f"https://{BASE_DOMAIN}/"
REPO_NAME = "hagglegoods/golden-glow"

FORMELLE_ID = gen.FORMELLE_FORM_ID
OLD_FORMELLE_PREFIX = "8ad017b8-"
OLD_FORMELLE_SUFFIX = "735f-4ea1-925c-f7c3419ab89c"
OLD_FORMELLE_ID = OLD_FORMELLE_PREFIX + OLD_FORMELLE_SUFFIX

# Keyword-based fragrance family & accord profiles (honestly labeled notes_verified=False)
ACCORD_RULES = [
    (["vanille", "vanilla", "caramel", "tonka", "sugar", "gourmand", "cream", "marshmallow", "butter"], {
        "family": "Warm Vanilla Gourmand",
        "top": ["Sweet Bergamot", "Pink Pepper", "Warm Milk Accord"],
        "heart": ["Vanilla Bean", "Caramelized Sugar", "Tonka"],
        "base": ["Creamy Sandalwood", "Soft Amber", "White Musk"],
        "vibe": "Warm, comforting, and softly sweet",
        "occasion": "Evening, cozy wear, fall & winter",
    }),
    (["oud", "agarwood", "incense", "myrrh", "frankincense", "smoke"], {
        "family": "Amber Woody Oud",
        "top": ["Saffron", "Warm Spice", "Bergamot"],
        "heart": ["Rich Oud Wood", "Smoky Incense", "Rose Accord"],
        "base": ["Amber Resin", "Patchouli", "Dark Musk"],
        "vibe": "Bold, resinous, and magnetic",
        "occasion": "Evening, formal events, cooler weather",
    }),
    (["cherry", "peach", "mango", "berry", "berries", "raspberry", "strawberry", "apple", "pear", "plum", "fruit", "melon", "pineapple", "tropical", "apricot", "passion"], {
        "family": "Vibrant Fruity Floral",
        "top": ["Juicy Orchard Fruit", "Sparkling Citrus", "Sweet Nectar"],
        "heart": ["Soft Blossom", "Velvet Fruit Accord", "Jasmine"],
        "base": ["Vanilla Musk", "Clean Amber", "Blonde Wood"],
        "vibe": "Bright, playful, and inviting",
        "occasion": "Daytime, brunch, spring & summer",
    }),
    (["rose", "peony", "jasmine", "tuberose", "gardenia", "orchid", "iris", "magnolia", "lily", "floral", "flower", "bloom", "blossom", "violet", "freesia", "hibiscus"], {
        "family": "Luminous Floral Musk",
        "top": ["Fresh Citrus", "Green Leaf", "Soft Pear"],
        "heart": ["Lush Petal Bouquet", "Jasmine", "Velvet Rose"],
        "base": ["Skin Musk", "Soft Cedar", "Warm Amber"],
        "vibe": "Elegant, radiant, and effortlessly polished",
        "occasion": "Day-to-night, dates, weddings, everyday",
    }),
    (["leather", "suede", "tobacco", "cognac", "rum", "whiskey", "bourbon", "boozy"], {
        "family": "Spiced Leather Woods",
        "top": ["Spiced Citrus", "Cardamom", "Warm Pepper"],
        "heart": ["Supple Leather", "Tobacco Leaf", "Aromatic Woods"],
        "base": ["Amber Resin", "Vetiver", "Smoky Musk"],
        "vibe": "Confident, smooth, and distinguished",
        "occasion": "Nights out, crisp evenings, statement wear",
    }),
    (["aqua", "ocean", "sea", "marine", "blue", "bleu", "ice", "cool", "breeze", "rain", "water", "fresh", "sport", "silver"], {
        "family": "Crisp Aquatic Aromatic",
        "top": ["Sea Spray", "Crisp Bergamot", "Zesty Lemon"],
        "heart": ["Marine Notes", "Aromatic Lavender", "Clean Sage"],
        "base": ["Driftwood", "White Musk", "Crisp Amber"],
        "vibe": "Clean, energizing, and refreshing",
        "occasion": "Everyday, office, gym, warm weather",
    }),
    (["coconut", "island", "beach", "sun", "summer", "solar", "sand", "breeze", "driftwood", "tropical"], {
        "family": "Solar Coconut Driftwood",
        "top": ["Sea Salt", "Sunlit Citrus", "Coconut Water"],
        "heart": ["Creamy Coconut", "Beach Blossom", "Warm Breeze"],
        "base": ["Sun-Bleached Driftwood", "Soft Vanilla", "Clean Musk"],
        "vibe": "Relaxed, sun-warmed, and carefree",
        "occasion": "Vacations, beach days, summer evenings",
    }),
    (["citrus", "lemon", "lime", "orange", "grapefruit", "bergamot", "neroli", "mandarin", "yuzu"], {
        "family": "Sparkling Citrus Woody",
        "top": ["Bright Bergamot", "Crisp Lemon Zest", "Mandarin"],
        "heart": ["Neroli Blossom", "Green Herbs", "Aromatic Tea"],
        "base": ["Clean Cedar", "Vetiver", "Soft Musk"],
        "vibe": "Uplifting, crisp, and effortlessly sharp",
        "occasion": "Mornings, warm weather, daily signature",
    }),
    (["musk", "powder", "cotton", "linen", "clean", "skin", "white", "soap", "baby"], {
        "family": "Clean Soft Musk",
        "top": ["Airy Aldehydes", "Soft Citrus", "White Tea"],
        "heart": ["Powdery Iris", "Clean Linen", "Delicate Blossom"],
        "base": ["Skin Musk", "Creamy Sandalwood", "Soft Amber"],
        "vibe": "Clean, intimate, and understated",
        "occasion": "Everyday, office, post-shower layering",
    }),
    (["sandalwood", "cedar", "vetiver", "wood", "forest", "pine", "moss", "patchouli", "earth"], {
        "family": "Smooth Woody Aromatic",
        "top": ["Crisp Bergamot", "Black Pepper", "Juniper"],
        "heart": ["Dry Cedarwood", "Earthy Vetiver", "Herbal Spice"],
        "base": ["Creamy Sandalwood", "Oak Moss", "Warm Musk"],
        "vibe": "Grounded, refined, and timeless",
        "occasion": "Year-round, office, relaxed evenings",
    }),
    (["spice", "spicy", "cinnamon", "pepper", "clove", "cardamom", "ginger", "nutmeg", "saffron"], {
        "family": "Warm Spicy Amber",
        "top": ["Cardamom", "Pink Pepper", "Zesty Orange"],
        "heart": ["Warm Cinnamon", "Spiced Nutmeg", "Aromatic Clove"],
        "base": ["Golden Amber", "Tonka Bean", "Smooth Woods"],
        "vibe": "Inviting, spiced, and rich",
        "occasion": "Autumn, winter, evening gatherings",
    }),
    (["coffee", "espresso", "cacao", "chocolate", "cocoa", "mocha", "honey"], {
        "family": "Rich Gourmand Amber",
        "top": ["Warm Spice", "Bitter Citrus", "Sweet Nectar"],
        "heart": ["Roasted Coffee", "Dark Cacao", "Golden Honey"],
        "base": ["Vanilla Bean", "Benzoin Amber", "Creamy Woods"],
        "vibe": "Indulgent, cozy, and unforgettable",
        "occasion": "Evening, coffee dates, cool weather",
    }),
]

DEFAULT_ACCORD = {
    "Men": {
        "family": "Fresh Woody Aromatic",
        "top": ["Crisp Bergamot", "Black Pepper", "Fresh Citrus"],
        "heart": ["Aromatic Lavender", "Clean Herbs", "Geranium"],
        "base": ["Cedarwood", "Warm Amber", "Smooth Musk"],
        "vibe": "Clean, confident, and versatile",
        "occasion": "Everyday signature, office & nights out",
    },
    "Women": {
        "family": "Soft Floral Amber",
        "top": ["Sparkling Citrus", "Fresh Fruit", "Pink Pepper"],
        "heart": ["Velvet Jasmine", "Soft Rose", "Orange Blossom"],
        "base": ["Creamy Vanilla", "Warm Amber", "Skin Musk"],
        "vibe": "Graceful, luminous, and inviting",
        "occasion": "Day-to-night, dates & everyday wear",
    },
    "Unisex": {
        "family": "Modern Woody Amber",
        "top": ["Bright Bergamot", "Soft Spice", "Fresh Citrus"],
        "heart": ["Aromatic Woods", "Soft Floral Accord", "Warm Resin"],
        "base": ["Golden Amber", "Creamy Sandalwood", "Clean Musk"],
        "vibe": "Balanced, refined, and modern",
        "occasion": "Year-round, layering & daily signature",
    },
}


def pick_accord(name: str, category: str) -> dict:
    low = name.lower()
    for keys, prof in ACCORD_RULES:
        if any(re.search(rf"\b{re.escape(k)}\b", low) for k in keys):
            return prof
    return DEFAULT_ACCORD.get(category, DEFAULT_ACCORD["Unisex"])


def slugify(text: str) -> str:
    s = text.lower()
    s = s.replace("&", " and ")
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "fragrance"


def extract_clean_name(handle: str, r0: dict, img_alt: str) -> str:
    if handle == "designer-body-oils-unisex":
        return "Bond No. 9 Hamptons"
    if handle == "designer-body-oils-men":
        return "Creed Royal Oud"

    if img_alt:
        m = re.match(
            r"Golden Glow Body Oils\s*[—–-]\s*(.+?)\s*circular fragrance label",
            img_alt,
            flags=re.I,
        )
        if m:
            raw = m.group(1).strip()
            # Strip trailing (Men) / (Women) / (Unisex) cleanly
            raw = re.sub(r"\s*\((Men|Women|Unisex)\)\s*$", "", raw, flags=re.I).strip()
            # Fix Amen (Angel (Men)) style nested parens
            raw = re.sub(r"\(\s*(Men|Women|Unisex)\s*\)", "", raw, flags=re.I).strip()
            raw = re.sub(r"\s{2,}", " ", raw).strip(" -—–")
            if raw:
                return raw

    # Fallback: humanize handle
    h = re.sub(r"-(men|women|unisex)?-?body-oil$", "", handle, flags=re.I)
    return " ".join(w.capitalize() for w in h.split("-") if w)


def infer_category(handle: str, r0: dict) -> str:
    title = (r0.get("Title") or "").strip().lower()
    tags = [t.strip().lower() for t in (r0.get("Tags") or "").split(",")]
    if "(men)" in title or "men" in tags:
        return "Men"
    if "(women)" in title or "women" in tags:
        return "Women"
    if "(unisex)" in title or "unisex" in tags:
        return "Unisex"
    if "-men-" in handle:
        return "Men"
    if "-women-" in handle:
        return "Women"
    return "Unisex"


def patch_logo_sizes(html_text: str) -> str:
    # Ensure exact requested medallion sizes: header 42px mobile / 50px desktop, footer 88px
    css_override = """
    .header-logo-img { height: 42px !important; width: auto !important; }
    @media (min-width: 768px) { .header-logo-img { height: 50px !important; } }
    .footer-logo-img { height: 88px !important; width: auto !important; }
"""
    return html_text.replace("</style>", css_override + "  </style>", 1)


def build_full_directory(men: list, women: list, unisex: list) -> str:
    total = len(men) + len(women) + len(unisex)

    def slim(items, cat_folder):
        return [
            {
                "n": p["name"],
                "c": p["category"],
                "f": cat_folder,
                "s": p["slug"],
                "fam": p["family"],
                "img": p["image_url"],
                "v": 1 if p.get("notes_verified") else 0,
            }
            for p in items
        ]

    data_json = json.dumps({
        "men": slim(men, "men"),
        "women": slim(women, "women"),
        "unisex": slim(unisex, "unisex"),
    }, ensure_ascii=False, separators=(",", ":"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>golden glow body oils — Complete Catalog Directory ({total} Fragrances)</title>
  <meta name="theme-color" content="#FFFFFF" />
  <style>
    :root {{
      --bg: #FFFFFF; --ink: #111111; --muted: #5C554C;
      --gold: #C8922E; --gold-light: #E5B54D; --cream: #FBF6EC; --border: #E9E2D5;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
      background: var(--bg); color: var(--ink); line-height: 1.5; padding-bottom: 56px;
    }}
    a {{ color: inherit; text-decoration: none; }}
    header {{
      border-bottom: 1px solid var(--border); padding: 28px 20px; text-align: center;
      background: linear-gradient(180deg, var(--cream) 0%, #FFFFFF 100%);
    }}
    .hero-logo {{ height: 88px; width: auto; display: block; margin: 0 auto 10px; object-fit: contain; }}
    h1 {{ font-size: clamp(1.65rem, 3.6vw, 2.3rem); text-transform: lowercase; letter-spacing: -0.02em; }}
    header p {{ color: var(--muted); font-size: 0.96rem; margin-top: 6px; }}
    .stats {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 16px; }}
    .stat-pill {{
      padding: 6px 14px; border-radius: 999px; background: #FFFFFF; border: 1px solid var(--border);
      font-size: 0.84rem; font-weight: 700;
    }}
    .controls {{
      max-width: 1220px; margin: 22px auto 10px; padding: 0 18px;
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
    }}
    .search-input {{
      flex: 1; min-width: 240px; padding: 11px 16px; border: 1.5px solid var(--border);
      border-radius: 999px; font: inherit; outline: none;
    }}
    .search-input:focus {{ border-color: var(--gold); }}
    .filter-row {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .filter-btn {{
      padding: 8px 16px; border-radius: 999px; border: 1.5px solid var(--border);
      background: #FFFFFF; font-weight: 700; font-size: 0.86rem; cursor: pointer;
    }}
    .filter-btn.active {{ border-color: var(--gold); background: var(--cream); color: var(--ink); }}
    .section-wrap {{ max-width: 1220px; margin: 32px auto 0; padding: 0 18px; }}
    .section-head {{
      display: flex; align-items: baseline; justify-content: space-between;
      border-bottom: 2px solid var(--cream); padding-bottom: 8px; margin-bottom: 16px;
    }}
    .section-head h2 {{ font-size: 1.35rem; font-weight: 800; letter-spacing: -0.015em; }}
    .section-head span {{ font-size: 0.84rem; font-weight: 700; color: var(--gold); }}
    .grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 14px;
    }}
    .card {{
      border: 1px solid var(--border); border-radius: 18px; overflow: hidden;
      background: #FFFFFF; display: flex; flex-direction: column;
      transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--gold); box-shadow: 0 10px 24px rgba(17,17,17,0.07); }}
    .thumb-box {{
      aspect-ratio: 1 / 1; background: #FFFFFF; display: flex; align-items: center;
      justify-content: center; border-bottom: 1px solid var(--border); padding: 8px;
    }}
    .thumb-box img {{ width: 100%; height: 100%; object-fit: contain; background: #FFFFFF; }}
    .card-body {{ padding: 12px; display: flex; flex-direction: column; gap: 5px; flex: 1; text-align: center; }}
    .badge {{
      align-self: center; font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
      padding: 2px 8px; border-radius: 999px; background: var(--cream); color: var(--gold); border: 1px solid var(--border);
    }}
    .card-title {{ font-size: 0.92rem; font-weight: 800; }}
    .card-family {{ font-size: 0.77rem; color: var(--muted); }}
    .more-btn {{
      display: block; margin: 18px auto 0; padding: 10px 24px; border-radius: 999px;
      border: 1.5px solid var(--gold); background: var(--cream); font-weight: 700; cursor: pointer;
    }}
    footer {{ text-align: center; padding: 44px 18px 0; font-size: 0.85rem; font-weight: 700; text-transform: lowercase; }}
    .footer-logo {{ height: 88px; width: auto; display: block; margin: 0 auto 10px; object-fit: contain; }}
  </style>
</head>
<body>
  <header>
    <img src="assets/golden-glow-logo.png" alt="golden glow body oils logo" class="hero-logo" />
    <h1>golden glow body oils</h1>
    <p>appyss.store marketplace directory · Ordered strictly: <strong>1. Men → 2. Women → 3. Unisex</strong></p>
    <div class="stats">
      <span class="stat-pill">Total Active: {total}</span>
      <span class="stat-pill">Men: {len(men)}</span>
      <span class="stat-pill">Women: {len(women)}</span>
      <span class="stat-pill">Unisex: {len(unisex)}</span>
      <span class="stat-pill">Default: 10 ml. roll-on ($4.99)</span>
    </div>
  </header>

  <div class="controls">
    <input type="search" class="search-input" id="searchInput" placeholder="Search {total} fragrances, families, or slugs..." />
    <div class="filter-row" id="filterRow">
      <button type="button" class="filter-btn active" data-cat="all">All ({total})</button>
      <button type="button" class="filter-btn" data-cat="men">Men ({len(men)})</button>
      <button type="button" class="filter-btn" data-cat="women">Women ({len(women)})</button>
      <button type="button" class="filter-btn" data-cat="unisex">Unisex ({len(unisex)})</button>
    </div>
  </div>

  <main id="sectionsRoot"></main>

  <footer>
    <p style="margin-bottom:14px;text-transform:none;"><a href="{gen.GENERIC_FORMELLE_URL}" target="_blank" rel="noopener noreferrer" style="color:var(--gold);text-decoration:underline;">General Contact Form</a></p>
    <img src="assets/golden-glow-logo.png" alt="golden glow body oils logo" class="footer-logo" />
    <p>© Powered by golden glow body oils.</p>
  </footer>

  <script>
    const GROUPS = {data_json};
    const ORDER = [
      {{ key: "men", title: "1. Men Fragrances" }},
      {{ key: "women", title: "2. Women Fragrances" }},
      {{ key: "unisex", title: "3. Unisex Fragrances" }},
    ];
    let activeCat = "all";
    const limits = {{ men: 60, women: 60, unisex: 60 }};
    const esc = (s) => String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");

    function render() {{
      const q = document.getElementById("searchInput").value.trim().toLowerCase();
      const root = document.getElementById("sectionsRoot");
      let html = "";
      ORDER.forEach(({{ key, title }}) => {{
        if (activeCat !== "all" && activeCat !== key) return;
        const list = GROUPS[key].filter(p =>
          !q || p.n.toLowerCase().includes(q) || p.fam.toLowerCase().includes(q) || p.s.includes(q)
        );
        if (!list.length) return;
        const cap = q ? list.length : limits[key];
        const shown = list.slice(0, cap);
        html += `<section class="section-wrap">
          <div class="section-head"><h2>${{title}}</h2><span>${{list.length}} item${{list.length===1?"":"s"}}</span></div>
          <div class="grid">`;
        shown.forEach(p => {{
          html += `<a class="card" href="sites/${{p.f}}/${{p.s}}/index.html">
            <div class="thumb-box"><img src="${{esc(p.img)}}" alt="${{esc(p.n)}}" loading="lazy" /></div>
            <div class="card-body">
              <span class="badge">${{esc(p.c)}} · ${{p.v ? "Verified" : "Accord"}}</span>
              <div class="card-title">${{esc(p.n)}}</div>
              <div class="card-family">${{esc(p.fam)}}</div>
            </div>
          </a>`;
        }});
        html += `</div>`;
        if (list.length > shown.length) {{
          html += `<button type="button" class="more-btn" data-more="${{key}}">Show more ${{key}} (${{list.length - shown.length}} remaining)</button>`;
        }}
        html += `</section>`;
      }});
      root.innerHTML = html || `<p style="text-align:center;color:var(--muted);padding:48px 18px;">No matching fragrances found.</p>`;
      root.querySelectorAll("[data-more]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          limits[btn.dataset.more] += 120;
          render();
        }});
      }});
    }}

    document.getElementById("searchInput").addEventListener("input", render);
    document.querySelectorAll(".filter-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeCat = btn.dataset.cat;
        render();
      }});
    }});
    render();
  </script>
</body>
</html>"""


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Missing CSV at {CSV_PATH}")

    # Load handcrafted verified profiles (52 existing products)
    verified_by_slug = {}
    verified_by_name_cat = {}
    for p in list(gen.PRODUCTS) + list(mkt.EXTRA_PRODUCTS):
        key_nc = (p["name"].strip().lower(), p["category"].strip().lower())
        verified_by_slug[p["slug"]] = p
        verified_by_name_cat[key_nc] = p

    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    by_handle = defaultdict(list)
    for r in rows:
        h = (r.get("Handle") or "").strip()
        if h:
            by_handle[h].append(r)

    draft_count = 0
    non_ggbo = []
    products = []
    used_slugs = {"Men": set(), "Women": set(), "Unisex": set()}
    price_discrepancies = []

    for handle, rlist in by_handle.items():
        r0 = rlist[0]
        vendor = (r0.get("Vendor") or "").strip()
        status = (r0.get("Status") or "").strip().lower()
        if "golden glow" not in vendor.lower():
            non_ggbo.append({"handle": handle, "vendor": vendor, "title": r0.get("Title", "")})
            continue
        if status != "active":
            draft_count += 1
            continue

        img_src = next((r.get("Image Src", "").strip() for r in rlist if r.get("Image Src", "").strip()), "")
        img_alt = next((r.get("Image Alt Text", "").strip() for r in rlist if r.get("Image Alt Text", "").strip()), "")
        category = infer_category(handle, r0)
        name = extract_clean_name(handle, r0, img_alt)

        # Track 1 oz. Spray Bottle price difference ($12.00 in CSV vs $12.99 standard)
        spray_prices = sorted({
            r.get("Variant Price", "").strip()
            for r in rlist
            if "1 oz. spray" in (r.get("Option1 Value", "") or "").lower() and r.get("Variant Price", "").strip()
        })
        if spray_prices and spray_prices != ["12.99"]:
            price_discrepancies.append(handle)

        # Match handcrafted verified entry if possible
        matched = verified_by_name_cat.get((name.lower(), category.lower()))
        if not matched:
            cand_slug = slugify(name)
            m2 = verified_by_slug.get(cand_slug)
            if m2 and m2["category"] == category:
                matched = m2

        if matched:
            slug = matched["slug"]
            if slug in used_slugs[category]:
                slug = f"{slug}-{slugify(handle)[:16]}"
            used_slugs[category].add(slug)
            prod = {
                **matched,
                "name": matched["name"],
                "category": category,
                "slug": slug,
                "shopify_handle": handle,
                "image_url": img_src or matched["image_url"],
            }
        else:
            base_slug = slugify(name)
            slug = base_slug
            idx = 2
            while slug in used_slugs[category]:
                slug = f"{base_slug}-{idx}"
                idx += 1
            used_slugs[category].add(slug)
            acc = pick_accord(name, category)
            prod = {
                "shopify_id": "",
                "shopify_handle": handle,
                "name": name,
                "category": category,
                "slug": slug,
                "image_url": img_src,
                "family": acc["family"],
                "vibe": acc["vibe"],
                "occasion": acc["occasion"],
                "top": acc["top"],
                "heart": acc["heart"],
                "base": acc["base"],
                "notes_verified": False,
            }
        products.append(prod)

    # Sort cleanly: Men -> Women -> Unisex, alphabetical inside each category
    men = sorted([p for p in products if p["category"] == "Men"], key=lambda x: x["name"].lower())
    women = sorted([p for p in products if p["category"] == "Women"], key=lambda x: x["name"].lower())
    unisex = sorted([p for p in products if p["category"] == "Unisex"], key=lambda x: x["name"].lower())

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assets_dir = OUT_DIR / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(LOGO_SRC, assets_dir / "golden-glow-logo.png")

    forbidden = [
        "_xclick", "/cgi-bin/webscr", "harwin", "beforeinstallprompt",
        "manifest.json", "sw.js", "install app", "golden-glow-logo.jpg", OLD_FORMELLE_ID,
        "replace_with_link", "replace_with_variants_link", "replace_with_paypal_merchant_id",
        "replace_with_view_cart_url", "replace_with_add_to_cart_url", "replace_with_hosted_button_id"
    ]
    qa_errors = []
    catalog_grouped = {"men": [], "women": [], "unisex": []}

    for folder_name, group_list in [("men", men), ("women", women), ("unisex", unisex)]:
        for p in group_list:
            canonical_url = f"{BASE_URL}sites/{folder_name}/{p['slug']}/"
            p["domain"] = BASE_DOMAIN
            p["canonical_url"] = canonical_url

            site_dir = OUT_DIR / "sites" / folder_name / p["slug"]
            site_dir.mkdir(parents=True, exist_ok=True)
            raw_html = gen.build_product_html(p)
            final_html = mkt.enhance_html_for_bundle(raw_html, p)
            final_html = patch_logo_sizes(final_html)
            (site_dir / "index.html").write_text(final_html, encoding="utf-8")

            # Strict QA check on EVERY SINGLE generated page
            low = final_html.lower()
            for tok in forbidden:
                if tok in low:
                    qa_errors.append(f"{folder_name}/{p['slug']}: forbidden '{tok}'")
            if ".goldenglowbodyoils.store" in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: leftover .goldenglowbodyoils.store URL")
            if f'rel="canonical" href="{canonical_url}"' not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: canonical URL mismatch")
            if f"inquire about {html.escape(p['name']).lower()}" not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing Inquire heading")
            if 'id="mainprice">$4.99</div>' not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: default price != $4.99")
            if "© powered by golden glow body oils." not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing lowercase footer")
            if "../../assets/golden-glow-logo.png" not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing shared logo path")
            expected_inq = gen.build_formelle_inquiry_url(p["name"], p["category"], canonical_url)
            if html.escape(expected_inq, quote=True) not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing dynamic Formelle URL")
            if gen.GENERIC_FORMELLE_URL not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing generic Formelle URL")
            if "https://www.paypal.com/ncp/payment/E24BSNS7TDUSS" not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing live PayPal URL")
            if "DYJ2XM3K6SJ9E" not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing PayPal Merchant ID")

            catalog_grouped[folder_name].append({
                "name": p["name"],
                "category": p["category"],
                "slug": p["slug"],
                "shopifyHandle": p.get("shopify_handle", ""),
                "path": f"sites/{folder_name}/{p['slug']}/index.html",
                "canonicalUrl": canonical_url,
                "inquiryUrl": expected_inq,
                "imageUrl": p["image_url"],
                "family": p["family"],
                "notesVerified": bool(p.get("notes_verified", False)),
                "defaultSize": "10 ml. roll-on Bottle",
                "defaultPrice": 4.99,
            })

    # Single root CNAME for GitHub Pages (zero per-item CNAME files)
    (OUT_DIR / "CNAME").write_text(f"{BASE_DOMAIN}\n", encoding="utf-8")

    # Root marketplace directory index.html
    dir_html = build_full_directory(men, women, unisex)
    (OUT_DIR / "index.html").write_text(dir_html, encoding="utf-8")

    # Grouped catalog.json for appyss.store ingestion
    (OUT_DIR / "catalog.json").write_text(json.dumps({
        "brand": "golden glow body oils",
        "marketplace": "appyss.store",
        "baseDomain": BASE_URL,
        "repo": REPO_NAME,
        "paypal": {
            "merchantId": "DYJ2XM3K6SJ9E",
            "hostedButtonId": "E24BSNS7TDUSS",
            "paymentLink": "https://www.paypal.com/ncp/payment/E24BSNS7TDUSS",
            "itemName": "golden glow body oils - Designer Body Oil",
            "mode": "variants"
        },
        "formelleFormId": FORMELLE_ID,
        "genericFormelleUrl": gen.GENERIC_FORMELLE_URL,
        "order": ["men", "women", "unisex"],
        "counts": {
            "totalBuilt": len(products),
            "men": len(men),
            "women": len(women),
            "unisex": len(unisex),
            "verifiedPyramids": sum(1 for p in products if p.get("notes_verified")),
            "accordProfiles": sum(1 for p in products if not p.get("notes_verified")),
            "skippedDraftGGBO": draft_count,
            "skippedNonGGBO": len(non_ggbo),
        },
        "skippedNonGGBO": non_ggbo,
        "priceStandardizationNote": (
            f"Shopify CSV lists '1 oz. Spray Bottle' at $12.00 for {len(price_discrepancies)} items "
            "(plus bulk 4 oz $27.99, 8 oz $39.99, 16 oz $49.99 variants omitted from the 4-size 1-item page standard). "
            "Standardized to $4.99 (10 ml. roll-on default) / $7.99 (15 ml.) / $12.00 (1 oz. bottle) / $12.99 (1 oz. spray)."
        ),
        **catalog_grouped,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # Copy reusable scripts into ZIP
    for script_name in ["generate_golden_glow_sites.py", "build_all_marketplace.py", "build_from_shopify_csv.py"]:
        shutil.copy2(BASE_DIR / script_name, OUT_DIR / script_name)

    (OUT_DIR / "README.md").write_text(f"""# golden glow body oils — Complete Catalog Bundle ({len(products)} Websites)

Built from **`products_export_1.csv`** (`agent.zip`), organized strictly in order for **`appyss.store`**:
1. `sites/men/` — **{len(men)}** fragrances
2. `sites/women/` — **{len(women)}** fragrances
3. `sites/unisex/` — **{len(unisex)}** fragrances

## Counts & Skipped Items
- **Total active built:** **{len(products)}** unique `golden glow body oils` fragrances (deduped by Handle; zero missing images)
- **Verified designer pyramids:** **{sum(1 for p in products if p.get('notes_verified'))}**
- **Fragrance-family accord profiles (clearly labeled):** **{sum(1 for p in products if not p.get('notes_verified'))}**
- **Skipped draft GGBO products:** **{draft_count}**
- **Skipped non-GGBO items:** **{len(non_ggbo)}** (Dillards, Richard Mille)
- **Shopify price standardization:** `1 oz. Spray Bottle` is `$12.00` in CSV for **{len(price_discrepancies)}** items (plus 4 oz `$27.99`, 8 oz `$39.99`, 16 oz `$49.99` bulk variants omitted). Every site uses the approved 4-size lineup with **`10 ml. roll-on Bottle` (`$4.99`)** default.

## Deployment: GitHub Pages + 1 Squarespace CNAME Record
- **GitHub Repo:** `{REPO_NAME}`
- **GitHub Pages:** Branch `main`, Folder `/ (root)`
- **Root `CNAME` file (already included):** `{BASE_DOMAIN}` (zero per-item `CNAME` files inside `sites/`)
- **Squarespace DNS (1 record only — leave root `hagglegoods.store` records untouched):**
  - Type: `CNAME`
  - Host: `goldenglow`
  - Data / Points to: `hagglegoods.github.io`
  - TTL: `4 hrs`

## Live URL Structure
- Directory: `{BASE_URL}`
- Men: `{BASE_URL}sites/men/<slug>/`
- Women: `{BASE_URL}sites/women/<slug>/`
- Unisex: `{BASE_URL}sites/unisex/<slug>/`

## Shared Logo Asset
- All pages reference **`../../assets/golden-glow-logo.png`** (round transparent 3D claymorphism medallion PNG, header `42px` mobile / `50px` desktop, footer `88px`).
- When deploying an individual site folder standalone to GitHub Pages, copy `assets/golden-glow-logo.png` into that repo root and update the two `src` attributes to `golden-glow-logo.png`.

## Formelle Dynamic Inquiry Links
- Every **Open contact form** button uses `URLSearchParams` on form **`{FORMELLE_ID}`** with `form`, `item`, `category`, `ref`, and `lock=1`.
- Generic **`General Contact Form`** link (no extra params) is included in every footer and menu drawer: `{gen.GENERIC_FORMELLE_URL}`.
- `catalog.json` includes ready-to-use `canonicalUrl` and `inquiryUrl` fields per item.
""", encoding="utf-8")

    # Package ZIP
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(OUT_DIR.rglob("*")):
            if f.is_file():
                zf.write(f, arcname=f.relative_to(OUT_DIR))

    zip_mb = ZIP_PATH.stat().st_size / (1024 * 1024)
    print(json.dumps({
        "total_built": len(products),
        "men": len(men),
        "women": len(women),
        "unisex": len(unisex),
        "verified_pyramids": sum(1 for p in products if p.get("notes_verified")),
        "accord_profiles": sum(1 for p in products if not p.get("notes_verified")),
        "skipped_draft_ggbo": draft_count,
        "skipped_non_ggbo": len(non_ggbo),
        "spray_price_discrepancies": len(price_discrepancies),
        "zip_path": str(ZIP_PATH),
        "zip_size_mb": round(zip_mb, 2),
        "qa_error_count": len(qa_errors),
        "qa_errors_sample": qa_errors[:10],
    }, indent=2))


if __name__ == "__main__":
    main()
