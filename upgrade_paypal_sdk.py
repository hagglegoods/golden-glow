#!/usr/bin/env python3
"""
upgrade_paypal_sdk.py
---------------------
Zero-dependency updater for Golden Glow Body Oils (hagglegoods/golden-glow).

Replaces the copy-and-paste checkout inside the shared cart drawer across all
1,285 fragrance pages under sites/ (plus generate_golden_glow_sites.py if present)
with a true Shopify-style, zero-copy-paste PayPal JS SDK checkout passing every
exact line item straight into PayPal automatically.

What it updates:
  1. Injects the live PayPal JS SDK <script> tag before </head>:
     client-id=BAAkq7SF00-EEqRUNLQW3webhSs4YQPckgQ64GAzkGDPMAb5ZEV-K9kNhcjk0lBr8oNpRFUZCy2ANm_oF4
  2. Replaces #cartDrawer footer copy-paste UI with a clean Shopify-style
     subtotal, #paypal-sdk-buttons container, inline status box, and receipt card.
  3. Replaces shared-cart JS block with integer-cent itemized PayPal order
     creation (ggbo_shared_cart_v1), capture, receipt snapshot, cart clear, and
     safe re-render gating (never duplicates buttons or throws on empty cart).
  4. Hooks openDrawer("cartDrawer") to render/sync PayPal buttons on open.

What it NEVER touches:
  - Root index.html, CNAME, assets/, header/footer logos (../../../assets/...)
  - .reveal observers, #sizeGrid, .powered-by (© Powered by golden glow body oils.)
  - Formelle ID 7dbc9775-7ade-4d13-9f1e-6f53e2d4915e and existing top-level const/let

Usage:
  python upgrade_paypal_sdk.py --dry-run
  python upgrade_paypal_sdk.py
  python upgrade_paypal_sdk.py --repo "C:\\Users\\frequ\\Documents\\GitHub\\golden-glow"
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PAYPAL_CLIENT_ID = "BAAkq7SF00-EEqRUNLQW3webhSs4YQPckgQ64GAzkGDPMAb5ZEV-K9kNhcjk0lBr8oNpRFUZCy2ANm_oF4"
PAYPAL_SDK_SRC = (
    f"https://www.paypal.com/sdk/js?client-id={PAYPAL_CLIENT_ID}"
    "&currency=USD&intent=capture&components=buttons"
)
PAYPAL_SDK_TAG = f'  <script src="{PAYPAL_SDK_SRC}"></script>'
MARKER = "paypal-sdk-buttons"

# ---------------------------------------------------------------------------
# Replacement blocks (single braces; escaped automatically for generator f-strings)
# ---------------------------------------------------------------------------

SDK_CSS = """    /* PayPal JS SDK Cart Checkout */
    .sdk-status {
      display: none;
      margin-top: 8px;
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 0.82rem;
      line-height: 1.4;
      background: #FFF7E6;
      border: 1px solid #E5C98A;
      color: #6B4E16;
    }
    .sdk-status.show { display: block; }
    .sdk-status.error { background: #FDF2F2; border-color: #E8B4B4; color: #7A2323; }
    .sdk-status.info { background: #FBF6EC; border-color: #E5DCCB; color: #4A3B22; }
    .sdk-buttons-wrap { min-height: 45px; margin-top: 4px; }
    .sdk-buttons-wrap[hidden] { display: none; }
    .order-receipt {
      display: none;
      padding: 16px;
      border-radius: 14px;
      background: #F4FBF5;
      border: 1.5px solid #9ACFA1;
      color: #1B4D23;
      margin: 4px 0 8px;
    }
    .order-receipt.show { display: block; }
    .order-receipt h4 { margin: 0 0 6px; font-size: 1rem; font-weight: 800; color: #16401D; }
    .order-receipt p { margin: 0 0 8px; font-size: 0.84rem; line-height: 1.4; }
    .order-receipt-list { margin: 0 0 10px; padding-left: 18px; font-size: 0.82rem; line-height: 1.45; }
    .order-receipt-total { font-weight: 800; font-size: 0.92rem; margin-bottom: 10px; }"""

CART_DRAWER_HTML = """  <!-- Cart Drawer -->
  <aside class="drawer" id="cartDrawer" aria-label="Shopping cart">
    <div class="drawer-header">
      <h3>Your Cart</h3>
      <button type="button" class="icon-circle-btn" data-close-drawers aria-label="Close cart">✕</button>
    </div>
    <div class="drawer-body" id="cartItemsContainer"></div>
    <div class="drawer-footer">
      <div class="order-receipt" id="cartOrderReceipt" role="status" aria-live="polite"></div>
      <div id="cartSubtotalRow" style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:0.9rem;color:var(--muted);font-weight:600;" id="cartItemCount">Subtotal</span>
        <strong style="font-size:1.25rem;" id="cartSubtotal">$0.00</strong>
      </div>
      <div class="sdk-status" id="cartSdkStatus" role="status" aria-live="polite"></div>
      <div class="sdk-buttons-wrap" id="paypal-sdk-buttons" hidden></div>
    </div>
  </aside>"""

SHARED_CART_SDK_JS = r"""    // Shared Cross-Product Cart State (PayPal JS SDK Checkout)
    let ggboSdkRendered = false;
    let ggboLastCartEmpty = true;

    function ggboToCents(price) {
      return Math.max(0, Math.round(Number(price || 0) * 100));
    }
    function ggboCentsToVal(cents) {
      return (Math.max(0, Math.round(Number(cents || 0))) / 100).toFixed(2);
    }
    function ggboTrunc(str, maxLen) {
      return String(str || "").trim().slice(0, maxLen);
    }

    function loadCart() {
      try {
        const raw = localStorage.getItem("ggbo_shared_cart_v1");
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
      try { localStorage.setItem("ggbo_shared_cart_v1", JSON.stringify(cart)); } catch (e) {}
    }

    function escHtml(str) {
      return String(str || "").replace(/[&<>"']/g, (ch) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[ch]));
    }

    function ggboSetSdkStatus(msg, tone) {
      const el = document.getElementById("cartSdkStatus");
      if (!el) return;
      if (!msg) {
        el.textContent = "";
        el.className = "sdk-status";
        return;
      }
      el.textContent = msg;
      el.className = "sdk-status show" + (tone ? " " + tone : "");
    }

    function ggboHideReceipt() {
      const rec = document.getElementById("cartOrderReceipt");
      if (rec) {
        rec.classList.remove("show");
        rec.innerHTML = "";
      }
    }

    function ggboShowReceipt(orderId, buyerFirst, totalCents, purchasedItems) {
      const rec = document.getElementById("cartOrderReceipt");
      if (!rec) return;
      const greeting = buyerFirst ? `Thank you, ${escHtml(buyerFirst)}!` : "Thank you for your order!";
      const itemsHtml = purchasedItems.map((it) => {
        const lineCents = ggboToCents(it.price) * it.qty;
        return `<li>${escHtml(it.title)} — ${escHtml(it.sizeLabel)} × ${it.qty} ($${ggboCentsToVal(lineCents)})</li>`;
      }).join("");
      rec.innerHTML = `
        <h4>Order Confirmed</h4>
        <p>${greeting} Your payment has been captured.</p>
        <p><strong>Order ID:</strong> ${escHtml(orderId || "Confirmed")}</p>
        <ul class="order-receipt-list">${itemsHtml}</ul>
        <div class="order-receipt-total">Total Paid: $${ggboCentsToVal(totalCents)} USD</div>
        <button type="button" class="btn-outline" id="ggboKeepShoppingBtn" style="width:100%;">Keep Shopping</button>
      `;
      rec.classList.add("show");
      const keepBtn = document.getElementById("ggboKeepShoppingBtn");
      if (keepBtn) keepBtn.addEventListener("click", closeDrawers);
    }

    function ggboBuildPayPalOrder(cartItems) {
      let itemTotalCents = 0;
      let totalQty = 0;
      const ppItems = cartItems.map((item) => {
        const qty = Math.max(1, Math.floor(Number(item.qty) || 1));
        const unitCents = ggboToCents(item.price);
        itemTotalCents += unitCents * qty;
        totalQty += qty;
        return {
          name: ggboTrunc(`${item.title} — ${item.sizeLabel}`, 127),
          quantity: String(qty),
          unit_amount: { currency_code: "USD", value: ggboCentsToVal(unitCents) },
          category: "PHYSICAL_GOODS"
        };
      });
      const totalValue = ggboCentsToVal(itemTotalCents);
      return {
        description: ggboTrunc(`golden glow body oils order (${totalQty} ${totalQty === 1 ? "item" : "items"})`, 127),
        amount: {
          currency_code: "USD",
          value: totalValue,
          breakdown: {
            item_total: { currency_code: "USD", value: totalValue }
          }
        },
        items: ppItems
      };
    }

    function ggboRenderPayPalButtons(forceRender) {
      const wrap = document.getElementById("paypal-sdk-buttons");
      if (!wrap) return;
      const isEmpty = !cart.length;
      if (isEmpty) {
        wrap.hidden = true;
        wrap.innerHTML = "";
        ggboSdkRendered = false;
        ggboLastCartEmpty = true;
        return;
      }
      wrap.hidden = false;
      const transitionedFromEmpty = ggboLastCartEmpty && !isEmpty;
      ggboLastCartEmpty = false;

      if (!window.paypal || typeof window.paypal.Buttons !== "function") {
        ggboSetSdkStatus("PayPal checkout buttons could not load (an ad blocker or network filter may be blocking paypal.com). Please refresh or disable blockers for checkout.", "error");
        return;
      }
      if (ggboSdkRendered && !forceRender && !transitionedFromEmpty) return;

      wrap.innerHTML = "";
      ggboSdkRendered = true;
      window.paypal.Buttons({
        style: { layout: "vertical", shape: "pill", label: "paypal" },
        createOrder: (_data, actions) => {
          ggboSetSdkStatus("", "");
          const liveItems = loadCart();
          if (!liveItems.length) {
            ggboSetSdkStatus("Your cart is empty. Add a fragrance first.", "info");
            return Promise.reject(new Error("Empty cart"));
          }
          const purchaseUnit = ggboBuildPayPalOrder(liveItems);
          return actions.order.create({
            application_context: {
              shipping_preference: "GET_FROM_FILE",
              brand_name: "golden glow body oils"
            },
            purchase_units: [purchaseUnit]
          });
        },
        onApprove: (_data, actions) => {
          ggboSetSdkStatus("Completing your order...", "info");
          const snapshotItems = loadCart();
          const snapshotCents = snapshotItems.reduce((sum, it) => sum + ggboToCents(it.price) * it.qty, 0);
          return actions.order.capture().then((details) => {
            const orderId = (details && details.id) || "";
            const buyerFirst = (details && details.payer && details.payer.name && details.payer.name.given_name) || "";
            cart = [];
            saveCart();
            ggboSetSdkStatus("", "");
            renderCart();
            ggboShowReceipt(orderId, buyerFirst, snapshotCents, snapshotItems);
          });
        },
        onCancel: () => {
          ggboSetSdkStatus("Payment canceled — your cart is still saved.", "info");
        },
        onError: () => {
          ggboSetSdkStatus("Could not complete PayPal checkout. Your cart is still saved — please try again.", "error");
        }
      }).render("#paypal-sdk-buttons").catch(() => {
        ggboSdkRendered = false;
        ggboSetSdkStatus("PayPal checkout buttons failed to initialize. Please refresh and try again.", "error");
      });
    }

    function addToCart(sizeIdx, qty) {
      ggboHideReceipt();
      ggboSetSdkStatus("", "");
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

    function renderCart() {
      const totalCount = cart.reduce((acc, i) => acc + i.qty, 0);
      const badgeEl = document.getElementById("cartBadge");
      if (badgeEl) badgeEl.textContent = String(totalCount);

      const countEl = document.getElementById("cartItemCount");
      if (countEl) {
        countEl.textContent = totalCount > 0
          ? `${totalCount} ${totalCount === 1 ? "item" : "items"} · Subtotal`
          : "Subtotal";
      }

      const container = document.getElementById("cartItemsContainer");
      let totalCents = 0;
      if (!cart.length) {
        container.innerHTML = `<p style="color:var(--muted);text-align:center;padding:24px 0;">Your cart is empty. Pick a scent &amp; size to get started.</p>`;
      } else {
        container.innerHTML = cart.map((item, idx) => {
          const unitCents = ggboToCents(item.price);
          const lineCents = unitCents * item.qty;
          totalCents += lineCents;
          const imgHtml = item.img
            ? `<img class="cart-thumb" src="${escHtml(item.img)}" alt="${escHtml(item.title)}" />`
            : `<div class="cart-thumb" style="display:flex;align-items:center;justify-content:center;background:#F5EFE2;color:#8A5A00;font-weight:700;">GG</div>`;
          const hrefAttr = escHtml(item.url || "#");
          return `
            <div class="cart-item" data-idx="${idx}">
              ${imgHtml}
              <div>
                <a class="cart-item-link" href="${hrefAttr}">${escHtml(item.title)}</a>
                <div class="cart-item-size">${escHtml(item.sizeLabel)} · $${ggboCentsToVal(unitCents)} ($${ggboCentsToVal(lineCents)})</div>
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

      document.getElementById("cartSubtotal").textContent = "$" + ggboCentsToVal(totalCents);
      const drawerEl = document.getElementById("cartDrawer");
      if (drawerEl && drawerEl.classList.contains("open")) {
        ggboRenderPayPalButtons(false);
      } else if (!cart.length) {
        ggboRenderPayPalButtons(false);
      }
    }

    document.getElementById("addToCartBtn").addEventListener("click", () => {
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    });
    document.getElementById("stickyAddBtn").addEventListener("click", () => {
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    });
    window.addEventListener("storage", (e) => {
      if (e.key === "ggbo_shared_cart_v1") {
        cart = loadCart();
        renderCart();
      }
    });
    cart = loadCart();"""


def escape_fstring(text: str) -> str:
    return text.replace("{", "{{").replace("}", "}}")


def patch_content(content: str, is_fstring_template: bool = False) -> tuple[str, dict[str, int], list[str]]:
    counts = {
        "sdk_tag_added": 0,
        "css_added": 0,
        "drawer_html_updated": 0,
        "cart_js_updated": 0,
        "open_drawer_hooked": 0,
    }
    if MARKER in content:
        return content, counts, ["already upgraded"]

    updated = content
    sdk_css = escape_fstring(SDK_CSS) if is_fstring_template else SDK_CSS
    sdk_js = escape_fstring(SHARED_CART_SDK_JS) if is_fstring_template else SHARED_CART_SDK_JS
    ob, cb = (r"\{\{", r"\}\}") if is_fstring_template else (r"\{", r"\}")

    # 1. Insert PayPal JS SDK <script> tag right before </head>
    if PAYPAL_CLIENT_ID not in updated:
        if "</head>" not in updated:
            return content, counts, ["ERROR: </head> not found"]
        updated = updated.replace("</head>", PAYPAL_SDK_TAG + "\n</head>", 1)
        counts["sdk_tag_added"] = 1

    # 2. Inject SDK CSS right before </style>
    if ".order-receipt" not in updated:
        if "</style>" not in updated:
            return content, counts, ["ERROR: </style> not found"]
        updated = updated.replace("</style>", "\n" + sdk_css + "\n  </style>", 1)
        counts["css_added"] = 1

    # 3. Replace #cartDrawer HTML block
    drawer_pat = re.compile(
        r"  <!-- Cart Drawer -->\s*<aside class=\"drawer\" id=\"cartDrawer\".*?</aside>",
        re.DOTALL,
    )
    if not drawer_pat.search(updated):
        return content, counts, ["ERROR: #cartDrawer HTML block not found"]
    updated = drawer_pat.sub(CART_DRAWER_HTML, updated, count=1)
    counts["drawer_html_updated"] = 1

    # 4. Replace JS block from // Shared Cross-Product Cart State through cart = loadCart();
    cart_js_pat = re.compile(
        r"    // Shared Cross-Product Cart State[\s\S]*?"
        r"window\.addEventListener\(\"storage\",\s*\(e\)\s*=>\s*" + ob + r"[\s\S]*?" + cb + r"\);\s*"
        r"cart = loadCart\(\);",
        re.MULTILINE,
    )
    if not cart_js_pat.search(updated):
        return content, counts, ["ERROR: Shared Cross-Product Cart State JS block not found"]
    updated = cart_js_pat.sub(sdk_js, updated, count=1)
    counts["cart_js_updated"] = 1

    # 5. Hook openDrawer("cartDrawer") to render/sync PayPal buttons cleanly
    open_pat = re.compile(
        r'(function openDrawer\(id\)\s*' + ob + r'\s*closeDrawers\(\);\s*overlay\.classList\.add\("open"\);\s*document\.getElementById\(id\)\.classList\.add\("open"\);\s*)(' + cb + r')',
        re.MULTILINE,
    )
    if open_pat.search(updated):
        updated = open_pat.sub(
            r'\1  if (id === "cartDrawer") ggboRenderPayPalButtons(false);\n    \2',
            updated,
            count=1,
        )
        counts["open_drawer_hooked"] = 1
    else:
        return content, counts, ["ERROR: openDrawer(id) function not found"]

    return updated, counts, []


def check_js_syntax_with_node(html_text: str) -> tuple[bool, str]:
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "node not installed (skipped)"

    # Find inline <script> block (ignore external PayPal SDK <script src="...">)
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
        description="Upgrade Golden Glow product pages to PayPal JS SDK checkout."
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
    totals = {
        "sdk_tag_added": 0,
        "css_added": 0,
        "drawer_html_updated": 0,
        "cart_js_updated": 0,
        "open_drawer_hooked": 0,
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
            if sample_html is None:
                sample_html = raw
        else:
            pages_changed += 1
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
        gen_new, gen_counts, gen_notes = patch_content(gen_raw, is_fstring_template=True)
        if any(n.startswith("ERROR:") for n in gen_notes):
            gen_status = f"skipped (template format differs: {', '.join(gen_notes)})"
        elif gen_new == gen_raw:
            gen_status = "already upgraded"
        else:
            gen_status = "would patch" if args.dry_run else "patched"
            if not args.dry_run:
                gen_path.write_text(gen_new, encoding="utf-8")

    js_ok, js_msg = check_js_syntax_with_node(sample_html) if sample_html else (True, "no sample")

    print(f"Pages changed        : {pages_changed}")
    print(f"Pages already clean  : {pages_clean}")
    print(f"SDK script tag added : {totals['sdk_tag_added']}")
    print(f"SDK CSS added        : {totals['css_added']}")
    print(f"Cart drawer replaced : {totals['drawer_html_updated']}")
    print(f"Cart JS upgraded     : {totals['cart_js_updated']}")
    print(f"openDrawer hooked    : {totals['open_drawer_hooked']}")
    print(f"Errors               : {errors}")
    print(f"Generator script     : {gen_status}")
    print(f"JS syntax check      : {js_msg}")
    print(f"Root index.html/CNAME: UNTOUCHED")

    if errors or not js_ok:
        print("WARNING: errors detected — do NOT push until resolved.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())