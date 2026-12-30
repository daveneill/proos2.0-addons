/* ProOS — Pro 2's Home › Dashboard (register 2203b, Dave 29 Dec 09:14: "dashboard needs to not fill the screen width,
   it is supposed to show like an iPad screen shape as per [1.0]").
   1.0's Homeowner View brought across (pro.html, registers 1418 / 1491 / 1492):
   - the homeowner's page is drawn at THIS screen's own size and scaled to fit the width and the height left, centred
     ("an iPad on an iPad and a mobile on a mobile");
   - held in a box with rounded corners and a thin line round it; above it, only Pro's back pill.
   2203c (Dave 09:40 "I would prefer it be a usable dashboard"): unlike 1.0's still picture (1492), it can be tapped and
   used, with its own back button.
   Delivered by Core (/proos_ui), shown by the platform's own custom page (panel_custom, registered by the door).
   2269 (Dave 31 Dec 08:05 "This is all i have for dashboard ?"): the Dashboard section opens on this page, and it had no
   tabs row — so Screens, Rooms, Channels (and App Tiles for Tech) could not be reached from it. It now carries the
   section's tabs as every other Dashboard page does, read from Core's own menu list with the same rules (hidden items and
   items for other tiers left out). */
(function () {
  if (customElements.get("proos-dashboard-view")) return;
  const DASH = "/static/proos/dashboard.html?in=pro";

  class ProosDashboardView extends HTMLElement {
    constructor() {
      super();
      this._fit = this._fit.bind(this);
      const root = this.attachShadow({ mode: "open" });
      root.innerHTML = `
        <style>
          :host { display: block; height: 100%; overflow: auto; box-sizing: border-box;
            padding: 22px 30px 40px; font-family: var(--ha-font-family-body, -apple-system, BlinkMacSystemFont, sans-serif);
            color: var(--primary-text-color, #fff); }
          .head { display: flex; align-items: center; min-height: 40px; margin-bottom: 18px; }
          .back { display: inline-flex; align-items: center; gap: 6px; height: 40px; border-radius: 20px;
            padding: 0 16px 0 10px; font: 600 15px inherit; font-family: inherit; color: inherit; cursor: pointer;
            border: 0; background: var(--ha-card-background, rgba(255,255,255,0.07)); }
          .back svg { width: 20px; height: 20px; }
          .box { position: relative; overflow: hidden; margin: 0 auto; border-radius: 18px;
            box-shadow: 0 0 0 1px var(--divider-color, rgba(255,255,255,0.12));
            background: var(--primary-background-color, #0b0c10); }
          iframe { position: absolute; left: 0; top: 0; display: block; border: 0;
            background: var(--primary-background-color, #0b0c10); transform-origin: top left; }
          .tabs { display: flex; gap: 6px; margin: -6px 0 18px; border-bottom: 1px solid #23242a; overflow-x: auto; scrollbar-width: none; }
          .tabs:empty { display: none; }
          .tabs a { padding: 10px 14px; font-size: 15px; font-weight: 600; white-space: nowrap; text-decoration: none;
            color: var(--secondary-text-color, #9a9ca5); border-bottom: 2px solid transparent; }
          .tabs a.on { color: #fff; border-bottom-color: #4d63ff; }
          @media (max-width: 700px) { :host { padding: 14px 18px 40px; } }
        </style>
        <div class="head"><button class="back" type="button" aria-label="Back to Home">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg>Home</button></div>
        <div class="tabs"></div>
        <div class="box"><iframe title="Homeowner Dashboard"></iframe></div>`;
      this._box = root.querySelector(".box");
      this._frame = root.querySelector("iframe");
      this._tabs = root.querySelector(".tabs");
      root.querySelector(".back").addEventListener("click", () => {
        history.pushState(null, "", "/");
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      });
    }

    connectedCallback() {
      if (!this._frame.getAttribute("src")) this._frame.setAttribute("src", DASH);
      this._drawTabs();
      window.addEventListener("resize", this._fit);
      this._ro = new ResizeObserver(this._fit);
      this._ro.observe(this);
      requestAnimationFrame(this._fit);
    }

    disconnectedCallback() {
      window.removeEventListener("resize", this._fit);
      if (this._ro) this._ro.disconnect();
    }

    // 2269: the section's tabs — Core's menu list, the same rules as proos-menu-rules (proVisibleSubs / proSectionTabs)
    async _drawTabs() {
      try {
        const ha = document.querySelector("home-assistant");
        const token = ha && ha.hass && ha.hass.auth && ha.hass.auth.data && ha.hass.auth.data.access_token;
        const [menu, who] = await Promise.all([
          fetch("/proos_ui/menu.json", { cache: "no-store" }).then((r) => (r.ok ? r.json() : null)),
          token ? fetch("/api/proos/whoami", { headers: { Authorization: "Bearer " + token } }).then((r) => (r.ok ? r.json() : null)).catch(() => null) : null,
        ]);
        if (!menu || menu.layout !== "tabs" || !Array.isArray(menu.sections)) return;
        const tier = (who && typeof who.tier === "string" && who.tier) || "";
        const panels = (ha && ha.hass && ha.hass.panels) || {};
        const here = location.pathname.replace(/\/+$/, "") || "/";
        for (const sec of menu.sections) {
          const subs = (sec.subs || []).filter((x) => x && typeof x.href === "string" && !x.hide && !x.action
            && (!x.tiers || (!!tier && x.tiers.includes(tier))) && (!x.panel || panels[x.panel]));
          if (!subs.some((x) => x.href.replace(/\/+$/, "") === here)) continue;
          if (subs.length < 2) return;
          this._tabs.innerHTML = "";
          for (const x of subs) {
            const a = document.createElement("a");
            a.href = x.href;
            a.textContent = x.label;
            if (x.href.replace(/\/+$/, "") === here) a.className = "on";
            a.addEventListener("click", (e) => {
              e.preventDefault();
              history.pushState(null, "", x.href);
              window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
            });
            this._tabs.appendChild(a);
          }
          requestAnimationFrame(this._fit);
          return;
        }
      } catch (_e) {
        /* no tabs: the page is still the dashboard */
      }
    }

    // the platform hands every custom page these; this page needs none of them
    set hass(_v) {}
    set narrow(_v) {}
    set route(_v) {}
    set panel(_v) {}

    // 1.0's 1491/1492 fit(): this screen's size, scaled to the width and the height left
    _fit() {
      const cs = getComputedStyle(this);
      const avail = this.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      if (!(avail > 0)) return;
      const W = window.innerWidth;
      const H = window.innerHeight;
      const top = this._box.getBoundingClientRect().top;
      const availH = window.innerHeight - top - (W <= 700 ? 110 : 24);
      const k = Math.max(0.3, Math.min(1, avail / W, availH / H));
      this._box.style.width = Math.round(W * k) + "px";
      this._box.style.height = Math.round(H * k) + "px";
      this._frame.style.width = W + "px";
      this._frame.style.height = H + "px";
      this._frame.style.transform = "scale(" + k + ")";
    }
  }

  customElements.define("proos-dashboard-view", ProosDashboardView);
})();
