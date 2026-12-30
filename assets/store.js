/* golden glow body oils — shared storefront JS (assets/store.js) */
/* Expects window.GGBO_PRODUCT and window.GGBO_SIZES defined inline before loading. */
    // =========================================================================
    // EDITABLE STORE & PAYPAL HOSTED CART CONFIG (PayPal Hosted Cart Only)
    // =========================================================================
    const PAYPAL_CART_MODE = "variants"; // "hosted-cart" | "variants" | "per-size"
    const PAYPAL_MERCHANT_ID = "DYJ2XM3K6SJ9E";
    const PAYPAL_VIEW_CART_URL = "#cartDrawer";
    const PAYPAL_VARIANTS_LINK = "#cartDrawer";
    const FORMELLE_BASE_URL = "https://formelle.appyss.store/";
    const FORMELLE_FORM_ID = "d88cb832-d32e-4ba8-b1d9-818c3bce747a";
    const GENERIC_FORMELLE_URL = "https://formelle.appyss.store/?form=d88cb832-d32e-4ba8-b1d9-818c3bce747a";
    const FORMELLE_FORM_URL = GENERIC_FORMELLE_URL;
    const YOUTUBE_URL = "https://www.youtube.com/@goldenglowoils";

    const PRODUCT = window.GGBO_PRODUCT;
    const FORMELLE_INQUIRY_URL = (() => {
      const u = new URL(FORMELLE_BASE_URL);
      u.searchParams.set("form", FORMELLE_FORM_ID);
      u.searchParams.set("item", PRODUCT.name);
      u.searchParams.set("category", PRODUCT.category);
      u.searchParams.set("ref", PRODUCT.canonicalUrl);
      u.searchParams.set("lock", "1");
      return u.href;
    })();
    const _supportBtnInit = document.getElementById("supportFormBtn");
    if (_supportBtnInit) _supportBtnInit.href = FORMELLE_INQUIRY_URL;
    const STANDARD_SIZES = [{id:"10ml-rollon",label:"10 ml. Roll-on Bottle",shortLabel:"10 ml roll-on",price:4.99,cents:499,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"15ml-bottle",label:"15 ml. Bottle",shortLabel:"15 ml bottle",price:7.99,cents:799,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"1oz-rollon",label:"1 oz. Roll-on Bottle",shortLabel:"1 oz roll-on",price:12.00,cents:1200,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"1oz-bottle",label:"1 oz. Bottle",shortLabel:"1 oz bottle",price:12.00,cents:1200,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"1oz-spray",label:"1 oz. Spray Bottle",shortLabel:"1 oz spray",price:12.00,cents:1200,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"4oz-bottle",label:"4 oz. Bottle",shortLabel:"4 oz bottle",price:27.99,cents:2799,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"8oz-bottle",label:"8 oz. Bottle",shortLabel:"8 oz bottle",price:39.99,cents:3999,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""},{id:"16oz-bottle",label:"16 oz. Bottle",shortLabel:"16 oz bottle",price:49.99,cents:4999,weightLb:"TBD",dimensions:"TBD",stock:null,stockLabel:"In stock",paypalLink:"#cartDrawer",paypalAddToCartUrl:"#cartDrawer",hostedCartButtonId:""}]; window.GGBO_SIZES = STANDARD_SIZES; const SIZES = STANDARD_SIZES; try { const _rc = localStorage.getItem("ggbo_shared_cart_v1"); if (_rc) { const _pc = JSON.parse(_rc); if (Array.isArray(_pc)) { let _ch = false; _pc.forEach((it) => { if (it && (it.sizeId === "1oz-spray" || /1\s*oz\.?\s*spray/i.test(String(it.sizeLabel || ""))) && Math.abs(Number(it.price) - 12.99) < 0.005) { it.price = 12.00; _ch = true; } }); if (_ch) localStorage.setItem("ggbo_shared_cart_v1", JSON.stringify(_pc)); } } } catch (e) {} try { document.querySelectorAll("span").forEach((sp) => { if (sp.children.length === 0 && /^\s*4\s+options\s*$/i.test(sp.textContent || "")) sp.textContent = "8 Options"; }); } catch (e) {}

        const CART_KEY = "ggbo_shared_cart_v1";
    let selectedSizeIndex = 0; // Default: 10 ml. roll-on Bottle ($4.99)
    let quantity = 1;
    let cart = [];

    const fmt = (n) => "$" + Number(n).toFixed(2);
    const toastEl = document.getElementById("toast");
    let toastTimer;
    function showToast(msg) {
      toastEl.textContent = msg;
      toastEl.classList.add("show");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2200);
    }

    // Wire PayPal View Cart links
        // ggbo-sdk-buy-now-wired: route all Buy Now / Pay with PayPal buttons to live SDK cart drawer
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
    });

    // Render Size Buttons
    const sizeGrid = document.getElementById("sizeGrid");
    function renderSizes() {
      sizeGrid.innerHTML = SIZES.map((s, idx) => `
        <button type="button" class="size-btn ${idx === selectedSizeIndex ? "active" : ""}" data-idx="${idx}">
          <span class="sz-name">${s.label}</span>
          <span class="sz-price">${fmt(s.price)} · In stock</span>
        </button>
      `).join("");
      sizeGrid.querySelectorAll(".size-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          selectedSizeIndex = Number(btn.dataset.idx);
          renderSizes();
          updatePricingUI();
        });
      });
    }

    function activeCheckoutLink(size) {
      if (PAYPAL_CART_MODE === "variants") return PAYPAL_VARIANTS_LINK;
      return size.paypalLink || PAYPAL_VARIANTS_LINK;
    }

    function updatePricingUI() {
      const size = SIZES[selectedSizeIndex];
      const subtotal = size.price * quantity;
      document.getElementById("mainPrice").textContent = fmt(size.price);
      document.getElementById("activeSizeBadge").textContent = `${size.label} · In stock`;
      document.getElementById("qtyCount").textContent = String(quantity);
      document.getElementById("subtotalReadout").innerHTML = `${quantity} × ${fmt(size.price)} = <strong>${fmt(subtotal)}</strong>`;
      document.getElementById("addToCartBtn").textContent = `Add to Cart — ${fmt(subtotal)}`;
      const buyBtn = document.getElementById("buyNowBtn");
      buyBtn.textContent = `Buy Now with PayPal — ${fmt(subtotal)}`;
      buyBtn.href = "#cartDrawer";

      document.getElementById("stickySizeLabel").textContent = `${size.label} · Qty ${quantity}`;
      document.getElementById("stickyPrice").textContent = fmt(subtotal);
      document.getElementById("stickyBuyBtn").href = "#cartDrawer";
    }

    document.getElementById("qtyMinus").addEventListener("click", () => {
      if (quantity > 1) { quantity -= 1; updatePricingUI(); }
    });
    document.getElementById("qtyPlus").addEventListener("click", () => {
      quantity += 1;
      updatePricingUI();
    });
    // Shared Cross-Product Cart State (PayPal JS SDK Checkout)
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
          if (location.hostname.endsWith(".pages.dev")) { const msg="Staging QA only. Payments are disabled on this host."; ggboSetSdkStatus(msg,"info");return Promise.reject(new Error(msg)); }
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
          if (location.hostname.endsWith(".pages.dev")) { ggboSetSdkStatus("Staging QA only. No payment will be captured.","info");return Promise.reject(new Error("Staging payments disabled")); }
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
          if (location.hostname.endsWith(".pages.dev")) {ggboSetSdkStatus("Staging QA only. Payments disabled; your test cart is saved.","info");return;}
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
        container.innerHTML = `<p style="color:var(--muted);text-align:center;padding:24px 0;">Your cart is empty. Pick a scent &amp; size to get started.</p>`; ggboSetSdkStatus("");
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
    cart = loadCart();

    // Drawers
    const overlay = document.getElementById("overlay");
    function closeDrawers() {
      overlay.classList.remove("open");
      document.querySelectorAll(".drawer").forEach((d) => d.classList.remove("open"));
    }
    function openDrawer(id) {
      closeDrawers();
      overlay.classList.add("open");
      document.getElementById(id).classList.add("open");
      if (id === "cartDrawer") ggboRenderPayPalButtons(false);
    }
    document.getElementById("openCartBtn").addEventListener("click", () => openDrawer("cartDrawer"));
    document.getElementById("openMenuBtn").addEventListener("click", () => openDrawer("menuDrawer"));
    overlay.addEventListener("click", closeDrawers);
    document.querySelectorAll("[data-close-drawers]").forEach((b) => b.addEventListener("click", closeDrawers));

    // AI Feature 1: Scent Concierge
    const replyEl = document.getElementById("conciergeReply");
    function answerConcierge(rawQ) {
      const q = (rawQ || "").toLowerCase();
      if (q.includes("long") || q.includes("last")) {
        replyEl.innerHTML = `Because <strong>${PRODUCT.name}</strong> is a concentrated alcohol-free body oil, it typically stays close and rich on pulse points for <strong>8–12+ hours</strong>—often longer on moisturized skin.`;
      } else if (q.includes("date") || q.includes("daily") || q.includes("occasion") || q.includes("wear")) {
        replyEl.innerHTML = `Best suited for: <strong>${PRODUCT.occasion}</strong>. Apply lightly for daytime closeness or double up on wrists and collarbones for evening presence.`;
      } else if (q.includes("note") || q.includes("smell") || q.includes("sweet") || q.includes("boozy")) {
        replyEl.innerHTML = `It opens with <strong>${PRODUCT.top.join(", ")}</strong>, blooms into <strong>${PRODUCT.heart.join(", ")}</strong>, and finishes on <strong>${PRODUCT.base.join(", ")}</strong>.`;
      } else if (q.includes("layer") || q.includes("pair")) {
        const pick = PRODUCT.layering[0];
        replyEl.innerHTML = `Try pairing with <strong>${pick.name}</strong> (${pick.tag}): ${pick.desc} Apply the richer oil first, then mist or dab the brighter note on top.`;
      } else if (q.includes("size") || q.includes("bottle") || q.includes("spray")) {
        replyEl.innerHTML = `Start with <strong>10 ml. roll-on Bottle ($4.99)</strong> for pockets/purses, <strong>15 ml. bottle ($7.99)</strong> as our classic signature size, <strong>1 oz. bottle ($12.00)</strong> for vanity value, or <strong>1 oz. Spray Bottle ($12.00)</strong> for quick misting.`;
      } else {
        replyEl.innerHTML = `<strong>${PRODUCT.name}</strong> (${PRODUCT.category}) sits in the <strong>${PRODUCT.family}</strong> family. ${PRODUCT.vibe} Try tapping a quick prompt above for longevity, wear timing, or layering tips!`;
      }
    }
    document.querySelectorAll(".prompt-chip").forEach((chip) => {
      chip.addEventListener("click", () => answerConcierge(chip.dataset.q));
    });
    document.getElementById("conciergeAskBtn").addEventListener("click", () => {
      answerConcierge(document.getElementById("conciergeInput").value);
    });
    document.getElementById("conciergeInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter") answerConcierge(e.target.value);
    });

    // AI Feature 2: Smart Size Recommender
    let quizFreq = "try";
    let quizCarry = "pocket";
    let recommendedIdx = 0;
    function updateQuiz() {
      if (quizCarry === "mist") recommendedIdx = 3;
      else if (quizFreq === "daily" && quizCarry === "vanity") recommendedIdx = 2;
      else if (quizFreq === "try" && quizCarry === "pocket") recommendedIdx = 0;
      else recommendedIdx = 1;
      const sz = SIZES[recommendedIdx];
      document.getElementById("quizResult").innerHTML = `Best match: <strong>${sz.label} — ${fmt(sz.price)}</strong>. Tailored for ${quizFreq === "daily" ? "everyday wearing" : "easy discovery"} and ${quizCarry} use.`;
    }
    document.querySelectorAll("#quizFreq .quiz-pill").forEach((b) => {
      b.addEventListener("click", () => {
        document.querySelectorAll("#quizFreq .quiz-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        quizFreq = b.dataset.freq;
        updateQuiz();
      });
    });
    document.querySelectorAll("#quizCarry .quiz-pill").forEach((b) => {
      b.addEventListener("click", () => {
        document.querySelectorAll("#quizCarry .quiz-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        quizCarry = b.dataset.carry;
        updateQuiz();
      });
    });
    document.getElementById("applyRecommendedSizeBtn").addEventListener("click", () => {
      selectedSizeIndex = recommendedIdx;
      renderSizes();
      updatePricingUI();
      showToast(`Selected ${SIZES[recommendedIdx].shortLabel}`);
    });

    // AI Feature 3: Drydown Timeline Slider
    const slider = document.getElementById("drydownSlider");
    const intensityList = document.getElementById("intensityList");
    const drydownMood = document.getElementById("drydownMood");
    function renderDrydown(val) {
      const t = val / 100;
      if (t < 0.25) drydownMood.textContent = "Opening projection: crisp top notes lead right off the skin.";
      else if (t < 0.6) drydownMood.textContent = "Mid-wear heart: signature character blooms with balanced sillage.";
      else drydownMood.textContent = "Deep drydown: rich base notes hug close for a lasting skin glow.";

      intensityList.innerHTML = PRODUCT.allNotes.slice(0, 7).map((n) => {
        let pct = 50;
        if (n.layer === "top") pct = Math.max(12, Math.round(98 - t * 86));
        else if (n.layer === "heart") pct = Math.round(28 + Math.sin(t * Math.PI) * 70);
        else pct = Math.min(98, Math.round(22 + t * 76));
        return `
          <div class="intensity-row">
            <span class="note-name">${n.name}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
            <span style="text-align:right;color:var(--muted);font-weight:600;">${pct}%</span>
          </div>
        `;
      }).join("");
    }
    slider.addEventListener("input", () => renderDrydown(Number(slider.value)));

    // AI Feature 4: Layering Cards
    document.querySelectorAll(".layer-card").forEach((c) => {
      c.addEventListener("click", () => {
        document.querySelectorAll(".layer-card").forEach((x) => x.classList.remove("active"));
        c.classList.add("active");
      });
    });

    // Scroll-Linked Parallax & Staggered Reveals (honoring prefers-reduced-motion)
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) entry.target.classList.add("visible");
      });
    }, { threshold: 0.14 });
    document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

    const stageObs = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          document.querySelectorAll(".stage-card").forEach((s) => s.classList.remove("active"));
          entry.target.classList.add("active");
        }
      });
    }, { threshold: 0.55 });
    document.querySelectorAll(".stage-card").forEach((el) => stageObs.observe(el));

    if (!prefersReduced) {
      const bottleFrame = document.getElementById("bottleFrame");
      const auraRing = document.getElementById("auraRing");
      const chips = Array.from(document.querySelectorAll(".note-chip"));
      const progressBar = document.getElementById("scrollProgress");
      let ticking = false;
      function onScroll() {
        const y = window.scrollY || 0;
        const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        progressBar.style.width = `${Math.min(100, (y / max) * 100)}%`;
        const heroShift = Math.min(y, 520);
        const scale = Math.max(0.92, 1 - heroShift * 0.00014);
        const rot = heroShift * 0.006;
        bottleFrame.style.transform = `translate3d(0, ${heroShift * 0.08}px, 0) scale(${scale}) rotate(${rot}deg)`;
        auraRing.style.transform = `translate3d(0, ${heroShift * 0.11}px, 0) scale(${1 + heroShift * 0.00025})`;
        chips.forEach((ch) => {
          const speed = Number(ch.dataset.speed || 0.02);
          const dy = Math.max(-4, Math.min(4, heroShift * speed));
          ch.style.transform = `translate3d(0, ${dy}px, 0)`;
        });
        ticking = false;
      }
      window.addEventListener("scroll", () => {
        if (!ticking) {
          ticking = true;
          requestAnimationFrame(onScroll);
        }
      }, { passive: true });
    }

    // Wire Fragrance-Labeled Formelle Inquiry Buttons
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

    // Initial render
    renderSizes();
    updatePricingUI();
    renderCart();
    updateQuiz();
    renderDrydown(Number(slider.value));
  
