#!/usr/bin/env python3
"""
fix_product_pages.py
--------------------
Zero-dependency fix script for Golden Glow Body Oils (hagglegoods/golden-glow).

Fixes all 3 live issues on every fragrance page under sites/<cat>/<slug>/index.html
(and patches generate_golden_glow_sites.py in-place if present):

  1. Removes the duplicate top-level `const FORMELLE_BASE_URL` and
     `const FORMELLE_FORM_ID` declarations injected right under
     `const SHARED_CART_KEY = "ggbo_shared_cart_v1";` (keeping the original
     declarations at the top of <script> intact). This fixes the fatal JS
     SyntaxError that left all 12 `.reveal` sections stuck at opacity: 0
     (blank white space) and prevented sizes/cart/checkout JS from running.
  2. Fixes broken relative logo paths on 3-level-deep product pages:
     `../../assets/golden-glow-logo.png` -> `../../../assets/golden-glow-logo.png`
  3. Fixes `.powered-by` CSS `text-transform: lowercase;` -> `text-transform: none;`
     so the footer displays `© Powered by golden glow body oils.` with a capital P
     (matching root index.html while keeping the lowercase brand name).

Leaves completely untouched:
  - Root index.html (including commit 2a4cf64 Sort & Filter modal)
  - CNAME, assets/, catalog.json, README.md
  - PayPal link (E24BSNS7TDUSS) and Formelle ID (7dbc9775-7ade-4d13-9f1e-6f53e2d4915e)

Usage:
  python fix_product_pages.py --dry-run
  python fix_product_pages.py
  python fix_product_pages.py --repo "C:\\Users\\frequ\\Documents\\GitHub\\golden-glow"
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Exact patch patterns
# ---------------------------------------------------------------------------

DUP_FORMELLE_PAT = re.compile(
    r'(const SHARED_CART_KEY = "ggbo_shared_cart_v1";)\s*'
    r'const FORMELLE_BASE_URL = "https://formelle\.appyss\.store/";\s*'
    r'const FORMELLE_FORM_ID = "7dbc9775-7ade-4d13-9f1e-6f53e2d4915e";',
    re.MULTILINE,
)

LOGO_OLD = "../../assets/golden-glow-logo.png"
LOGO_NEW = "../../../assets/golden-glow-logo.png"

POWERED_BY_PAT = re.compile(
    r"(\.powered-by\s*\{\{?[^{}]*?text-transform:\s*)lowercase(\s*;)",
    re.DOTALL,
)

SCRIPT_BLOCK_PAT = re.compile(r"<script(?:\s[^>]*)?>([\s\S]*?)</script>", re.IGNORECASE)


def patch_file(content: str) -> tuple[str, dict[str, int]]:
    """Apply all 3 fixes idempotently. Returns (new_content, counts_dict)."""
    counts = {
        "dup_const_removed": 0,
        "logo_paths_fixed": 0,
        "powered_by_fixed": 0,
    }
    updated = content

    # Fix 1: Remove duplicate const FORMELLE_BASE_URL / FORMELLE_FORM_ID
    updated, n_dup = DUP_FORMELLE_PAT.subn(r"\1", updated)
    counts["dup_const_removed"] = n_dup

    # Fix 2: Fix relative logo path (avoid touching already-fixed ../../../ paths)
    # Match ../../assets/golden-glow-logo.png NOT preceded by ../
    logo_pat = re.compile(r"(?<!\.\./)\.\./\.\./assets/golden-glow-logo\.png")
    updated, n_logo = logo_pat.subn(LOGO_NEW, updated)
    counts["logo_paths_fixed"] = n_logo

    # Fix 3: Fix .powered-by text-transform: lowercase -> none
    updated, n_pow = POWERED_BY_PAT.subn(r"\1none\2", updated)
    counts["powered_by_fixed"] = n_pow

    return updated, counts


def check_js_syntax_with_node(html_text: str) -> tuple[bool, str]:
    """Run `node --check` on the inline <script> block if Node.js is available."""
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "node not installed (skipped)"

    m = SCRIPT_BLOCK_PAT.search(html_text)
    if not m:
        return False, "no <script> block found"

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(m.group(1))
        tmp_path = Path(tf.name)

    try:
        res = subprocess.run(
            [node_bin, "--check", str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if res.returncode == 0:
            return True, "node --check passed (0 syntax errors)"
        return False, (res.stderr or res.stdout).strip()
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fix duplicate const JS error, broken logo paths, and footer capitalization on Golden Glow product pages."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Path to golden-glow repo (default: current directory).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview exact counts without modifying any files.",
    )
    parser.add_argument(
        "--skip-generator",
        action="store_true",
        help="Skip patching generate_golden_glow_sites.py.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    sites_dir = repo / "sites"
    if not sites_dir.is_dir():
        print(f"ERROR: Could not find 'sites/' folder inside {repo}", file=sys.stderr)
        return 1

    pages = sorted(sites_dir.glob("*/*/index.html"))
    if not pages:
        pages = sorted(sites_dir.rglob("index.html"))
    if not pages:
        print(f"ERROR: No product index.html files found under {sites_dir}", file=sys.stderr)
        return 1

    print(f"Found {len(pages)} product page(s) under {sites_dir}")
    print(f"Mode : {'DRY RUN (no files written)' if args.dry_run else 'LIVE PATCH'}")
    print("-" * 64)

    pages_changed = 0
    pages_already_clean = 0
    totals = {
        "dup_const_removed": 0,
        "logo_paths_fixed": 0,
        "powered_by_fixed": 0,
    }
    sample_patched_html: str | None = None

    for page in pages:
        raw = page.read_text(encoding="utf-8")
        new_text, counts = patch_file(raw)
        if new_text != raw:
            pages_changed += 1
            for k in totals:
                totals[k] += counts[k]
            if sample_patched_html is None:
                sample_patched_html = new_text
            if not args.dry_run:
                page.write_text(new_text, encoding="utf-8")
        else:
            pages_already_clean += 1
            if sample_patched_html is None:
                sample_patched_html = raw

    # Optional generator script patch
    gen_path = repo / "generate_golden_glow_sites.py"
    gen_status = "not found"
    if args.skip_generator:
        gen_status = "skipped (--skip-generator)"
    elif gen_path.is_file():
        gen_raw = gen_path.read_text(encoding="utf-8")
        gen_new, gen_counts = patch_file(gen_raw)
        if gen_new != gen_raw:
            summary_bits = [f"{k}={v}" for k, v in gen_counts.items() if v]
            gen_status = ("would patch" if args.dry_run else "patched") + f" ({', '.join(summary_bits)})"
            if not args.dry_run:
                gen_path.write_text(gen_new, encoding="utf-8")
        else:
            gen_status = "already clean"

    # Syntax-check one patched product page <script> via node --check
    js_ok = True
    js_msg = "no sample available"
    if sample_patched_html is not None:
        js_ok, js_msg = check_js_syntax_with_node(sample_patched_html)

    print(f"Pages changed              : {pages_changed}")
    print(f"Pages already clean        : {pages_already_clean}")
    print(f"Duplicate const blocks fix : {totals['dup_const_removed']}")
    print(f"Logo paths fixed           : {totals['logo_paths_fixed']}")
    print(f".powered-by CSS fixed      : {totals['powered_by_fixed']}")
    print(f"Generator script           : {gen_status}")
    print(f"JS syntax check            : {js_msg}")
    print(f"Root index.html / CNAME    : UNTOUCHED")

    if not js_ok:
        print("WARNING: node --check reported a syntax error! Do NOT push yet.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())