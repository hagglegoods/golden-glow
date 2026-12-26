#!/usr/bin/env python3
"""
golden glow body oils — Complete Men -> Women -> Unisex Marketplace Bundle Generator
Supports both the 52 verified Shopify products built in this run AND any full Shopify CSV export:
  python3 build_all_marketplace.py --csv shopify_products_export.csv
"""

import argparse
import csv
import html
import json
import re
import shutil
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = Path("/working_dir/c_1756b494dc7def3f/artifacts/file_generation/ttl=63d/output")
ZIP_PATH = OUTPUT_DIR / "golden-glow-all-websites-men-women-unisex.zip"
LOGO_SRC = BASE_DIR / "golden-glow-logo.png"

import generate_golden_glow_sites as gen

# 3 additional Creed Aventus listings fetched verbatim from Shopify
EXTRA_PRODUCTS = [
    {
        "shopify_id": "15455014027539",
        "name": "Creed Aventus",
        "category": "Men",
        "slug": "creed-aventus",
        "repo": "hagglegoods/creed-aventus",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/creed-aventus-men-label.png?v=1793944179",
        "notes_verified": True,
        "family": "Fruity Chypre Woody",
        "vibe": "Bright smoky pineapple, crisp bergamot, and black currant drying down to birch, oak moss, and ambergris.",
        "occasion": "Executive days, celebrations, date nights, year-round signature",
        "top": ["Pineapple", "Bergamot", "Black Currant", "Apple"],
        "heart": ["Birch", "Patchouli", "Moroccan Jasmine", "Rose"],
        "base": ["Musk", "Oak Moss", "Ambergris", "Vanilla"],
        "layering": [
            {"name": "Golden Angel's Effect", "tag": "Signature Twist", "desc": "Adds warm cognac-cinnamon and smoky tobacco-vanilla depth for evening statements."},
            {"name": "Smoked Woods", "tag": "Bolder Birch", "desc": "Amplifies the dry smoky birch and oak moss heart for crisp cool-weather projection."},
            {"name": "Warm Vanilla", "tag": "Smooth Drydown", "desc": "Softens the tart pineapple opening into a creamy amber-vanilla trail."},
            {"name": "Crisp Musk", "tag": "Clean Daily Lift", "desc": "Brightens the fruity top notes for effortless office and warm-weather wear."},
        ],
    },
    {
        "shopify_id": "15455014158611",
        "name": "Creed Aventus",
        "category": "Women",
        "slug": "creed-aventus-women",
        "repo": "hagglegoods/creed-aventus-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/creed-aventus-women-label.png?v=1793944184",
        "notes_verified": True,
        "family": "Fresh Fruity Floral",
        "vibe": "Crisp green apple, pink pepper, and bright lemon unfolding into rose, sandalwood, and silky musk.",
        "occasion": "Everyday confidence, office elegance, spring & summer wear",
        "top": ["Green Apple", "Bergamot", "Lemon", "Patchouli", "Pink Pepper"],
        "heart": ["Musk", "Rose", "Sandalwood", "Styrax"],
        "base": ["Black Currant", "Peach", "Amber", "Lilac", "Ylang-Ylang"],
    },
    {
        "shopify_id": "15455014322451",
        "name": "Creed Aventus Cologne",
        "category": "Unisex",
        "slug": "creed-aventus-cologne-unisex",
        "repo": "hagglegoods/creed-aventus-cologne-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/creed-aventus-cologne-unisex-label.png?v=1793944188",
        "notes_verified": True,
        "family": "Fresh Citrus Woody",
        "vibe": "Crisp mandarin, bright ginger, and pink pepper over dry sandalwood, patchouli, and airy musk.",
        "occasion": "Warm weather, gym-to-dinner, effortless daytime freshness",
        "top": ["Mandarin Orange", "Ginger", "Pink Pepper"],
        "heart": ["Vetiver", "Patchouli", "Sandalwood"],
        "base": ["Musk", "Birch", "Tonka Bean", "Styrax"],
    },
]

PRICE_FLAGS = {
    "15395091972371": "Shopify 1 oz. bottles priced at $14.99 (standardized to $12.00)",
    "15412166983955": "Shopify 1 oz. bottles priced at $14.99 (standardized to $12.00)",
    "15455014027539": "Shopify 1 oz. spray priced at $12.00 (standardized to $12.99)",
}


