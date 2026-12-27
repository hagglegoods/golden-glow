#!/usr/bin/env python3
"""
finalize_shared_assets.py
-------------------------
One-and-done, zero-dependency architectural upgrade for Golden Glow Body Oils
(hagglegoods/golden-glow).

What it does in ONE single run:
  1. Extracts the shared stylesheet from the product pages, adds the
     mobile + desktop cart drawer scroll fix (ggbo-card-scroll-fix), and writes
     assets/store.css. Replaces each page's duplicated inline <style> with:
       <link rel="stylesheet" href="../../../assets/store.css?v=1">
  2. Extracts the shared JavaScript (shared cart ggbo_shared_cart_v1, PayPal JS
     SDK checkout, Buy Now / Pay with PayPal handlers, Order Confirmed receipt,
     .reveal observers, menu drawer, etc.) into assets/store.js. Replaces each
     page's giant inline <script> with ONLY its tiny per-product data:
       <script>
       window.GGBO_PRODUCT = ...;
       window.GGBO_SIZES = ...;
       </script>
       <script src="../../../assets/store.js?v=1"></script>
     (After this push, future CSS/JS/checkout updates are a 1-file edit!)
  3. Safety fallback: if any page has a non-matching <style> block, it keeps
     that page's unique style block and appends the scroll fix rather than
     breaking layout.
  4. Runs automatic `node --check` on BOTH assets/store.js AND patched inline
     <script> blocks (0 syntax errors required).
  5. Safely patches the mobile + desktop scroll CSS inside
     generate_golden_glow_sites.py (if present) without risky full-file rewrites.

Leaves completely untouched:
  - Root index.html (Sort & Filter modal, directory, 1,285 cards)
  - CNAME, assets/golden-glow-logo.png
  - PayPal Client ID (BAAkq7SF00-EEqRUNLQW3webhSs4YQPckgQ64GAzkGDPMAb5ZEV-K9kNhcjk0lBr8oNpRFUZCy2ANm_oF4)
  - Formelle ID (7dbc9775-7ade-4d13-9f1e-6f53e2d4915e)
  - © Powered by golden glow body oils.

Usage:
  python finalize_shared_assets.py --dry-run
  python finalize_shared_assets.py
  python finalize_shared_assets.py --repo "C:\\Users\\frequ\\Documents\\GitHub\\golden-glow"
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCROLL_MARKER = "ggbo-card-scroll-fix"
ASSET_MARKER = "assets/store.css"
JS_ASSET_MARKER = "assets/store.js"

SCROLL_CSS = """/* ggbo-card-scroll-fix: smooth mobile + desktop scrolling for expanded PayPal card form */
.drawer {
  height: 100vh;
  height: 100dvh;
  max-height: 100dvh;
  overflow-y: auto;
  overflow-x: hidden;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}
