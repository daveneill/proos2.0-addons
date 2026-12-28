"""Register 2158/2173 — sign in on the box's own address as the factory installer account and photograph each page at
iPad and phone size. Every sign-in request and the box's answer is printed, and the screen after pressing Sign In is
kept, so a sign-in that does not complete says why."""
import asyncio
from playwright.async_api import async_playwright

B = "http://127.0.0.1:18080"
PAGES = [("1_home", "/"), ("2_settings", "/config/system"), ("3_connect", "/config/proos-connect"),
         ("4_assist", "/config/proos-assist"), ("5_areas", "/config/areas/dashboard"),
         ("6_devices", "/config/devices/dashboard"), ("7_updates", "/config/updates"),
         ("8_health", "/config/repairs"), ("9_people", "/config/person"), ("10_dashboard", "/static/proos/dashboard.html")]
OUT = "/mnt/output/screens"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, size in (("ipad", {"width": 1180, "height": 820}), ("phone", {"width": 390, "height": 844})):
            ctx = await b.new_context(viewport=size, device_scale_factor=2)
            pg = await ctx.new_page()

            async def on_resp(r, name=name):
                if "/auth/" in r.url:
                    try:
                        body = (await r.text())[:220]
                    except Exception:  # noqa: BLE001
                        body = "?"
                    print(f"{name} | {r.request.method} {r.url.replace(B, '')} -> {r.status} {body}")
            pg.on("response", on_resp)
            pg.on("console", lambda m, name=name: print(f"{name} | console {m.type}: {m.text[:200]}") if m.type == "error" else None)
            await pg.goto(B + "/", wait_until="networkidle")
            await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f"{OUT}/{name}_0_signin.png")
            try:
                # 2173: "Password" also names the show-password eye button — fill the boxes themselves
                await pg.locator("input[name=username], input[autocomplete=username]").first.fill("installer", timeout=10000)
                await pg.locator("input[type=password]").first.fill("proos-install", timeout=10000)
                await pg.get_by_role("button", name="Sign In", exact=True).click(timeout=10000)
            except Exception as e:  # noqa: BLE001
                print(name, "sign-in form:", str(e)[:300])
            await pg.wait_for_timeout(10000)
            await pg.screenshot(path=f"{OUT}/{name}_0b_after_signin.png")
            print(name, "after sign-in at", pg.url.replace(B, ""))
            if name == "ipad":   # 2175: what raised each repair, read the platform pages' own way
                for label, msg in (("system manager issues", {"type": "supervisor/api", "endpoint": "/resolution/info", "method": "get"}),
                                   ("platform repairs", {"type": "repairs/list_issues"})):
                    try:
                        r = await pg.evaluate("m => document.querySelector('home-assistant').hass.callWS(m)", msg)
                        print("DIAG", label, str(r)[:1500])
                    except Exception as e:  # noqa: BLE001
                        print("DIAG", label, "failed:", str(e)[:200])
            for nm, path in PAGES:
                try:
                    await pg.goto(B + path, wait_until="networkidle", timeout=30000)
                except Exception as e:  # noqa: BLE001
                    print(name, nm, "load:", str(e)[:120])
                await pg.wait_for_timeout(30000 if nm == "3_connect" else 5000)
                await pg.screenshot(path=f"{OUT}/{name}_{nm}.png")
                txt = await pg.evaluate("document.body.innerText") or ""
                print(name, nm, "| says 'Home Assistant':", "Home Assistant" in txt, "|", " ".join(txt.split())[:160])
            # 2177: with the home's picture on this device (as a commissioned home has), Home, All Areas and a room
            # show it behind the page instead of black
            # 2189: the home's picture chosen ON THE BOX, the way Pro saves it (Core /scenes/photo, entity "home") — a page
            # load asks the box for it and clears a device's copy the box doesn't have, so setting only this browser's
            # copy (2177's first test) photographed black.
            try:
                await pg.goto(B + "/", wait_until="networkidle", timeout=30000)   # a ProOS screen page (the dashboard page has no platform app object)
            except Exception as e:  # noqa: BLE001
                print(name, "home page load:", str(e)[:120])
            await pg.wait_for_timeout(4000)
            r = await pg.evaluate("""async u => { const h = document.querySelector('home-assistant').hass;
                const r = await fetch('/api/proos/scenes/photo', {method: 'POST', headers: {'Authorization': 'Bearer ' + h.auth.data.access_token,
                  'Content-Type': 'application/json'}, body: JSON.stringify({entity_id: 'home', photo: u})});
                return r.status + ' ' + (await r.text()).slice(0, 160); }""",
                "https://images.unsplash.com/photo-1600210492493-0946911123ea?w=1400&q=80")
            print(name, "home picture chosen on the box:", r)
            for nm, path in (("11_home_with_picture", "/"), ("12_areas_with_picture", "/config/areas/dashboard"),
                             ("13_room_with_picture", "/config/areas/area/living_room")):
                try:
                    await pg.goto(B + path, wait_until="networkidle", timeout=30000)
                except Exception as e:  # noqa: BLE001
                    print(name, nm, "load:", str(e)[:120])
                await pg.wait_for_timeout(6000)
                await pg.screenshot(path=f"{OUT}/{name}_{nm}.png")
                try:   # 2189c: why no picture — what is stored, whether the picture layer exists and loads, what sits on top
                    d = await pg.evaluate("""async () => {
                      const u = localStorage.getItem('proos_std_bg');
                      const m = document.querySelector('home-assistant')?.shadowRoot?.querySelector('home-assistant-main');
                      const bg = m?.shadowRoot?.querySelector('.proos-bg');
                      const loads = u ? await new Promise(r => { const i = new Image(); i.onload = () => r('loads ' + i.naturalWidth); i.onerror = () => r('FAILS'); i.src = u; setTimeout(() => r('timeout'), 8000); }) : '-';
                      const stack = []; let el = document.elementFromPoint(innerWidth * 0.7, innerHeight * 0.85);
                      const seen = new Set();
                      const walk = (e) => { while (e && !seen.has(e)) { seen.add(e); const c = getComputedStyle(e);
                          if (c.backgroundColor !== 'rgba(0, 0, 0, 0)' || c.backgroundImage !== 'none') stack.push(e.tagName.toLowerCase() + '.' + (e.className || '') + ' bg=' + c.backgroundColor + ' img=' + c.backgroundImage.slice(0, 40) + ' z=' + c.zIndex);
                          e = e.parentElement || e.getRootNode()?.host; } };
                      walk(el);
                      return {stored: u, layer: !!bg, layerImg: bg ? getComputedStyle(bg).backgroundImage.slice(0, 160) : null, hostAttr: m?.hasAttribute('proos-bg'), loads, top: el?.tagName, painted: stack.slice(0, 12)}; }""")
                    print(name, nm, "PICTURE DIAG", d)
                except Exception as e:  # noqa: BLE001
                    print(name, nm, "picture diag:", str(e)[:160])
            await ctx.close()
        await b.close()

asyncio.run(main())