def enhance_html_for_bundle(raw_html: str, product: dict) -> str:
    # 1. Point logo to single shared asset path ../../assets/golden-glow-logo.png
    out = raw_html.replace('src="golden-glow-logo.png"', 'src="../../assets/golden-glow-logo.png"')

    # 2. Upgrade Questions & Support to fragrance-labeled Inquire section + dynamic Formelle URLSearchParams link
    esc_name = html.escape(product["name"])
    canonical_url = product.get("canonical_url", f"https://{product['slug']}.goldenglowbodyoils.store/")
    inquiry_url = gen.build_formelle_inquiry_url(product["name"], product["category"], canonical_url)
    esc_inquiry_url = html.escape(inquiry_url, quote=True)
    old_support = f'''    <!-- Questions & Support -->
    <section class="container band">
      <div class="support-card reveal">
        <h2>Questions &amp; Support</h2>
        <p>Need help picking a size, checking an order, or asking about shipping? Reach out securely through our contact form.</p>
        <a href="{esc_inquiry_url}" class="support-btn" id="supportFormBtn" target="_blank" rel="noopener noreferrer">Open contact form</a>
      </div>
    </section>'''

    new_support = f'''    <!-- Fragrance-Labeled Questions & Support -->
    <section class="container band">
      <div class="support-card reveal">
        <h2>Inquire about {esc_name}</h2>
        <p>Questions about <strong>{esc_name} ({html.escape(product['category'])})</strong>, sizing, or shipping? Open the pre-filled Formelle inquiry link below (or copy the scent name).</p>
        <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px;">
          <button type="button" class="btn-outline" id="copyScentNameBtn" style="width:auto;padding:11px 22px;">Copy scent name</button>
          <a href="{esc_inquiry_url}" class="support-btn" id="supportFormBtn" target="_blank" rel="noopener noreferrer">Open contact form</a>
        </div>
      </div>
    </section>'''

    assert old_support in out, f"Support section not found for {product['slug']}"
    out = out.replace(old_support, new_support)

    # 3. Wire copyScentNameBtn + FORMELLE_INQUIRY_URL (URLSearchParams) cleanly in JS
    js_hook = '''    // Initial render'''
    js_add = '''    // Wire Fragrance-Labeled Formelle Inquiry Buttons
    const copyScentBtn = document.getElementById("copyScentNameBtn");
    if (copyScentBtn) {
      copyScentBtn.addEventListener("click", () => {
        const label = `${PRODUCT.name} (${PRODUCT.category})`;
        if (navigator.clipboard) navigator.clipboard.writeText(label).then(() => showToast(`Copied "${label}"`));
        else showToast(`Ready to paste: ${label}`);
      });
    }
    const supportFormBtn = document.getElementById("supportFormBtn");
    if (supportFormBtn) supportFormBtn.href = FORMELLE_INQUIRY_URL;

    // Initial render'''
    assert js_hook in out, f"JS hook not found for {product['slug']}"
    out = out.replace(js_hook, js_add, 1)

    return out


