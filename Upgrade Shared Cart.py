#!/usr/bin/env python3
"""
upgrade_shared_cart.py
----------------------
Zero-dependency updater for Golden Glow Body Oils (hagglegoods/golden-glow).

What it updates:
  1. All fragrance pages under sites/<category>/<slug>/index.html (1,285 pages)
  2. Optionally patches generate_golden_glow_sites.py in-place so future rebuilds
     keep the same shared cart and streamlined checkout experience.

What it NEVER touches:
  - Root index.html (directory page, commit 9e69df1+ preserved 100%)
  - CNAME, README.md, assets/, catalog.json, or any other repo files

Changes applied to each product page:
  - Shared cross-product localStorage cart key: "ggbo_shared_cart_v1"
  - Safe JSON parsing + cross-tab storage sync
  - Cart items store: slug, title, category, sizeId, sizeLabel, shortLabel,
    price, qty, url, img
  - Clean, dead-simple Cart Drawer UI:
      * Combined item count + estimated subtotal
      * Each item shows thumbnail, linked scent title, size, qty stepper, Remove
      * Compact 2-step hint right above primary checkout button
      * Primary button: "Copy Order & Pay with PayPal" (copies combined summary,
        shows confirmation toast, opens https://www.paypal.com/ncp/payment/E24BSNS7TDUSS)
      * Single secondary button: "Copy Summary Only"
      * Friendly 200-character PayPal note warning with one-tap Formelle link
        when a multi-scent order exceeds 200 characters
  - Cleans up old "View PayPal Cart" labels -> "Pay with PayPal"
  - Removes duplicate drawerPayPalCartBtn and unused #paypal-cart-container

Usage:
  python upgrade_shared_cart.py --dry-run
  python upgrade_shared_cart.py
  python upgrade_shared_cart.py --repo "C:\\Users\\frequ\\Documents\\GitHub\\golden-glow"
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PAYPAL_URL = "https://www.paypal.com/ncp/payment/E24BSNS7TDUSS"
FORMELLE_FORM_ID = "7dbc9775-7ade-4d13-9f1e-6f53e2d4915e"
MARKER = "ggbo_shared_cart_v1"

SHARED_CART_CSS_JS = """    /* Shared Cart & Simple Checkout */
    .cart-item-link { color: inherit; text-decoration: none; font-weight: 700; display: block; line-height: 1.25; }
    .cart-item-link:hover { text-decoration: underline; }
    .cart-note-warning {
      display: none;
      margin-top: 8px;
      padding: 8px 10px;
      border-radius: 10px;
      background: #FFF7E6;
      border: 1px solid #E5C98A;
      color: #6B4E16;
      font-size: 0.78rem;
      line-height: 1.35;
    }
    .cart-note-warning.show { display: block; }
    .cart-note-warning a { color: #8A5A00; font-weight: 700; text-decoration: underline; }
    .checkout-steps-hint {
      margin: 8px 0 6px;
      padding: 8px 12px;
      border-radius: 10px;
      background: #FBF7EE;
      border: 1px solid #E5DCCB;
      color: #4A3B22;
      font-size: 0.78rem;
      line-height: 1.4;
    }
    .checkout-steps-hint ol { margin: 0; padding-left: 16px; }
    .checkout-steps-hint li { margin: 2px 0; }"""

CART_DRAWER_HTML = """  <!-- Cart Drawer -->
  <aside class="drawer" id="cartDrawer" aria-label="Shopping cart">
    <div class="drawer-header">
      <h3>Your Cart</h3>
      <button type="button" class="icon-circle-btn" data-close-drawers aria-label="Close cart">✕</button>
    </div>
    <div class="drawer-body" id="cartItemsContainer"></div>
    <div class="drawer-footer">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:0.9rem;color:var(--muted);font-weight:600;" id="cartItemCount">Estimated Subtotal</span>
        <strong style="font-size:1.25rem;" id="cartSubtotal">$0.00</strong>
      </div>
      <div class="order-summary-box" id="cartOrderSummary">Your cart is empty.</div>
      <div class="cart-note-warning" id="cartNoteWarning"></div>
      <div class="checkout-steps-hint">
        <ol>
          <li>Choose your scents &amp; tap <strong>Copy Order &amp; Pay with PayPal</strong></li>
          <li>Paste your list into PayPal's scent note box &amp; finish checkout</li>
        </ol>
      </div>
      <a href="https://www.paypal.com/ncp/payment/E24BSNS7TDUSS" class="btn-gold" id="cartCheckoutBtn" target="_blank" rel="noopener noreferrer">Copy Order &amp; Pay with PayPal</a>
      <button type="button" class="btn-outline" id="copySummaryBtn">Copy Summary Only</button>
    </div>
  </aside>"""

CART_STATE_JS = r"""    // Shared Cross-Product Cart State
    const SHARED_CART_KEY = "ggbo_shared_cart_v1";
    const FORMELLE_BASE_URL = "https://formelle.appyss.store/";
    const FORMELLE_FORM_ID = "7dbc9775-7ade-4d13-9f1e-6f53e2d4915e";

    function loadCart() {
      try {
        const raw = localStorage.getItem(SHARED_CART_KEY);
        const parsed = JSON.parse(raw || "[]");
        if (!Array.isArray(parsed)) return [];
        return parsed.filter((item) =>
          item &&
          typeof item.slug === "string" &&
          typeof item.sizeLabel === "string" &&
          Number(item.price) >= 0 &&
          Number(item.qty) > 0
        ).map((item) => ({
          slug: item.slug,
          title: String(item.title || item.slug),
          category: String(item.category || ""),
          sizeId: String(item.sizeId || item.sizeLabel),
          sizeLabel: String(item.sizeLabel),
          shortLabel: String(item.shortLabel || item.sizeLabel),
          price: Number(item.price),
          qty: Math.max(1, Math.floor(Number(item.qty) || 1)),
          url: String(item.url || "#"),
          img: String(item.img || "")
        }));
      } catch (e) {
        return [];
      }
    }

    function saveCart() {
      try { localStorage.setItem(SHARED_CART_KEY, JSON.stringify(cart)); } catch (e) {}
    }

    function copyTextFallback(text) {
      return new Promise((resolve, reject) => {
        if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
          navigator.clipboard.writeText(text).then(() => resolve(true)).catch(() => {
            try {
              const ta = document.createElement("textarea");
              ta.value = text;
              ta.setAttribute("readonly", "");
              ta.style.position = "fixed";
              ta.style.left = "-9999px";
              document.body.appendChild(ta);
              ta.select();
              const ok = document.execCommand("copy");
              document.body.removeChild(ta);
              if (ok) resolve(true);
              else reject(new Error("copy failed"));
            } catch (err) {
              reject(err);
            }
          });
        } else {
          try {
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.setAttribute("readonly", "");
            ta.style.position = "fixed";
            ta.style.left = "-9999px";
            document.body.appendChild(ta);
            ta.select();
            const ok = document.execCommand("copy");
            document.body.removeChild(ta);
            if (ok) resolve(true);
            else reject(new Error("copy failed"));
          } catch (err) {
            reject(err);
          }
        }
      });
    }

    function compactSizeLabel(item) {
      const src = String(item.shortLabel || item.sizeLabel || "").toLowerCase();
      if (src.includes("10")) return "10ml";
      if (src.includes("15")) return "15ml";
      if (src.includes("spray")) return "1oz spray";
      if (src.includes("1 oz")) return "1oz";
      return String(item.shortLabel || item.sizeLabel || "").trim();
    }

    function escHtml(str) {
      return String(str || "").replace(/[&<>"']/g, (ch) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[ch]));
    }

    function buildFormelleOrderUrl(summary) {
      const params = new URLSearchParams({
        form: FORMELLE_FORM_ID,
        item: "Multi-scent cart order (" + cart.reduce((a, i) => a + i.qty, 0) + " items)",
        category: "Multi-scent Order",
        ref: window.location.href
      });
      if (summary && summary.length <= 400) params.set("notes", summary);
      return FORMELLE_BASE_URL + "?" + params.toString();
    }

    function addToCart(sizeIdx, qty) {
      const size = SIZES[sizeIdx];
      cart = loadCart();
      const existing = cart.find((item) => item.slug === PRODUCT.slug && item.sizeId === size.id);
      if (existing) {
        existing.qty += qty;
        existing.price = Number(size.price);
        existing.url = window.location.pathname || window.location.href;
        existing.img = PRODUCT.imageUrl || existing.img || "";
      } else {
        cart.push({
          slug: PRODUCT.slug,
          title: PRODUCT.name,
          category: PRODUCT.category,
          sizeId: size.id,
          sizeLabel: size.label,
          shortLabel: size.shortLabel || size.label,
          price: Number(size.price),
          qty: Math.max(1, Math.floor(Number(qty) || 1)),
          url: window.location.pathname || window.location.href,
          img: PRODUCT.imageUrl || ""
        });
      }
      saveCart();
      renderCart();
      showToast(`Added ${qty} × ${size.shortLabel} to cart`);
    }

    function buildSummaryText() {
      if (!cart.length) return "Your cart is empty.";
      let total = 0;
      const parts = cart.map((item) => {
        const sub = item.price * item.qty;
        total += sub;
        return `${item.title} ${compactSizeLabel(item)} x${item.qty} (${fmt(sub)})`;
      });
      return `golden glow: ${parts.join(", ")} | Est. ${fmt(total)}`;
    }

    function renderCart() {
      const totalCount = cart.reduce((acc, i) => acc + i.qty, 0);
      const badgeEl = document.getElementById("cartBadge");
      if (badgeEl) badgeEl.textContent = String(totalCount);

      const countEl = document.getElementById("cartItemCount");
      if (countEl) {
        countEl.textContent = totalCount > 0
          ? `${totalCount} ${totalCount === 1 ? "item" : "items"} · Estimated Subtotal`
          : "Estimated Subtotal";
      }

      const container = document.getElementById("cartItemsContainer");
      let total = 0;
      if (!cart.length) {
        container.innerHTML = `<p style="color:var(--muted);text-align:center;padding:24px 0;">Your cart is empty. Pick a scent &amp; size to get started.</p>`;
      } else {
        container.innerHTML = cart.map((item, idx) => {
          const sub = item.price * item.qty;
          total += sub;
          const imgHtml = item.img
            ? `<img class="cart-thumb" src="${escHtml(item.img)}" alt="${escHtml(item.title)}" />`
            : `<div class="cart-thumb" style="display:flex;align-items:center;justify-content:center;background:#F5EFE2;color:#8A5A00;font-weight:700;">GG</div>`;
          const hrefAttr = escHtml(item.url || "#");
          return `
            <div class="cart-item" data-idx="${idx}">
              ${imgHtml}
              <div>
                <a class="cart-item-link" href="${hrefAttr}">${escHtml(item.title)}</a>
                <div class="cart-item-size">${escHtml(item.sizeLabel)} · ${fmt(item.price)} (${fmt(sub)})</div>
                <div class="cart-item-controls">
                  <div class="mini-stepper">
                    <button type="button" data-action="dec" data-idx="${idx}" aria-label="Decrease quantity">−</button>
                    <span>${item.qty}</span>
                    <button type="button" data-action="inc" data-idx="${idx}" aria-label="Increase quantity">+</button>
                  </div>
                  <button type="button" class="remove-btn" data-action="rm" data-idx="${idx}">Remove</button>
                </div>
              </div>
            </div>
          `;
        }).join("");

        container.querySelectorAll("button[data-action]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const idx = Number(btn.dataset.idx);
            const action = btn.dataset.action;
            const entry = cart[idx];
            if (!entry) return;
            if (action === "inc") entry.qty += 1;
            else if (action === "dec") entry.qty = Math.max(1, entry.qty - 1);
            else if (action === "rm") cart.splice(idx, 1);
            saveCart();
            renderCart();
          });
        });
      }

      document.getElementById("cartSubtotal").textContent = fmt(total);
      const summary = buildSummaryText();
      document.getElementById("cartOrderSummary").textContent = summary;

      const warnEl = document.getElementById("cartNoteWarning");
      if (warnEl) {
        if (cart.length && summary.length > 200) {
          const formUrl = buildFormelleOrderUrl(summary);
          warnEl.innerHTML = `Your list is <strong>${summary.length} characters</strong> (PayPal's note box fits 200). Paste what fits, or <a href="${escHtml(formUrl)}" target="_blank" rel="noopener noreferrer">send your full list via our contact form →</a>`;
          warnEl.classList.add("show");
        } else {
          warnEl.classList.remove("show");
          warnEl.textContent = "";
        }
      }

      const checkoutBtn = document.getElementById("cartCheckoutBtn");
      if (checkoutBtn) checkoutBtn.href = PAYPAL_VARIANTS_LINK;
    }

    document.getElementById("addToCartBtn").addEventListener("click", () => {
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    });
    document.getElementById("stickyAddBtn").addEventListener("click", () => {
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    });
    document.getElementById("copySummaryBtn").addEventListener("click", () => {
      const txt = buildSummaryText();
      if (!cart.length) {
        showToast("Your cart is empty");
        return;
      }
      copyTextFallback(txt)
        .then(() => showToast("Order summary copied!"))
        .catch(() => showToast("Ready to copy from the summary box above"));
    });
    const cartCheckoutEl = document.getElementById("cartCheckoutBtn");
    if (cartCheckoutEl) {
      cartCheckoutEl.addEventListener("click", () => {
        if (!cart.length) return;
        const txt = buildSummaryText();
        copyTextFallback(txt)
          .then(() => showToast("Order copied! Paste into PayPal's scent note box."))
          .catch(() => showToast("Copy from the summary box & paste in PayPal."));
      });
    }
    window.addEventListener("storage", (e) => {
      if (e.key === SHARED_CART_KEY) {
        cart = loadCart();
        renderCart();
      }
    });
    cart = loadCart();"""

CART_INIT_JS = """    const CART_KEY = "ggbo_shared_cart_v1";
    let selectedSizeIndex = 0; // Default: 10 ml. roll-on Bottle ($4.99)
    let quantity = 1;
    let cart = [];"""


def escape_fstring_braces(text: str) -> str:
    """Escape { and } for embedding inside a Python f-string template."""
    return text.replace("{", "{{").replace("}", "}}")


def patch_content(content: str, is_fstring_template: bool = False) -> tuple[str, bool, list[str]]:
    """
    Patch either a built product index.html (is_fstring_template=False)
    or generate_golden_glow_sites.py (is_fstring_template=True).
    Returns (new_content, changed, notes).
    """
    if MARKER in content:
        return content, False, ["already upgraded"]

    notes: list[str] = []
    updated = content

    if is_fstring_template:
        ob, cb = r"\{\{", r"\}\}"
        css_js = escape_fstring_braces(SHARED_CART_CSS_JS)
        cart_state = escape_fstring_braces(CART_STATE_JS)
    else:
        ob, cb = r"\{", r"\}"
        css_js = SHARED_CART_CSS_JS
        cart_state = CART_STATE_JS

    # 1. Remove unused #paypal-cart-container CSS rule and inject shared cart CSS
    pp_css_pat = re.compile(
        rf"\s*#paypal-cart-container\s*{ob}[^{{}}]*{cb}",
        re.MULTILINE,
    )
    if pp_css_pat.search(updated):
        updated = pp_css_pat.sub("\n" + css_js, updated, count=1)
        notes.append("replaced #paypal-cart-container CSS")
    elif "</style>" in updated:
        updated = updated.replace("</style>", "\n" + css_js + "\n  </style>", 1)
        notes.append("injected shared cart CSS")

    # 2. Remove unused HTML placeholder comment + container
    pp_html_pat = re.compile(
        r"\s*<!--\s*PASTE PAYPAL ADD TO CART SNIPPET HERE\s*-->\s*<div id=\"paypal-cart-container\"></div>",
        re.IGNORECASE,
    )
    if pp_html_pat.search(updated):
        updated = pp_html_pat.sub("", updated, count=1)
        notes.append("removed dead #paypal-cart-container HTML")

    # 3. Clean up old "View PayPal Cart" labels -> "Pay with PayPal"
    n_labels = len(re.findall(r"View PayPal Cart", updated))
    if n_labels:
        updated = updated.replace("View PayPal Cart", "Pay with PayPal")
        notes.append(f"renamed {n_labels} 'View PayPal Cart' label(s)")

    # 4. Replace #cartDrawer HTML markup
    drawer_pat = re.compile(
        r"\s*<!--\s*Cart Drawer\s*-->\s*<aside class=\"drawer\" id=\"cartDrawer\".*?</aside>",
        re.DOTALL,
    )
    if not drawer_pat.search(updated):
        return content, False, ["ERROR: #cartDrawer block not found"]
    updated = drawer_pat.sub("\n" + CART_DRAWER_HTML, updated, count=1)
    notes.append("updated #cartDrawer HTML")

    # 5. Update CART_KEY initialization and inline localStorage load
    init_pat = re.compile(
        r"const CART_KEY = \"ggbo_cart_\" \+ PRODUCT\.slug;\s*"
        r"let selectedSizeIndex = 0;[^\n]*\n\s*"
        r"let quantity = 1;\s*"
        r"let cart = \[\];\s*"
        r"try\s*" + ob + r"[\s\S]*?" + cb + r"\s*catch\s*\(e\)\s*" + ob + r"\s*cart = \[\];\s*" + cb,
        re.MULTILINE,
    )
    if init_pat.search(updated):
        updated = init_pat.sub(CART_INIT_JS, updated, count=1)
        notes.append("updated CART_KEY to ggbo_shared_cart_v1")
    else:
        return content, False, ["ERROR: CART_KEY init block not found"]

    # 6. Replace cart state JS block (saveCart -> copySummaryBtn listener)
    cart_js_pat = re.compile(
        r"\s*// Cart State\s*function saveCart\(\)[\s\S]*?"
        r"document\.getElementById\(\"copySummaryBtn\"\)\.addEventListener\(\"click\",[\s\S]*?\)\s*;"
        r"\s*" + cb + r"\);",
        re.MULTILINE,
    )
    if not cart_js_pat.search(updated):
        return content, False, ["ERROR: Cart State JS block not found"]
    updated = cart_js_pat.sub("\n" + cart_state, updated, count=1)
    notes.append("replaced cart JS with shared cart + Copy & Pay flow")

    return updated, True, notes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upgrade Golden Glow product pages to a single shared cross-product cart."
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
        help="Preview changes without modifying any files.",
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
    print(f"Mode: {'DRY RUN (no files written)' if args.dry_run else 'LIVE PATCH'}")
    print("-" * 60)

    patched = 0
    skipped = 0
    errors = 0

    for page in pages:
        raw = page.read_text(encoding="utf-8")
        new_text, changed, notes = patch_content(raw, is_fstring_template=False)
        if any(n.startswith("ERROR:") for n in notes):
            errors += 1
            print(f"[ERROR] {page.relative_to(repo)}: {', '.join(notes)}")
        elif not changed:
            skipped += 1
        else:
            patched += 1
            if not args.dry_run:
                page.write_text(new_text, encoding="utf-8")

    # Patch generator script if present
    gen_path = repo / "generate_golden_glow_sites.py"
    gen_status = "not found"
    if args.skip_generator:
        gen_status = "skipped (--skip-generator)"
    elif gen_path.is_file():
        gen_raw = gen_path.read_text(encoding="utf-8")
        gen_new, gen_changed, gen_notes = patch_content(gen_raw, is_fstring_template=True)
        if any(n.startswith("ERROR:") for n in gen_notes):
            errors += 1
            gen_status = f"ERROR ({', '.join(gen_notes)})"
        elif not gen_changed:
            gen_status = "already upgraded"
        else:
            gen_status = "would patch" if args.dry_run else "patched"
            if not args.dry_run:
                gen_path.write_text(gen_new, encoding="utf-8")

    print(f"Product pages patched : {patched}")
    print(f"Product pages skipped : {skipped} (already upgraded)")
    print(f"Errors                : {errors}")
    print(f"Generator script      : {gen_status}")
    print(f"Root index.html       : UNTOUCHED")
    print(f"PayPal URL preserved  : {PAYPAL_URL}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())