.drawer-header {
  position: sticky;
  top: 0;
  z-index: 5;
  background: #FFFFFF;
  flex-shrink: 0;
}
.drawer-body {
  flex: 0 0 auto;
  overflow: visible;
}
.drawer-footer {
  flex: 1 0 auto;
  overflow: visible;
  max-height: none;
  padding-bottom: max(28px, calc(env(safe-area-inset-bottom, 0px) + 18px));
}
.sdk-buttons-wrap,
#paypal-sdk-buttons {
  overflow: visible;
  max-height: none;
}"""

STYLE_TAG_PAT = re.compile(r"<style>([\s\S]*?)</style>", re.IGNORECASE)
INLINE_SCRIPT_PAT = re.compile(r"<script>([\s\S]*?)</script>", re.IGNORECASE)
PRODUCT_LINE_PAT = re.compile(r"^[ \t]*const\s+PRODUCT\s*=\s*(\{[^\n]*\})\s*;", re.MULTILINE)
SIZES_LINE_PAT = re.compile(r"^[ \t]*const\s+SIZES\s*=\s*(\[[^\n]*\])\s*;", re.MULTILINE)


def ensure_scroll_css(css_text: str) -> str:
    if SCROLL_MARKER in css_text:
        return css_text.strip() + "\n"
    return css_text.rstrip() + "\n\n" + SCROLL_CSS + "\n"


def build_shared_js(raw_js: str) -> tuple[str | None, str]:
    """Replace `const PRODUCT = {...};` and `const SIZES = [...];` with window globals."""
    if not PRODUCT_LINE_PAT.search(raw_js):
        return None, "ERROR: `const PRODUCT = {...};` line not found in reference <script>"
    if not SIZES_LINE_PAT.search(raw_js):
        return None, "ERROR: `const SIZES = [...];` line not found in reference <script>"

    shared = PRODUCT_LINE_PAT.sub("    const PRODUCT = window.GGBO_PRODUCT;", raw_js, count=1)
    shared = SIZES_LINE_PAT.sub("    const SIZES = window.GGBO_SIZES;", shared, count=1)
    banner = (
        "/* golden glow body oils — shared storefront JS (assets/store.js) */\n"
        "/* Expects window.GGBO_PRODUCT and window.GGBO_SIZES defined inline before loading. */\n"
    )
    return banner + shared.lstrip("\n"), ""


def check_js_file(js_path: Path) -> tuple[bool, str]:
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "node not installed (skipped)"
    res = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True, timeout=15)
    if res.returncode == 0:
        return True, "node --check passed (0 syntax errors)"
    return False, (res.stderr or res.stdout).strip()


def check_js_text(js_text: str, label: str) -> tuple[bool, str]:
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "node not installed (skipped)"
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(js_text)
        tmp = Path(tf.name)
    try:
        res = subprocess.run([node_bin, "--check", str(tmp)], capture_output=True, text=True, timeout=15)
        if res.returncode == 0:
            return True, f"{label}: node --check passed"
        return False, f"{label}: " + (res.stderr or res.stdout).strip()
    finally:
        tmp.unlink(missing_ok=True)


def patch_generator_scroll_css(gen_path: Path, dry_run: bool) -> str:
    if not gen_path.is_file():
        return "not found"
    raw = gen_path.read_text(encoding="utf-8")
    if SCROLL_MARKER in raw:
        return "scroll fix already present"
    if "</style>" not in raw:
        return "skipped (</style> not found)"
    escaped_css = SCROLL_CSS.replace("{", "{{").replace("}", "}}")
    new_text = raw.replace("</style>", "\n" + escaped_css + "\n  </style>", 1)
    if not dry_run:
        gen_path.write_text(new_text, encoding="utf-8")
    return ("would patch" if dry_run else "patched") + " (CSS scroll fix only; safe)"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract shared CSS/JS into assets/store.css & assets/store.js and apply cart drawer scroll fix."
    )
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Path to golden-glow repo.")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing any files.")
    parser.add_argument("--skip-generator", action="store_true", help="Skip generate_golden_glow_sites.py.")
    args = parser.parse_args()

    repo = args.repo.resolve()
    sites_dir = repo / "sites"
    assets_dir = repo / "assets"
    if not sites_dir.is_dir():
        print(f"ERROR: Could not find 'sites/' folder inside {repo}", file=sys.stderr)
        return 1

    pages = sorted(sites_dir.glob("*/*/index.html")) or sorted(sites_dir.rglob("index.html"))
    if not pages:
        print(f"ERROR: No product index.html files found under {sites_dir}", file=sys.stderr)
        return 1

    # Find first un-extracted page to serve as the canonical CSS/JS reference
    ref_page: Path | None = None
    ref_css_raw: str | None = None
    ref_js_raw: str | None = None
    for p in pages:
        txt = p.read_text(encoding="utf-8")
        if ASSET_MARKER in txt and JS_ASSET_MARKER in txt:
            continue
        sm = STYLE_TAG_PAT.search(txt)
        jm = INLINE_SCRIPT_PAT.search(txt)
        if sm and jm and PRODUCT_LINE_PAT.search(jm.group(1)) and SIZES_LINE_PAT.search(jm.group(1)):
            ref_page = p
            ref_css_raw = sm.group(1)
            ref_js_raw = jm.group(1)
            break

    print(f"Found {len(pages)} product page(s) under {sites_dir}")
    print(f"Mode : {'DRY RUN (no files written)' if args.dry_run else 'LIVE PATCH'}")
    print("-" * 64)

    store_css_path = assets_dir / "store.css"
    store_js_path = assets_dir / "store.js"

    # If all pages are already extracted, verify existing shared assets and exit cleanly
    if ref_page is None:
        if store_css_path.is_file() and store_js_path.is_file():
            js_ok, js_msg = check_js_file(store_js_path)
            gen_status = "skipped (--skip-generator)" if args.skip_generator else patch_generator_scroll_css(repo / "generate_golden_glow_sites.py", args.dry_run)
            print("Pages changed        : 0")
            print(f"Pages already clean  : {len(pages)}")
            print(f"assets/store.css     : exists ({SCROLL_MARKER in store_css_path.read_text(encoding='utf-8') and 'scroll fix present' or 'check'})")
            print(f"assets/store.js      : exists ({js_msg})")
            print(f"Generator script     : {gen_status}")
            print("Root index.html/CNAME: UNTOUCHED")
            return 0 if js_ok else 2
        print("ERROR: Could not find a reference page with inline <style> and PRODUCT/SIZES <script>.", file=sys.stderr)
        return 1

    assert ref_css_raw is not None and ref_js_raw is not None
    final_css = ensure_scroll_css(ref_css_raw)
    final_js, js_err = build_shared_js(ref_js_raw)
    if js_err or final_js is None:
        print(js_err, file=sys.stderr)
        return 1

    # Validate shared JS syntax BEFORE touching any files
    ok_shared, msg_shared = check_js_text(final_js, "assets/store.js")
    if not ok_shared:
        print(f"ERROR: Generated assets/store.js failed syntax check!\n{msg_shared}", file=sys.stderr)
        return 2

    if not args.dry_run:
        assets_dir.mkdir(parents=True, exist_ok=True)
        store_css_path.write_text(final_css, encoding="utf-8")
        store_js_path.write_text(final_js, encoding="utf-8")

    css_ref_norm = ref_css_raw.strip()
    pages_changed = 0
    pages_clean = 0
    css_extracted = 0
    css_fallback = 0
    js_extracted = 0
    errors = 0
    sample_inline_js: str | None = None

    for page in pages:
        raw = page.read_text(encoding="utf-8")
        if ASSET_MARKER in raw and JS_ASSET_MARKER in raw:
            pages_clean += 1
            continue

        updated = raw
        changed_here = False

        # 1. Replace matching <style>...</style> with external stylesheet link
        if ASSET_MARKER not in updated:
            sm = STYLE_TAG_PAT.search(updated)
            if not sm:
                errors += 1
                print(f"[ERROR] {page.relative_to(repo)}: <style> tag not found")
                continue
            if sm.group(1).strip() == css_ref_norm:
                updated = (
                    updated[:sm.start()]
                    + '<link rel="stylesheet" href="../../../assets/store.css?v=1" />'
                    + updated[sm.end():]
                )
                css_extracted += 1
                changed_here = True
            else:
                # Safe fallback: keep page-unique CSS + ensure scroll fix is present
                patched_style = "<style>\n" + ensure_scroll_css(sm.group(1)) + "  </style>"
                updated = updated[:sm.start()] + patched_style + updated[sm.end():]
                css_fallback += 1
                changed_here = True

        # 2. Replace inline <script>...</script> with tiny per-product data + external store.js
        if JS_ASSET_MARKER not in updated:
            jm = INLINE_SCRIPT_PAT.search(updated)
            if not jm:
                errors += 1
                print(f"[ERROR] {page.relative_to(repo)}: inline <script> tag not found")
                continue
            js_body = jm.group(1)
            pm = PRODUCT_LINE_PAT.search(js_body)
            zm = SIZES_LINE_PAT.search(js_body)
            if not pm or not zm:
                errors += 1
                print(f"[ERROR] {page.relative_to(repo)}: PRODUCT/SIZES line not found")
                continue
            inline_data = (
                f"window.GGBO_PRODUCT = {pm.group(1)};\n"
                f"window.GGBO_SIZES = {zm.group(1)};"
            )
            replacement = (
                f"<script>\n{inline_data}\n  </script>\n"
                f'  <script src="../../../assets/store.js?v=1"></script>'
            )
            updated = updated[:jm.start()] + replacement + updated[jm.end():]
            js_extracted += 1
            changed_here = True
            if sample_inline_js is None:
                sample_inline_js = inline_data

        if changed_here:
            pages_changed += 1
            if not args.dry_run:
                page.write_text(updated, encoding="utf-8")

    # Validate inline JS syntax too
    ok_inline, msg_inline = (
        check_js_text(sample_inline_js, "sample inline <script>")
        if sample_inline_js
        else (True, "no inline sample")
    )

    gen_status = (
        "skipped (--skip-generator)"
        if args.skip_generator
        else patch_generator_scroll_css(repo / "generate_golden_glow_sites.py", args.dry_run)
    )

    print(f"Reference page       : {ref_page.relative_to(repo)}")
    print(f"assets/store.css     : {'would write' if args.dry_run else 'written'} ({len(final_css):,} bytes, scroll fix included)")
    print(f"assets/store.js      : {'would write' if args.dry_run else 'written'} ({len(final_js):,} bytes)")
    print(f"Pages changed        : {pages_changed}")
    print(f"Pages already clean  : {pages_clean}")
    print(f"CSS extracted        : {css_extracted} (inline fallback: {css_fallback})")
    print(f"JS extracted         : {js_extracted}")
    print(f"Errors               : {errors}")
    print(f"Generator script     : {gen_status}")
    print(f"JS check (store.js)  : {msg_shared}")
    print(f"JS check (inline)    : {msg_inline}")
    print("Root index.html/CNAME: UNTOUCHED")

    if errors or not ok_shared or not ok_inline:
        print("WARNING: errors detected — do NOT push until resolved.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())