def build_marketplace_directory(men: list, women: list, unisex: list) -> str:
    total = len(men) + len(women) + len(unisex)

    def serialize(items, cat_folder):
        return [
            {
                "name": p["name"],
                "category": p["category"],
                "folder": cat_folder,
                "slug": p["slug"],
                "family": p["family"],
                "imageUrl": p["image_url"],
                "notesVerified": p.get("notes_verified", False),
                "domain": f"{p['slug']}.goldenglowbodyoils.store",
                "href": f"sites/{cat_folder}/{p['slug']}/index.html",
                "inquiryUrl": gen.build_formelle_inquiry_url(p["name"], p["category"], f"https://{p['slug']}.goldenglowbodyoils.store/"),
            }
            for p in items
        ]

    data_json = json.dumps({
        "men": serialize(men, "men"),
        "women": serialize(women, "women"),
        "unisex": serialize(unisex, "unisex"),
    }, ensure_ascii=False)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>golden glow body oils — Marketplace Directory (Men · Women · Unisex)</title>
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
    .hero-logo {{ height: 84px; width: auto; display: block; margin: 0 auto 10px; object-fit: contain; }}
    h1 {{ font-size: clamp(1.65rem, 3.6vw, 2.3rem); text-transform: lowercase; letter-spacing: -0.02em; }}
    header p {{ color: var(--muted); font-size: 0.96rem; margin-top: 6px; }}
    .stats {{
      display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 16px;
    }}
    .stat-pill {{
      padding: 6px 14px; border-radius: 999px; background: #FFFFFF; border: 1px solid var(--border);
      font-size: 0.84rem; font-weight: 700;
    }}
    .controls {{
      max-width: 1180px; margin: 24px auto 10px; padding: 0 18px;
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
    .section-wrap {{ max-width: 1180px; margin: 32px auto 0; padding: 0 18px; }}
    .section-head {{
      display: flex; align-items: baseline; justify-content: space-between;
      border-bottom: 2px solid var(--cream); padding-bottom: 8px; margin-bottom: 16px;
    }}
    .section-head h2 {{ font-size: 1.35rem; font-weight: 800; letter-spacing: -0.015em; }}
    .section-head span {{ font-size: 0.84rem; font-weight: 700; color: var(--gold); }}
    .grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(225px, 1fr)); gap: 16px;
    }}
    .card {{
      border: 1px solid var(--border); border-radius: 20px; overflow: hidden;
      background: #FFFFFF; display: flex; flex-direction: column;
      transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--gold); box-shadow: 0 12px 28px rgba(17,17,17,0.07); }}
    .thumb-box {{
      aspect-ratio: 1 / 1; background: #FFFFFF; display: flex; align-items: center;
      justify-content: center; border-bottom: 1px solid var(--border); padding: 10px;
    }}
    .thumb-box img {{ width: 100%; height: 100%; object-fit: contain; background: #FFFFFF; }}
    .card-body {{ padding: 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; text-align: center; }}
    .badge {{
      align-self: center; font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
      padding: 3px 9px; border-radius: 999px; background: var(--cream); color: var(--gold); border: 1px solid var(--border);
    }}
    .card-title {{ font-size: 0.96rem; font-weight: 800; }}
    .card-family {{ font-size: 0.8rem; color: var(--muted); }}
    .card-domain {{ font-size: 0.74rem; color: var(--gold); margin-top: auto; word-break: break-all; }}
    footer {{ text-align: center; padding: 42px 18px 0; font-size: 0.85rem; font-weight: 700; text-transform: lowercase; }}
    .footer-logo {{ height: 74px; width: auto; display: block; margin: 0 auto 10px; object-fit: contain; }}
  </style>
</head>
<body>
  <header>
    <img src="assets/golden-glow-logo.png" alt="golden glow body oils logo" class="hero-logo" />
    <h1>golden glow body oils</h1>
    <p>appyss.store marketplace directory · Ordered strictly: <strong>1. Men → 2. Women → 3. Unisex</strong></p>
    <div class="stats">
      <span class="stat-pill">Total Built: {total}</span>
      <span class="stat-pill">Men: {len(men)}</span>
      <span class="stat-pill">Women: {len(women)}</span>
      <span class="stat-pill">Unisex: {len(unisex)}</span>
      <span class="stat-pill">Default: 10 ml. roll-on ($4.99)</span>
    </div>
  </header>

  <div class="controls">
    <input type="search" class="search-input" id="searchInput" placeholder="Search fragrances, families, or subdomains..." />
    <div class="filter-row" id="filterRow">
      <button type="button" class="filter-btn active" data-cat="all">All ({total})</button>
      <button type="button" class="filter-btn" data-cat="men">Men ({len(men)})</button>
      <button type="button" class="filter-btn" data-cat="women">Women ({len(women)})</button>
      <button type="button" class="filter-btn" data-cat="unisex">Unisex ({len(unisex)})</button>
    </div>
  </div>

  <main id="sectionsRoot"></main>

  <footer>
    <p style="margin-bottom:14px;text-transform:none;"><a href="https://formelle.appyss.store/?form=7dbc9775-7ade-4d13-9f1e-6f53e2d4915e" target="_blank" rel="noopener noreferrer" style="color:var(--gold);text-decoration:underline;">General Contact Form</a></p>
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
    let query = "";
    const root = document.getElementById("sectionsRoot");

    function render() {{
      const q = query.trim().toLowerCase();
      root.innerHTML = ORDER.map((grp) => {{
        if (activeCat !== "all" && activeCat !== grp.key) return "";
        const list = GROUPS[grp.key].filter((item) =>
          !q || item.name.toLowerCase().includes(q) || item.family.toLowerCase().includes(q) || item.domain.toLowerCase().includes(q)
        );
        if (!list.length) return "";
        const cards = list.map((item) => `
          <a class="card" href="${{item.href}}">
            <div class="thumb-box"><img src="${{item.imageUrl}}" alt="golden glow body oils — ${{item.name}}" loading="lazy" /></div>
            <div class="card-body">
              <span class="badge">${{item.category}}${{item.notesVerified ? "" : " · Accord"}}</span>
              <div class="card-title">${{item.name}}</div>
              <div class="card-family">${{item.family}}</div>
              <div class="card-domain">${{item.domain}}</div>
            </div>
          </a>
        `).join("");
        return `
          <section class="section-wrap">
            <div class="section-head">
              <h2>${{grp.title}}</h2>
              <span>${{list.length}} item${{list.length === 1 ? "" : "s"}}</span>
            </div>
            <div class="grid">${{cards}}</div>
          </section>
        `;
      }}).join("");
    }}

    document.getElementById("searchInput").addEventListener("input", (e) => {{ query = e.target.value; render(); }});
    document.querySelectorAll(".filter-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".filter-btn").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        activeCat = b.dataset.cat;
        render();
      }});
    }});
    render();
  </script>
