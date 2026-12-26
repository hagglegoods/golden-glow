# golden glow body oils — Complete Catalog Bundle (1285 Websites)

Built from **`products_export_1.csv`** (`agent.zip`), organized strictly in order for **`appyss.store`**:
1. `sites/men/` — **325** fragrances
2. `sites/women/` — **512** fragrances
3. `sites/unisex/` — **448** fragrances

## Counts & Skipped Items
- **Total active built:** **1285** unique `golden glow body oils` fragrances (deduped by Handle; zero missing images)
- **Verified designer pyramids:** **29**
- **Fragrance-family accord profiles (clearly labeled):** **1256**
- **Skipped draft GGBO products:** **122**
- **Skipped non-GGBO items:** **2** (Dillards, Richard Mille)
- **Shopify price standardization:** `1 oz. Spray Bottle` is `$12.00` in CSV for **1283** items (plus 4 oz `$27.99`, 8 oz `$39.99`, 16 oz `$49.99` bulk variants omitted). Every site uses the approved 4-size lineup with **`10 ml. roll-on Bottle` (`$4.99`)** default.

## Deployment: GitHub Pages + 1 Squarespace CNAME Record
- **GitHub Repo:** `hagglegoods/golden-glow`
- **GitHub Pages:** Branch `main`, Folder `/ (root)`
- **Root `CNAME` file (already included):** `goldenglow.hagglegoods.store` (zero per-item `CNAME` files inside `sites/`)
- **Squarespace DNS (1 record only — leave root `hagglegoods.store` records untouched):**
  - Type: `CNAME`
  - Host: `goldenglow`
  - Data / Points to: `hagglegoods.github.io`
  - TTL: `4 hrs`

## Live URL Structure
- Directory: `https://goldenglow.hagglegoods.store/`
- Men: `https://goldenglow.hagglegoods.store/sites/men/<slug>/`
- Women: `https://goldenglow.hagglegoods.store/sites/women/<slug>/`
- Unisex: `https://goldenglow.hagglegoods.store/sites/unisex/<slug>/`

## Shared Logo Asset
- All pages reference **`../../assets/golden-glow-logo.png`** (round transparent 3D claymorphism medallion PNG, header `42px` mobile / `50px` desktop, footer `88px`).
- When deploying an individual site folder standalone to GitHub Pages, copy `assets/golden-glow-logo.png` into that repo root and update the two `src` attributes to `golden-glow-logo.png`.

## Formelle Dynamic Inquiry Links
- Every **Open contact form** button uses `URLSearchParams` on form **`7dbc9775-7ade-4d13-9f1e-6f53e2d4915e`** with `form`, `item`, `category`, `ref`, and `lock=1`.
- Generic **`General Contact Form`** link (no extra params) is included in every footer and menu drawer: `https://formelle.appyss.store/?form=7dbc9775-7ade-4d13-9f1e-6f53e2d4915e`.
- `catalog.json` includes ready-to-use `canonicalUrl` and `inquiryUrl` fields per item.
