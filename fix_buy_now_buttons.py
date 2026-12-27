#!/usr/bin/env python3
"""
fix_buy_now_buttons.py
----------------------
Zero-dependency updater for Golden Glow Body Oils (hagglegoods/golden-glow).

Fixes all remaining hosted PayPal links (paypal.com/ncp/payment/E24BSNS7TDUSS)
across all 1,285 fragrance pages under sites/ (plus generate_golden_glow_sites.py
if present) so every Buy Now / Pay with PayPal button opens the live PayPal
JS SDK cart drawer instead of the old hosted PayPal page.

Button behavior after patch:
  - #buyNowBtn ("Buy Now with PayPal") : adds selected size & qty -> opens #cartDrawer
  - #stickyBuyBtn ("Buy Now")          : adds selected size & qty -> opens #cartDrawer
  - #viewPayPalCartBtn ("Pay with PayPal") : opens #cartDrawer (no double-add)
  - #menuPayPalCartLink ("Pay with PayPal"): opens #cartDrawer (no double-add)

Result:
  - ZERO remaining references to paypal.com/ncp/payment/E24BSNS7TDUSS on product pages.
  - Leaves root index.html, CNAME, assets/, logos, .reveal, #sizeGrid, Formelle ID
    7dbc9775-7ade-4d13-9f1e-6f53e2d4915e, .powered-by, and the PayPal JS SDK drawer
    completely untouched.

Usage:
  python fix_buy_now_buttons.py --dry-run
  python fix_buy_now_buttons.py
  python fix_buy_now_buttons.py --repo "C:\\Users\\frequ\\Documents\\GitHub\\golden-glow"
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OLD_NCP_URL = "https://www.paypal.com/ncp/payment/E24BSNS7TDUSS"
MARKER = "ggbo-sdk-buy-now-wired"

ANCHOR_IDS = (
    "buyNowBtn",
    "viewPayPalCartBtn",
    "stickyBuyBtn",
    "menuPayPalCartLink",
)

HANDLER_JS = """    // ggbo-sdk-buy-now-wired: route all Buy Now / Pay with PayPal buttons to live SDK cart drawer
    ["buyNowBtn", "stickyBuyBtn"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.href = "#cartDrawer";
      el.removeAttribute("target");
      el.removeAttribute("rel");
      el.addEventListener("click", (e) => {
        e.preventDefault();
        addToCart(selectedSizeIndex, quantity);
        openDrawer("cartDrawer");
      });
    });
    ["viewPayPalCartBtn", "menuPayPalCartLink"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.href = "#cartDrawer";
      el.removeAttribute("target");
      el.removeAttribute("rel");
      el.addEventListener("click", (e) => {
        e.preventDefault();
        openDrawer("cartDrawer");
      });
    });"""


def escape_fstring(text: str) -> str:
    return text.replace("{", "{{").replace("}", "}}")


def patch_content(content: str, is_fstring_template: bool = False) -> tuple[str, dict[str, int], list[str]]:
    counts = {
        "html_buttons_cleaned": 0,
        "ncp_urls_replaced": 0,
        "hosted_ids_cleared": 0,
        "handlers_added": 0,
    }
    if MARKER in content:
        return content, counts, ["already upgraded"]

    updated = content

    # 1. Clean target="_blank" / rel="noopener noreferrer" and set href="#cartDrawer" on the 4 anchors
    for btn_id in ANCHOR_IDS:
        pat = re.compile(
            rf'(<a\s+[^>]*id="{btn_id}"[^>]*>)',
            re.IGNORECASE,
        )
        m = pat.search(updated)
        if m:
            tag = m.group(1)
            new_tag = re.sub(r'href="[^"]*"', 'href="#cartDrawer"', tag)
            new_tag = re.sub(r'\s+target="[^"]*"', "", new_tag)
            new_tag = re.sub(r'\s+rel="[^"]*"', "", new_tag)
            if new_tag != tag:
                updated = updated[:m.start(1)] + new_tag + updated[m.end(1):]
                counts["html_buttons_cleaned"] += 1

    # 2. Replace all occurrences of the hosted NCP URL with "#cartDrawer"
    n_ncp = updated.count(OLD_NCP_URL)
    if n_ncp:
        updated = updated.replace(OLD_NCP_URL, "#cartDrawer")
        counts["ncp_urls_replaced"] = n_ncp

    # 3. Clear remaining hostedCartButtonId values ("E24BSNS7TDUSS")
    n_hid = updated.count('"hostedCartButtonId": "E24BSNS7TDUSS"')
    if n_hid:
        updated = updated.replace(
            '"hostedCartButtonId": "E24BSNS7TDUSS"',
            '"hostedCartButtonId": ""',
        )
        counts["hosted_ids_cleared"] = n_hid

    # 4. Also replace any standalone E24BSNS7TDUSS references if present
    # (none expected after steps 2-3, but check safely)
    updated = re.sub(
        r'(const\s+PAYPAL_VIEW_CART_URL\s*=\s*)"[^"]*";',
        r'\1"#cartDrawer";',
        updated,
    )
    updated = re.sub(
        r'(const\s+PAYPAL_VARIANTS_LINK\s*=\s*)"[^"]*";',
        r'\1"#cartDrawer";',
        updated,
    )

    # 5. Update activeCheckoutLink calls in updatePricingUI() to "#cartDrawer"
    updated = updated.replace("buyBtn.href = activeCheckoutLink(size);", 'buyBtn.href = "#cartDrawer";')
    updated = updated.replace(
        'document.getElementById("stickyBuyBtn").href = activeCheckoutLink(size);',
        'document.getElementById("stickyBuyBtn").href = "#cartDrawer";',
    )

    # 6. Neutralize old loop that overwrote viewPayPalCartBtn / menuPayPalCartLink hrefs
    ob, cb = (r"\{\{", r"\}\}") if is_fstring_template else (r"\{", r"\}")
    old_loop_pat = re.compile(
        r'\["viewPayPalCartBtn",\s*"menuPayPalCartLink",\s*"drawerPayPalCartBtn"\]\.forEach\(\(id\)\s*=>\s*'
        + ob + r'[\s\S]*?' + cb + r'\);',
        re.MULTILINE,
    )
    handler_code = escape_fstring(HANDLER_JS) if is_fstring_template else HANDLER_JS
    if old_loop_pat.search(updated):
        updated = old_loop_pat.sub(handler_code, updated, count=1)
        counts["handlers_added"] = 1
    else:
        # Fallback: insert right after closeDrawers/openDrawer setup
        anchor = 'document.getElementById("openMenuBtn").addEventListener("click", () => openDrawer("menuDrawer"));'
        if anchor in updated:
            updated = updated.replace(anchor, anchor + "\n" + handler_code, 1)
            counts["handlers_added"] = 1
        else:
            return content, counts, ["ERROR: insertion anchor not found for Buy Now handlers"]

    return updated, counts, []


def check_js_syntax_with_node(html_text: str) -> tuple[bool, str]:
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "node not installed (skipped)"

    scripts = re.findall(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html_text, flags=re.IGNORECASE)
    inline_scripts = [s for s in scripts if s.strip()]
    if not inline_scripts:
        return False, "no inline <script> block found"

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(inline_scripts[0])
        tmp_path = Path(tf.name)

    try:
        res = subprocess.run([node_bin, "--check", str(tmp_path)], capture_output=True, text=True, timeout=15)
        if res.returncode == 0:
            return True, "node --check passed (0 syntax errors)"
        return False, (res.stderr or res.stdout).strip()
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Wire all Buy Now / Pay with PayPal buttons to the live PayPal JS SDK cart drawer."
    )
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Path to golden-glow repo.")
    parser.add_argument("--dry-run", action="store_true", help="Preview counts without writing files.")
    parser.add_argument("--skip-generator", action="store_true", help="Skip generate_golden_glow_sites.py.")
    args = parser.parse_args()

    repo = args.repo.resolve()
    sites_dir = repo / "sites"
    if not sites_dir.is_dir():
        print(f"ERROR: Could not find 'sites/' folder inside {repo}", file=sys.stderr)
        return 1

    pages = sorted(sites_dir.glob("*/*/index.html")) or sorted(sites_dir.rglob("index.html"))
    if not pages:
        print(f"ERROR: No product index.html files found under {sites_dir}", file=sys.stderr)
        return 1

    print(f"Found {len(pages)} product page(s) under {sites_dir}")
    print(f"Mode : {'DRY RUN (no files written)' if args.dry_run else 'LIVE PATCH'}")
    print("-" * 64)

    pages_changed = 0
    pages_clean = 0
    errors = 0
    remaining_ncp = 0
    totals = {
        "html_buttons_cleaned": 0,
        "ncp_urls_replaced": 0,
        "hosted_ids_cleared": 0,
        "handlers_added": 0,
    }
    sample_html: str | None = None

    for page in pages:
        raw = page.read_text(encoding="utf-8")
        new_text, counts, notes = patch_content(raw, is_fstring_template=False)
        if any(n.startswith("ERROR:") for n in notes):
            errors += 1
            print(f"[ERROR] {page.relative_to(repo)}: {', '.join(notes)}")
        elif new_text == raw:
            pages_clean += 1
            remaining_ncp += raw.count("ncp/payment/E24BSNS7TDUSS")
            if sample_html is None:
                sample_html = raw
        else:
            pages_changed += 1
            remaining_ncp += new_text.count("ncp/payment/E24BSNS7TDUSS")
            for k in totals:
                totals[k] += counts[k]
            if sample_html is None:
                sample_html = new_text
            if not args.dry_run:
                page.write_text(new_text, encoding="utf-8")

    gen_path = repo / "generate_golden_glow_sites.py"
    gen_status = "not found"
    if args.skip_generator:
        gen_status = "skipped (--skip-generator)"
    elif gen_path.is_file():
        gen_raw = gen_path.read_text(encoding="utf-8")
        gen_new, _gen_counts, gen_notes = patch_content(gen_raw, is_fstring_template=True)
        if any(n.startswith("ERROR:") for n in gen_notes):
            gen_status = f"skipped (template differs: {', '.join(gen_notes)})"
        elif gen_new == gen_raw:
            gen_status = "already upgraded"
        else:
            gen_status = "would patch" if args.dry_run else "patched"
            if not args.dry_run:
                gen_path.write_text(gen_new, encoding="utf-8")

    js_ok, js_msg = check_js_syntax_with_node(sample_html) if sample_html else (True, "no sample")

    print(f"Pages changed          : {pages_changed}")
    print(f"Pages already clean    : {pages_clean}")
    print(f"HTML buttons cleaned   : {totals['html_buttons_cleaned']}")
    print(f"Hosted NCP URLs fixed  : {totals['ncp_urls_replaced']}")
    print(f"Hosted IDs cleared     : {totals['hosted_ids_cleared']}")
    print(f"Click handlers wired   : {totals['handlers_added']}")
    print(f"Remaining NCP refs     : {remaining_ncp}")
    print(f"Errors                 : {errors}")
    print(f"Generator script       : {gen_status}")
    print(f"JS syntax check        : {js_msg}")
    print(f"Root index.html / CNAME: UNTOUCHED")

    if errors or not js_ok or remaining_ncp > 0:
        print("WARNING: issue detected — do NOT push until resolved.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())