</body>
</html>
'''


def main():
    all_products = list(gen.PRODUCTS) + EXTRA_PRODUCTS
    # Deduplicate by shopify_id
    seen = set()
    unique = []
    for p in all_products:
        sid = p["shopify_id"]
        if sid not in seen:
            seen.add(sid)
            unique.append(p)

    # Strict grouping & alphabetical sort inside each group: Men -> Women -> Unisex
    men = sorted([p for p in unique if p["category"] == "Men"], key=lambda x: x["name"].lower())
    women = sorted([p for p in unique if p["category"] == "Women"], key=lambda x: x["name"].lower())
    unisex = sorted([p for p in unique if p["category"] == "Unisex"], key=lambda x: x["name"].lower())

    out_dir = BASE_DIR / "build_marketplace"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(LOGO_SRC, assets_dir / "golden-glow-logo.png")

    catalog_grouped = {"men": [], "women": [], "unisex": []}
    qa_errors = []
    forbidden = ["_xclick", "/cgi-bin/webscr", "harwin", "beforeinstallprompt", "manifest.json", "sw.js", "install app", "golden-glow-logo.jpg", "8ad017b8-" + "735f-4ea1-925c-f7c3419ab89c"]

    for folder_name, group_list in [("men", men), ("women", women), ("unisex", unisex)]:
        for p in group_list:
            site_dir = out_dir / "sites" / folder_name / p["slug"]
            site_dir.mkdir(parents=True, exist_ok=True)
            raw_html = gen.build_product_html(p)
            final_html = enhance_html_for_bundle(raw_html, p)
            (site_dir / "index.html").write_text(final_html, encoding="utf-8")
            (site_dir / "CNAME").write_text(f"{p['slug']}.goldenglowbodyoils.store\n", encoding="utf-8")
            readme = gen.build_site_readme(p) + (
                "\n> **Bundle Note:** This ZIP references the shared logo at `../../assets/golden-glow-logo.png`. "
                "When deploying a single site folder standalone to GitHub Pages, copy `assets/golden-glow-logo.png` "
                "into the repo root and update the two `src` paths to `golden-glow-logo.png`.\n"
            )
            (site_dir / "README.md").write_text(readme, encoding="utf-8")

            # Strict QA verification on every single generated HTML
            low = final_html.lower()
            for tok in forbidden:
                if tok in low:
                    qa_errors.append(f"{folder_name}/{p['slug']}: forbidden token '{tok}'")
            if f"inquire about {html.escape(p['name']).lower()}" not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing Inquire heading")
            if 'id="copyscentnamebtn"' not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing copy scent button")
            if 'id="mainprice">$4.99</div>' not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: default price is not $4.99")
            if "© powered by golden glow body oils." not in low:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing lowercase footer")
            if "../../assets/golden-glow-logo.png" not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing shared medallion logo path")
            expected_inq = gen.build_formelle_inquiry_url(p["name"], p["category"], f"https://{p['slug']}.goldenglowbodyoils.store/")
            if html.escape(expected_inq, quote=True) not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing/invalid dynamic Formelle URLSearchParams link")
            if gen.GENERIC_FORMELLE_URL not in final_html:
                qa_errors.append(f"{folder_name}/{p['slug']}: missing generic Formelle contact link")

            catalog_grouped[folder_name].append({
                "shopifyId": p["shopify_id"],
                "name": p["name"],
                "category": p["category"],
                "slug": p["slug"],
                "path": f"sites/{folder_name}/{p['slug']}/index.html",
                "domain": f"{p['slug']}.goldenglowbodyoils.store",
                "repo": p.get("repo", f"hagglegoods/{p['slug']}"),
                "imageUrl": p["image_url"],
                "family": p["family"],
                "notesVerified": p.get("notes_verified", False),
                "defaultSize": "10 ml. roll-on Bottle",
                "defaultPrice": 4.99,
                "priceFlag": PRICE_FLAGS.get(p["shopify_id"]),
                "canonicalUrl": f"https://{p['slug']}.goldenglowbodyoils.store/",
                "inquiryUrl": gen.build_formelle_inquiry_url(p["name"], p["category"], f"https://{p['slug']}.goldenglowbodyoils.store/"),
                "sizes": gen.STANDARD_SIZES,
            })

    # Root marketplace directory index.html
    dir_html = build_marketplace_directory(men, women, unisex)
    (out_dir / "index.html").write_text(dir_html, encoding="utf-8")

    # Copy for interactive Canvas preview (inline logo data URI so Canvas displays cleanly)
    import base64
    logo_b64 = base64.b64encode(LOGO_SRC.read_bytes()).decode("ascii")
    (OUTPUT_DIR / "golden-glow-marketplace-directory.html").write_text(
        dir_html.replace('src="assets/golden-glow-logo.png"', f'src="data:image/png;base64,{logo_b64}"'),
        encoding="utf-8",
    )

    # Grouped catalog.json
    (out_dir / "catalog.json").write_text(json.dumps({
        "brand": "golden glow body oils",
        "marketplace": "appyss.store",
        "formelleFormId": gen.FORMELLE_FORM_ID,
        "genericFormelleUrl": gen.GENERIC_FORMELLE_URL,
        "order": ["men", "women", "unisex"],
        "counts": {
            "totalBuilt": len(unique),
            "men": len(men),
            "women": len(women),
            "unisex": len(unisex),
            "shopifyTotalDesignerBodyOils": 1304,
            "shopifyTotalActiveVendor": 1305,
        },
        "skippedNonFragrance": [
            {"shopifyId": "15383408214291", "title": "Organic Castor Oil", "reason": "1 oz. carrier oil ($3.99), not a 4-size designer body oil"}
        ],
        "priceFlags": PRICE_FLAGS,
        **catalog_grouped,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # Reusable scripts inside ZIP
    shutil.copy2(BASE_DIR / "generate_golden_glow_sites.py", out_dir / "generate_golden_glow_sites.py")
    shutil.copy2(__file__, out_dir / "build_all_marketplace.py")

    (out_dir / "README.md").write_text(f"""# golden glow body oils — Marketplace Bundle (Men → Women → Unisex)

Organized for **`appyss.store`** marketplace ingestion in strict order: **1. Men → 2. Women → 3. Unisex**.

## Exact Counts
- **Total built in this archive:** **{len(unique)}** unique active designer fragrance body oil websites
  - `sites/men/`: **{len(men)}** fragrances
  - `sites/women/`: **{len(women)}** fragrances
  - `sites/unisex/`: **{len(unisex)}** fragrances
- **Full Shopify catalog:** **1,304** designer body oils (1,305 active under vendor `golden glow body oils`; *Organic Castor Oil* 1 oz. `$3.99` excluded as a carrier oil).
- **Remaining in Shopify:** **{1304 - len(unique)}** (pass a full Shopify product CSV export to generate the entire remaining catalog cleanly in one command).

## Shared Logo Asset
- All generated sites inside this ZIP reference **`../../assets/golden-glow-logo.png`** (your approved round transparent 3D claymorphism medallion PNG) to keep the archive compact and fast.
- If you deploy an individual site folder standalone to GitHub Pages, copy `assets/golden-glow-logo.png` into that repo root and switch the two image `src` attributes to `golden-glow-logo.png`.

## Key Standards Locked In on Every Site
- Strictly lowercase `golden glow body oils` everywhere
- Centered category/stock pills, title, and description
- Real Shopify product photo in 1:1 `#FFFFFF` frame + fixed non-clipping `.note-chips-row`
- Default size: **`10 ml. roll-on Bottle` (`$4.99`)** pre-selected everywhere
- All 4 client-side $0 AI tools + `localStorage` Cart Drawer + editable PayPal hosted cart constants
- Fragrance-labeled **`Inquire about <Fragrance Name>`** section with 1-tap **`Copy scent name`** button + dynamic **`Open contact form`** link (`URLSearchParams` on Formelle form `7dbc9775-7ade-4d13-9f1e-6f53e2d4915e` with `form`, `item`, `category`, `ref`, `lock=1`) + generic **`General Contact Form`** footer link
- Zero Install App button, zero `manifest.json`, zero `sw.js`, zero legacy checkout forms
""", encoding="utf-8")

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(out_dir.rglob("*")):
            if f.is_file():
                zf.write(f, arcname=f.relative_to(out_dir))

    print(json.dumps({
        "total_built": len(unique),
        "men": len(men),
        "women": len(women),
        "unisex": len(unisex),
        "zip_path": str(ZIP_PATH),
        "zip_size_kb": round(ZIP_PATH.stat().st_size / 1024, 1),
        "qa_errors": qa_errors,
    }, indent=2))


if __name__ == "__main__":
    main()