// Rewrite legacy Formelle links and General Contact Form labels
(function () {
  const OLD_FORM_ID = "7dbc9775-7ade-4d13-9f1e-6f53e2d4915e";
  const NEW_FORM_ID = "d88cb832-d32e-4ba8-b1d9-818c3bce747a";
  const OLD_LABEL = "General Contact Form";
  const NEW_LABEL = "Contact Us";
  function rewriteFormelleLinks() { if (window.GGBO_PRODUCT && typeof window.GGBO_PRODUCT.inquiryUrl === "string") { window.GGBO_PRODUCT.inquiryUrl = window.GGBO_PRODUCT.inquiryUrl.split(OLD_FORM_ID).join(NEW_FORM_ID).split("goldenglow.hagglegoods.store").join("goldenglowbodyoils.store"); } document.querySelectorAll("#cartDrawer .drawer-close, .drawer-close").forEach((btn) => { if (btn && btn.textContent.trim() !== "\u00D7") btn.textContent = "\u00D7"; });
    document.querySelectorAll('a[href*="@hagglegoods"], a[href*="youtube.com/@hagglegoods"]').forEach((a) => { a.setAttribute("href", "https://www.youtube.com/@goldenglowoils"); }); document.querySelectorAll('a[href*="formelle.appyss.store"]').forEach((a) => {
      const href = a.getAttribute("href");
      if (href && (href.includes(OLD_FORM_ID) || href.includes("goldenglow.hagglegoods.store"))) a.setAttribute("href", href.split(OLD_FORM_ID).join(NEW_FORM_ID).split("goldenglow.hagglegoods.store").join("goldenglowbodyoils.store"));
    });
    document.querySelectorAll('a, button, [role="menuitem"], .nav-link, li').forEach((el) => {
      if (!el.textContent || !el.textContent.includes(OLD_LABEL)) return;
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        if (node.nodeValue && node.nodeValue.includes(OLD_LABEL)) node.nodeValue = node.nodeValue.split(OLD_LABEL).join(NEW_LABEL);
      }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", rewriteFormelleLinks);
  else rewriteFormelleLinks();})();(function(){var FORM_URL="https://formelle.appyss.store/?form=d88cb832-d32e-4ba8-b1d9-818c3bce747a";function ensureStyles(){if(document.getElementById("ggboShippingStyle"))return;var st=document.createElement("style");st.id="ggboShippingStyle";st.textContent=".ggbo-ship-overlay{position:fixed;inset:0;z-index:2200;display:none;align-items:center;justify-content:center;padding:18px;background:rgba(17,17,17,0.52);backdrop-filter:blur(2px);-webkit-backdrop-filter:blur(2px);}.ggbo-ship-overlay.is-open{display:flex;}.ggbo-ship-dialog{position:relative;width:100%;max-width:440px;background:#FBF6EC;color:#111111;border:1px solid #E9E2D5;border-radius:16px;padding:26px 24px 24px;box-shadow:0 22px 54px rgba(17,17,17,0.22);font-family:inherit;line-height:1.55;text-align:left;}.ggbo-ship-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid #E9E2D5;}.ggbo-ship-title{margin:0;font-size:1.15rem;font-weight:700;color:#111111;letter-spacing:0.01em;}.ggbo-ship-close{width:34px;height:34px;border-radius:999px;border:1px solid #E9E2D5;background:#FFFFFF;color:#111111;font-size:1.35rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;transition:border-color 0.16s ease,color 0.16s ease,background 0.16s ease;}.ggbo-ship-close:hover,.ggbo-ship-close:focus-visible{border-color:#C8922E;color:#C8922E;background:#FFFFFF;outline:none;}.ggbo-ship-main{margin:0 0 12px;font-size:0.96rem;font-weight:600;color:#111111;}.ggbo-ship-note{margin:0 0 10px;font-size:0.9rem;color:#111111;}.ggbo-ship-note:last-child{margin-bottom:0;}.ggbo-ship-note a{color:#C8922E;font-weight:600;text-decoration:underline;text-underline-offset:2px;}.ggbo-ship-note a:hover,.ggbo-ship-note a:focus-visible{color:#111111;}";document.head.appendChild(st);}function closeMenuDrawer(){var btn=document.querySelector("#menuDrawer [data-close-drawers],[data-close-drawers]");if(btn&&typeof btn.click==="function"){btn.click();}document.querySelectorAll(".drawer,#menuDrawer").forEach(function(d){d.classList.remove("open");});document.querySelectorAll(".overlay,#overlay").forEach(function(o){o.classList.remove("open");});}function ensureModal(){var modal=document.getElementById("ggboShippingModal");if(modal)return modal;ensureStyles();modal=document.createElement("div");modal.className="ggbo-ship-overlay";modal.id="ggboShippingModal";modal.setAttribute("role","dialog");modal.setAttribute("aria-modal","true");modal.setAttribute("aria-labelledby","ggboShippingTitle");modal.setAttribute("aria-hidden","true");modal.innerHTML='<div class="ggbo-ship-dialog"><div class="ggbo-ship-head"><h2 class="ggbo-ship-title" id="ggboShippingTitle">Shipping Information</h2><button type="button" class="ggbo-ship-close" id="ggboShippingClose" aria-label="Close Shipping Information">&times;</button></div><p class="ggbo-ship-main">Orders are usually shipped out the same day or the following business day if the item is in stock.</p><p class="ggbo-ship-note">Shipping only &mdash; no local pickup.</p><p class="ggbo-ship-note">If an item is temporarily out of stock or you have a question about your order, reach out using our <a href="'+FORM_URL+'" target="_blank" rel="noopener noreferrer">Contact Us</a> form.</p></div>';document.body.appendChild(modal);var closeBtn=document.getElementById("ggboShippingClose");function closeModal(){modal.classList.remove("is-open");modal.setAttribute("aria-hidden","true");document.body.style.overflow="";}if(closeBtn)closeBtn.addEventListener("click",closeModal);modal.addEventListener("click",function(e){if(e.target===modal)closeModal();});document.addEventListener("keydown",function(e){if(e.key==="Escape"&&modal.classList.contains("is-open"))closeModal();});return modal;}function openModal(){var modal=ensureModal();closeMenuDrawer();modal.classList.add("is-open");modal.setAttribute("aria-hidden","false");document.body.style.overflow="hidden";var closeBtn=document.getElementById("ggboShippingClose");if(closeBtn)closeBtn.focus();}function initShipping(){ensureModal();var drawer=document.getElementById("menuDrawer");if(!drawer)return;if(!drawer.querySelector("[data-ggbo-community]")){var cSib=drawer.querySelector("nav a, .menu-link, .drawer-body a, .drawer-body button:not(.drawer-close)");var cLink=document.createElement("a");cLink.href="/community/";cLink.setAttribute("data-ggbo-community","true");cLink.textContent="Community";if(cSib&&cSib.className){cLink.className=cSib.className;}var cList=drawer.querySelector("nav ul, ul");if(cList){var cLi=document.createElement("li");cLi.appendChild(cLink);var cTarget=Array.from(cList.children).find(function(item){return /contact us|youtube/i.test(item.textContent||"");});if(cTarget)cList.insertBefore(cLi,cTarget);else cList.appendChild(cLi);}else if(cSib&&cSib.parentNode){cSib.parentNode.insertBefore(cLink,cSib);}else{var cBody=drawer.querySelector(".drawer-body, nav")||drawer;cBody.appendChild(cLink);}}if(drawer.querySelector("[data-ggbo-shipping]"))return;var sibling=drawer.querySelector("nav a, .menu-link, .drawer-body a, .drawer-body button:not(.drawer-close)");var btn=document.createElement("button");btn.type="button";btn.setAttribute("data-ggbo-shipping","true");btn.textContent="Shipping";if(sibling&&sibling.className){btn.className=sibling.className;}btn.style.cssText="display:block;width:100%;text-align:left;background:none;border:0;cursor:pointer;font:inherit;color:inherit;";btn.addEventListener("click",function(e){e.preventDefault();openModal();});var list=drawer.querySelector("nav ul, ul");if(list){var li=document.createElement("li");li.appendChild(btn);var targetLi=Array.from(list.children).find(function(item){return /contact us|youtube/i.test(item.textContent||"");});if(targetLi)list.insertBefore(li,targetLi);else list.appendChild(li);}else if(sibling&&sibling.parentNode){sibling.parentNode.insertBefore(btn,sibling);}else{var body=drawer.querySelector(".drawer-body, nav")||drawer;body.appendChild(btn);}}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",initShipping);else initShipping();})();(function(){
})();
// 3-slide dynamic bottle mockup carousel
function initBottleCarousel() {
  var frame = document.getElementById("bottleFrame");
  if (!frame || frame.hasAttribute("data-ggbo-carousel")) return;
  frame.setAttribute("data-ggbo-carousel", "true");

  var prod = window.GGBO_PRODUCT || {};
  var h1 = document.querySelector("h1");
  var rawName = (prod.name || (h1 ? h1.textContent : "") || "Body Oil").trim();
  var cleanName = rawName.replace(/\s*\((Men|Women|Unisex)\)\s*$/i, "").trim();

  var rawCat = (prod.category || "").trim();
  if (!rawCat) {
    var p = (window.location.pathname || "").toLowerCase();
    if (p.indexOf("/women/") !== -1 || /\(women\)/i.test(rawName)) rawCat = "Women";
    else if (p.indexOf("/unisex/") !== -1 || /\(unisex\)/i.test(rawName)) rawCat = "Unisex";
    else rawCat = "Men";
  }
  var catLabel = rawCat.charAt(0).toUpperCase() + rawCat.slice(1).toLowerCase() + " Body Oil";

  var nameLen = cleanName.length;
  var nameSizeCqw = nameLen > 34 ? "7.6cqw" : nameLen > 26 ? "9cqw" : nameLen > 18 ? "10.5cqw" : "12.5cqw";

  var origImg = frame.querySelector("img");
  var medallionThumbSrc = origImg ? (origImg.currentSrc || origImg.getAttribute("src") || "") : "";

  var smallSrc = "../../../assets/templates/bottles-small-blank.jpg";
  var bulkSrc = "../../../assets/templates/bottles-bulk-blank.jpg";

  var smallLabels = [
    { left: "17.5%", top: "62.0%", width: "11.5%", size: "10 ml. Roll-on", idx: 0 },
    { left: "35.5%", top: "61.0%", width: "15.5%", size: "15 ml.", idx: 1 },
    { left: "56.5%", top: "58.0%", width: "17.5%", size: "1 oz.", idx: 2 },
    { left: "79.5%", top: "58.0%", width: "18.0%", size: "1 oz. Spray", idx: 3 }
  ];

  var bulkLabels = [
    { left: "23.8%", top: "67.0%", width: "17.5%", size: "4 oz. Bottle", idx: 4 },
    { left: "48.0%", top: "59.0%", width: "20.5%", size: "8 oz. Bottle", idx: 5 },
    { left: "75.2%", top: "53.0%", width: "24.0%", size: "16 oz. Bottle", idx: 6 }
  ];

  function buildLabel(cfg) {
    var lbl = document.createElement("div");
    lbl.className = "ggbo-bottle-label";
    lbl.style.left = cfg.left;
    lbl.style.top = cfg.top;
    lbl.style.setProperty("width", cfg.width, "important");
    lbl.style.setProperty("height", "auto", "important");
    lbl.style.setProperty("transform", "translate(-50%, -50%)", "important");

    var ns = "http://www.w3.org/2000/svg"; function el(tag, attrs, text) { var n = document.createElementNS(ns, tag); if (attrs) { for (var k in attrs) { if (attrs.hasOwnProperty(k)) n.setAttribute(k, attrs[k]); } } if (text !== undefined) n.textContent = text; return n; } function wrapName(str) { var words = str.split(/\s+/); if (str.length <= 13 || words.length <= 1) return [str]; if (str.length <= 28) { var bestIdx = 1, bestDiff = 999, acc = 0; for (var i = 0; i < words.length - 1; i++) { acc += words[i].length + (i > 0 ? 1 : 0); var diff = Math.abs(acc - (str.length - acc - 1)); if (diff < bestDiff) { bestDiff = diff; bestIdx = i + 1; } } return [words.slice(0, bestIdx).join(" "), words.slice(bestIdx).join(" ")]; } var lines = [], cur = "", maxLen = Math.ceil(str.length / 3) + 2; for (var j = 0; j < words.length; j++) { var w = words[j]; var test = cur ? cur + " " + w : w; if (test.length > maxLen && cur && lines.length < 2) { lines.push(cur); cur = w; } else { cur = test; } } if (cur) lines.push(cur); return lines; } var nameLines = wrapName(cleanName); var maxLineLen = 0; for (var m = 0; m < nameLines.length; m++) { if (nameLines[m].length > maxLineLen) maxLineLen = nameLines[m].length; } var nameFontSize = nameLines.length === 1 ? (maxLineLen <= 9 ? 28 : maxLineLen <= 12 ? 25 : 22) : (nameLines.length === 2 ? (maxLineLen <= 10 ? 24 : maxLineLen <= 13 ? 21 : 19) : 19); var lh = Math.round(nameFontSize * 1.15); var firstY = 100 - ((nameLines.length - 1) * lh) / 2 - 4; var subY = firstY + (nameLines.length - 1) * lh + (nameLines.length === 1 ? 22 : 20); var topId = "ggbo-arc-top-" + cfg.idx; var botId = "ggbo-arc-bot-" + cfg.idx; var svg = el("svg", { viewBox: "0 0 200 200", xmlns: ns, "aria-hidden": "true" }); svg.style.width = "100%"; svg.style.height = "auto"; svg.style.display = "block"; var defs = el("defs"); defs.appendChild(el("path", { id: topId, d: "M 28,100 A 72,72 0 0,1 172,100" })); defs.appendChild(el("path", { id: botId, d: "M 26,100 A 74,74 0 0,0 174,100" })); svg.appendChild(defs); svg.appendChild(el("circle", { cx: "100", cy: "100", r: "98", fill: "#FFFFFF" })); svg.appendChild(el("circle", { cx: "100", cy: "100", r: "91", fill: "none", stroke: "#B88E3C", "stroke-width": "2.2" })); var topTxt = el("text", { fill: "#231910", "font-size": "13", "font-weight": "500", "font-family": "Georgia, 'Times New Roman', serif", "letter-spacing": "0.35" }); topTxt.appendChild(el("textPath", { href: "#" + topId, startOffset: "50%", "text-anchor": "middle" }, "golden glow body oils")); svg.appendChild(topTxt); for (var li = 0; li < nameLines.length; li++) { svg.appendChild(el("text", { x: "100", y: String(firstY + li * lh), fill: "#231910", "font-family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif", "font-size": String(nameFontSize), "font-weight": "700", "text-anchor": "middle" }, nameLines[li])); } svg.appendChild(el("text", { x: "100", y: String(subY), fill: "#2B2016", "font-family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif", "font-size": "14", "text-anchor": "middle" }, catLabel)); var botTxt = el("text", { fill: "#231910", "font-size": "13", "font-family": "Georgia, 'Times New Roman', serif", "letter-spacing": "0.3" }); botTxt.appendChild(el("textPath", { href: "#" + botId, startOffset: "50%", "text-anchor": "middle" }, cfg.size)); svg.appendChild(botTxt); lbl.appendChild(svg); return lbl;
  }

  function buildMockupSlide(src, altText, labels) {
    var slide = document.createElement("div");
    slide.className = "ggbo-carousel-slide ggbo-carousel-slide--mockup";
    var stage = document.createElement("div");
    stage.className = "ggbo-mockup-stage";
    var img = document.createElement("img");
    img.className = "ggbo-mockup-bg";
    img.src = src;
    img.alt = altText;
    img.loading = "eager";
    stage.appendChild(img);
    for (var i = 0; i < labels.length; i++) {
      stage.appendChild(buildLabel(labels[i]));
    }
    slide.appendChild(stage);
    return slide;
  }

  var slide1 = document.createElement("div");
  slide1.className = "ggbo-carousel-slide ggbo-carousel-slide--medallion";
  while (frame.firstChild) {
    slide1.appendChild(frame.firstChild);
  }

  var slide2 = buildMockupSlide(smallSrc, cleanName + " 4-Bottle Lineup", smallLabels);
  var slide3 = buildMockupSlide(bulkSrc, cleanName + " 4/8/16 oz. Bulk Bottles", bulkLabels);

  var track = document.createElement("div");
  track.className = "ggbo-carousel-track";
  track.appendChild(slide1);
  track.appendChild(slide2);
  track.appendChild(slide3);
  frame.appendChild(track);

  var prevBtn = document.createElement("button");
  prevBtn.type = "button";
  prevBtn.className = "ggbo-carousel-btn ggbo-carousel-prev";
  prevBtn.setAttribute("aria-label", "Previous image");
  prevBtn.innerHTML = "&#8249;";

  var nextBtn = document.createElement("button");
  nextBtn.type = "button";
  nextBtn.className = "ggbo-carousel-btn ggbo-carousel-next";
  nextBtn.setAttribute("aria-label", "Next image");
  nextBtn.innerHTML = "&#8250;";

  frame.appendChild(prevBtn);
  frame.appendChild(nextBtn);

  var dotsWrap = document.createElement("div");
  dotsWrap.className = "ggbo-carousel-dots";
  var dots = [];
  var thumbsWrap = document.createElement("div");
  thumbsWrap.className = "ggbo-carousel-thumbs";
  var thumbSpecs = [
    { src: medallionThumbSrc, label: "Medallion" },
    { src: smallSrc, label: "4-Bottle Lineup" },
    { src: bulkSrc, label: "4/8/16 oz. Bulk" }
  ];
  var thumbs = [];

  var idx = 0;
  function goTo(newIdx) {
    idx = (newIdx + 3) % 3;
    track.style.transform = "translateX(-" + (idx * 100) + "%)";
    for (var j = 0; j < 3; j++) {
      dots[j].classList.toggle("is-active", j === idx);
      thumbs[j].classList.toggle("is-active", j === idx);
    }
  }

  for (var k = 0; k < 3; k++) {
    (function (slideIdx) {
      var d = document.createElement("button");
      d.type = "button";
      d.className = "ggbo-carousel-dot" + (slideIdx === 0 ? " is-active" : "");
      d.setAttribute("aria-label", "Show slide " + (slideIdx + 1));
      d.addEventListener("click", function () { goTo(slideIdx); });
      dotsWrap.appendChild(d);
      dots.push(d);

      var t = document.createElement("button");
      t.type = "button";
      t.className = "ggbo-carousel-thumb" + (slideIdx === 0 ? " is-active" : "");
      var ti = document.createElement("img");
      ti.src = thumbSpecs[slideIdx].src;
      ti.alt = thumbSpecs[slideIdx].label;
      var ts = document.createElement("span");
      ts.textContent = thumbSpecs[slideIdx].label;
      t.appendChild(ti);
      t.appendChild(ts);
      t.addEventListener("click", function () { goTo(slideIdx); });
      thumbsWrap.appendChild(t);
      thumbs.push(t);
    })(k);
  }

  frame.appendChild(dotsWrap);
  if (frame.parentNode) {
    frame.parentNode.insertBefore(thumbsWrap, frame.nextSibling);
  }

  prevBtn.addEventListener("click", function () { goTo(idx - 1); }); var lbZoom = 1, lbIdx = 0; var lbSlides = [slide1, slide2, slide3]; function getLb() { var lb = document.getElementById("ggboLightbox"); if (lb) return lb; lb = document.createElement("div"); lb.id = "ggboLightbox"; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Image zoom view"); lb.innerHTML = '<div class="ggbo-lb-toolbar"><button type="button" class="ggbo-lb-btn ggbo-lb-zoom" aria-label="Toggle zoom">Zoom 2x</button><button type="button" class="ggbo-lb-btn ggbo-lb-close" aria-label="Close">&times;</button></div><button type="button" class="ggbo-lb-nav ggbo-lb-prev" aria-label="Previous slide">&#8249;</button><div class="ggbo-lb-scroll"><div class="ggbo-lb-stage"></div></div><button type="button" class="ggbo-lb-nav ggbo-lb-next" aria-label="Next slide">&#8250;</button>'; document.body.appendChild(lb); var closeBtn = lb.querySelector(".ggbo-lb-close"), zoomBtn = lb.querySelector(".ggbo-lb-zoom"), pBtn = lb.querySelector(".ggbo-lb-prev"), nBtn = lb.querySelector(".ggbo-lb-next"), scrollEl = lb.querySelector(".ggbo-lb-scroll"); closeBtn.addEventListener("click", function (e) { e.stopPropagation(); closeLb(); }); zoomBtn.addEventListener("click", function (e) { e.stopPropagation(); setLbZoom(lbZoom === 1 ? 2 : 1); }); pBtn.addEventListener("click", function (e) { e.stopPropagation(); renderLbSlide(lbIdx - 1); }); nBtn.addEventListener("click", function (e) { e.stopPropagation(); renderLbSlide(lbIdx + 1); }); lb.addEventListener("click", function (e) { if (e.target === lb || e.target === scrollEl) closeLb(); }); document.addEventListener("keydown", function (e) { if (!lb.classList.contains("is-open")) return; if (e.key === "Escape") closeLb(); else if (e.key === "ArrowLeft") renderLbSlide(lbIdx - 1); else if (e.key === "ArrowRight") renderLbSlide(lbIdx + 1); }); return lb; } function setLbZoom(z) { var lb = document.getElementById("ggboLightbox"); if (!lb) return; lbZoom = z; var stage = lb.querySelector(".ggbo-lb-stage"), zoomBtn = lb.querySelector(".ggbo-lb-zoom"); if (stage) stage.classList.toggle("is-zoomed", z === 2); if (zoomBtn) zoomBtn.textContent = z === 2 ? "Zoom 1x" : "Zoom 2x"; } function renderLbSlide(newIdx) { var lb = getLb(); lbIdx = (newIdx + 3) % 3; goTo(lbIdx); var stage = lb.querySelector(".ggbo-lb-stage"); stage.innerHTML = ""; var clone = lbSlides[lbIdx].cloneNode(true); clone.classList.add("ggbo-lb-slide-clone"); var paths = clone.querySelectorAll("path[id^='ggbo-arc-']"); for (var pi = 0; pi < paths.length; pi++) { var oldId = paths[pi].getAttribute("id"); paths[pi].setAttribute("id", oldId.replace("ggbo-arc-", "ggbo-lb-arc-")); } var tps = clone.querySelectorAll("textPath"); for (var ti = 0; ti < tps.length; ti++) { var hr = tps[ti].getAttribute("href") || tps[ti].getAttributeNS("http://www.w3.org/1999/xlink", "href"); if (hr && hr.indexOf("#ggbo-arc-") === 0) { var newHr = hr.replace("#ggbo-arc-", "#ggbo-lb-arc-"); tps[ti].setAttribute("href", newHr); } } stage.appendChild(clone); setLbZoom(1); var scrollEl = lb.querySelector(".ggbo-lb-scroll"); if (scrollEl) { scrollEl.scrollTop = 0; scrollEl.scrollLeft = 0; } } function openLb(slideIdx) { var lb = getLb(); renderLbSlide(slideIdx); lb.classList.add("is-open"); document.body.style.overflow = "hidden"; } function closeLb() { var lb = document.getElementById("ggboLightbox"); if (!lb) return; lb.classList.remove("is-open"); setLbZoom(1); document.body.style.overflow = ""; } for (var si = 0; si < lbSlides.length; si++) { (function (sIdx) { lbSlides[sIdx].style.cursor = "zoom-in"; lbSlides[sIdx].addEventListener("click", function () { if (Math.abs(deltaX) > 20) return; openLb(sIdx); }); })(si); }
  nextBtn.addEventListener("click", function () { goTo(idx + 1); });

  var startX = 0;
  var deltaX = 0;
  frame.addEventListener("touchstart", function (e) {
    if (e.touches && e.touches.length === 1) {
      startX = e.touches[0].clientX;
      deltaX = 0;
    }
  }, { passive: true });
  frame.addEventListener("touchmove", function (e) {
    if (e.touches && e.touches.length === 1) {
      deltaX = e.touches[0].clientX - startX;
    }
  }, { passive: true });
  frame.addEventListener("touchend", function () {
    if (Math.abs(deltaX) > 40) {
      goTo(deltaX < 0 ? idx + 1 : idx - 1);
    }
    deltaX = 0;
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initBottleCarousel);
} else {
  initBottleCarousel();
}(function () { var target = "https://www.youtube.com/@goldenglowoils"; function rewrite() { var links = document.querySelectorAll('a[href*="@hagglegoods"], a[href*="youtube.com/@hagglegoods"]'); for (var i = 0; i < links.length; i++) { if (links[i].getAttribute("href") !== target) links[i].setAttribute("href", target); } } if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", rewrite); } else { rewrite(); } })();
(function(){function run(){try{var p=new URLSearchParams(window.location.search);var o=p.get("owner");if(o==="1"||o==="0"){if(o==="1")localStorage.setItem("ggbo_owner_mode","1");else localStorage.removeItem("ggbo_owner_mode");p.delete("owner");var q=p.toString();window.history.replaceState(null,"",window.location.pathname+(q?"?"+q:"")+window.location.hash);}if(localStorage.getItem("ggbo_owner_mode")!=="1")return;var d=document.getElementById("navDrawer")||document.getElementById("menuDrawer");if(!d||d.querySelector("[data-ggbo-owner-admin]"))return;var a=document.createElement("a");a.href="/admin/index.html";a.setAttribute("data-ggbo-owner-admin","true");a.textContent="Owner Admin";(d.querySelector(".drawer-body,.drawer-nav,.menu-links,nav")||d).appendChild(a);}catch(e){}}if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",run);}else{run();}})();
