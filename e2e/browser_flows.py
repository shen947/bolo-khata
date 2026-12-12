"""End-to-end check of every main flow in real Chrome, judged against the API.
Run against a fresh server with the demo data:
    cd backend && DB_PATH=/tmp/e2e.db uvicorn app.main:app --port 8000
    curl -X PATCH localhost:8000/api/settings -H "content-type: application/json" -d '{"upi_id":"singhstore@okicici"}'
    curl -X PATCH localhost:8000/api/customers/1 -H "content-type: application/json" -d '{"phone":"98200 12345"}'
    pip install playwright && python e2e/browser_flows.py      # CHROME=/path/to/chrome if needed
"""
import asyncio, json, urllib.request
from playwright.async_api import async_playwright
import os
B = os.getenv("BK_URL", "http://127.0.0.1:8000")
def api(path, method="GET", body=None):
    req = urllib.request.Request(B + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())
def bal(name):
    return next((c["balance"] for c in api("/api/customers") if c["name"] == name), None)
results = []
def check(name, ok, info=""):
    results.append((name, ok)); print(("PASS " if ok else "FAIL ") + name, info if not ok else "")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.getenv("CHROME", "/usr/bin/google-chrome"))
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(B + "/#/"); await pg.evaluate("localStorage.setItem('bk_lang','en');localStorage.setItem('bk_welcomed','1')"); await pg.reload(); await pg.wait_for_timeout(800)

        # 1 typed entry -> confirm -> Yes
        r0 = bal("Ramesh Patil")
        await pg.fill("#typeInput", "Ramesh ne 250 ka saman liya kal dega"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#yesBtn", timeout=5000); await pg.click("#yesBtn"); await pg.wait_for_timeout(800)
        check("typed entry saves", bal("Ramesh Patil") == r0 + 250, (r0, bal("Ramesh Patil")))
        check("undo toast visible", await pg.is_visible("#undoBtn"))
        await pg.click("#undoBtn"); await pg.wait_for_timeout(800)
        check("undo cancels", bal("Ramesh Patil") == r0)

        # 2 auto-save after 5 s
        await pg.fill("#typeInput", "Mohan ne 100 ka saman liya"); await pg.click("#typeForm button")
        m0 = bal("Mohan Lal"); await pg.wait_for_selector("#yesBtn"); await pg.wait_for_timeout(7500)
        check("auto-saves after countdown", bal("Mohan Lal") == m0 + 100)

        # 3 No does not save
        await pg.fill("#typeInput", "Mohan ne 999 ka saman liya"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#noBtn"); await pg.click("#noBtn"); await pg.wait_for_timeout(600)
        check("No does not save", bal("Mohan Lal") == m0 + 100)

        # 4 multi
        s0 = bal("Sunita Bhabhi")
        await pg.fill("#typeInput", "Ramesh ne 200 ka saman liya aur Sunita ne 50 jama kiye"); await pg.click("#typeForm button")
        await pg.wait_for_selector(".multi"); n = await pg.locator(".multi li").count(); await pg.click("#yesBtn"); await pg.wait_for_timeout(900)
        check("multi shows 2 rows", n == 2); check("multi saves both", bal("Ramesh Patil") == r0 + 200 and bal("Sunita Bhabhi") == s0 - 50)

        # 5 swap credit -> payment
        await pg.fill("#typeInput", "Kavita ne 30 diye"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#swapBtn"); typ0 = await pg.locator(".slip").get_attribute("class")
        await pg.click("#swapBtn"); await pg.wait_for_timeout(500); typ1 = await pg.locator(".slip").get_attribute("class")
        check("swap flips type", typ0 != typ1, (typ0, typ1)); await pg.click("#noBtn"); await pg.wait_for_timeout(400)

        # 6 ambiguous name -> choose sheet
        api("/api/entries", "POST", {"name": "Ramesh Shinde", "amount": 10, "type": "credit"})
        await pg.fill("#typeInput", "Ramesh ne 40 ka saman liya"); await pg.click("#typeForm button")
        await pg.wait_for_selector(".choices"); ch = await pg.locator(".choices button").count()
        check("ambiguous asks which", ch >= 3, ch)
        await pg.locator(".choices button").first.click(); await pg.wait_for_selector("#noBtn"); await pg.click("#noBtn"); await pg.wait_for_timeout(400)

        # 7 voice queries
        await pg.fill("#typeInput", "Ramesh Patil ka kitna baaki hai"); await pg.click("#typeForm button"); await pg.wait_for_timeout(700)
        check("balance answer", "owes" in (await pg.inner_text("#reply")).lower())
        await pg.fill("#typeInput", "aaj kisse paise lene hain"); await pg.click("#typeForm button"); await pg.wait_for_timeout(700)
        check("brief lists people", await pg.locator("#reply li").count() >= 2)

        # 8 remind by voice -> WhatsApp link with statement link, click logs a reminder
        await pg.fill("#typeInput", "remind Ramesh Patil"); await pg.click("#typeForm button"); await pg.wait_for_timeout(700)
        href = await pg.get_attribute("#reply a.btn.wa", "href")
        check("remind link has statement URL", href and "wa.me/919820012345" in href and "%2Fs%2F" in href, href)
        async with ctx.expect_page() as popup: await pg.click("#reply a.btn.wa")
        await (await popup.value).close(); await pg.wait_for_timeout(800)
        cid = next(c["id"] for c in api("/api/customers") if c["name"] == "Ramesh Patil")
        check("reminder logged", api(f"/api/customers/{cid}")["reminders"] >= 1)

        # 9 example chip
        await pg.click("[data-ex]:nth-child(2)"); await pg.wait_for_selector("#noBtn"); await pg.click("#noBtn"); await pg.wait_for_timeout(300)
        check("example chip runs", True)

        # 10 manual entry form from home
        await pg.click("#newEntry"); await pg.wait_for_selector("#entryForm")
        await pg.fill("#fName", "Naya Grahak"); await pg.fill("#fAmt", "75"); await pg.click("#entryForm button[type=submit]"); await pg.wait_for_timeout(800)
        check("manual entry creates customer", bal("Naya Grahak") == 75)
        await pg.click("#newEntry"); await pg.wait_for_selector("#entryForm"); await pg.click("#entryForm button[type=submit]"); await pg.wait_for_timeout(300)
        check("manual entry validates", "name" in (await pg.inner_text("#fErr")).lower()); await pg.click("#formClose")

        # 11 customer page: got payment via form, cancel entry, promise date
        await pg.goto(B + f"/#/c/{cid}"); await pg.wait_for_timeout(700)
        b0 = bal("Ramesh Patil")
        await pg.click("#addPay"); await pg.wait_for_selector("#fAmt"); await pg.fill("#fAmt", "100"); await pg.click("#entryForm button[type=submit]"); await pg.wait_for_timeout(900)
        check("got payment from customer page", bal("Ramesh Patil") == b0 - 100)
        await pg.locator("[data-cancel]").first.click(); await pg.wait_for_timeout(900)
        check("cancel entry from ledger", bal("Ramesh Patil") == b0)
        rows = await pg.locator(".ledger-table tbody tr").count(); check("ledger rows render", rows > 3)

        # 12 back button discards an open card
        await pg.goto(B + "/#/"); await pg.wait_for_timeout(500)
        await pg.fill("#typeInput", "Ramesh Patil ne 5000 ka saman liya"); await pg.click("#typeForm button"); await pg.wait_for_selector("#yesBtn")
        await pg.go_back(); await pg.wait_for_timeout(7000)
        check("back discards pending card", bal("Ramesh Patil") == b0)

        # 13 customers filter + search
        await pg.goto(B + "/#/customers"); await pg.wait_for_timeout(700)
        allc = await pg.locator("#clist li").count()
        await pg.click("[data-f=overdue]"); od = await pg.locator("#clist li").count()
        await pg.click("[data-f=all]"); await pg.fill("#search", "pappu"); sr = await pg.locator("#clist li").count()
        check("filters and search", allc > od >= 1 and sr == 1, (allc, od, sr))

        # 14 collect page: WhatsApp from list logs + counter
        await pg.goto(B + "/#/collect"); await pg.wait_for_timeout(700)
        async with ctx.expect_page() as popup: await pg.locator(".collect-list a.btn.wa").nth(1).click()
        await (await popup.value).close(); await pg.wait_for_timeout(1200)
        check("collect shows reminded today", "today" in (await pg.inner_text(".page-head")).lower())

        # 15 statement page renders with UPI
        st = api(f"/api/customers/{cid}")["statement_url"]
        sp = await ctx.new_page(); await sp.goto(st); await sp.wait_for_timeout(400)
        check("statement page pay button + QR", await sp.locator("a.pay").count() == 1 and await sp.locator("svg.qr").count() == 1)
        await sp.close()

        # 16 reports
        await pg.goto(B + "/#/reports"); await pg.wait_for_timeout(700)
        check("reports chart", await pg.locator("svg.chart rect").count() == 16)

        # 17 settings: tone + UPI validation + PIN lock/unlock
        await pg.goto(B + "/#/settings"); await pg.wait_for_timeout(700)
        await pg.fill("#upiIn", "bad upi"); await pg.click("#shopForm button[type=submit]"); await pg.wait_for_timeout(300)
        check("upi validation", "@" in await pg.inner_text("#shopMsg"))
        await pg.fill("#upiIn", "singhstore@okicici"); await pg.click("[data-tone=firm]"); await pg.click("#shopForm button[type=submit]"); await pg.wait_for_timeout(500)
        check("tone saved", api("/api/settings")["reminder_tone"] == "firm")
        await pg.fill("#newPin", "1234"); await pg.click("#pinForm button"); await pg.wait_for_timeout(700)
        await pg.click("#lockNow"); await pg.wait_for_timeout(500)
        check("lock screen", await pg.is_visible(".keypad"))
        for k in "1234": await pg.click(f"[data-k='{k}']")
        await pg.click("[data-k=go]"); await pg.wait_for_timeout(900)
        check("unlock works", await pg.is_visible("#mic"))
        await pg.goto(B + "/#/settings"); await pg.wait_for_timeout(600)
        await pg.fill("#curPin", "1234"); await pg.click("#pinRemove"); await pg.wait_for_timeout(600)
        check("pin removed", not api("/api/settings")["pin_enabled"])

        # 17b v2.2: off-script sentences
        await pg.goto(B + "/#/"); await pg.wait_for_timeout(600)
        r0 = bal("Ramesh Patil")
        await pg.fill("#typeInput", "Ramesh Patil ka 50 kam kar do"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#yesBtn", timeout=5000)
        check("kam kar do shows a payment", "payment" in (await pg.get_attribute(".slip", "class") or ""))
        await pg.click("#yesBtn"); await pg.wait_for_timeout(800)
        check("kam kar do lowers the balance", bal("Ramesh Patil") == r0 - 50, (r0, bal("Ramesh Patil")))
        if await pg.is_visible("#toast"): await pg.wait_for_timeout(100)

        await pg.fill("#typeInput", "Mohan ne 120 ka saman liya"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#trace", timeout=5000)
        await pg.click("#trace summary"); await pg.wait_for_timeout(5800)        # longer than the 5 s auto-save
        steps = await pg.inner_text("#trace ol")
        check("trace explains the entry", "Rules parser" in steps and "credit word" in steps, steps[:200])
        check("opening the trace pauses auto-save", await pg.is_visible("#yesBtn"))
        await pg.screenshot(path="/tmp/trace.png", full_page=False)
        await pg.click("#noBtn"); await pg.wait_for_timeout(500)

        m0 = bal("Mohan Lal")
        await pg.fill("#typeInput", "Mohan Lal ne poora hisaab clear kar diya"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#yesBtn", timeout=5000)
        check("settle-up has no countdown", not await pg.is_visible(".countdown"))
        await pg.screenshot(path="/tmp/settle.png", full_page=False)
        await pg.wait_for_timeout(5800)
        check("settle-up waits for a tap", await pg.is_visible("#yesBtn") and bal("Mohan Lal") == m0)
        await pg.click("#yesBtn"); await pg.wait_for_timeout(800)
        check("settle-up clears the balance", bal("Mohan Lal") == 0, bal("Mohan Lal"))

        await pg.fill("#typeInput", "kaun kaun ka paisa baaki hai"); await pg.click("#typeForm button")
        await pg.wait_for_timeout(1200)
        owing = [c for c in api("/api/customers") if c["balance"] > 0]
        check("who owes lists everyone", await pg.locator("#reply .rows li").count() == min(len(owing), 12))
        await pg.screenshot(path="/tmp/dues.png", full_page=False)

        # 17c a11y: a key press pauses auto-save; Tab stays inside the card
        await pg.goto(B + "/#/"); await pg.wait_for_timeout(500)
        await pg.fill("#typeInput", "Pappu ne 30 ka saman liya"); await pg.click("#typeForm button")
        await pg.wait_for_selector("#yesBtn"); await pg.wait_for_timeout(500)
        await pg.keyboard.press("Tab"); await pg.wait_for_timeout(5800)
        check("a key press pauses auto-save", await pg.is_visible("#yesBtn"))
        inside = []
        for _ in range(6):
            await pg.keyboard.press("Tab"); inside.append(await pg.evaluate("!!document.activeElement.closest('#sheetCard')"))
        check("focus stays in the card", all(inside), inside)
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)

        # 17d voice navigation
        await pg.goto(B + "/#/"); await pg.wait_for_timeout(500)
        await pg.fill("#typeInput", "vasooli dikhao"); await pg.click("#typeForm button"); await pg.wait_for_timeout(1200)
        check("'vasooli dikhao' opens Collect", (await pg.evaluate("location.hash")) == "#/collect")

        # 18 language switch
        await pg.goto(B + "/#/settings"); await pg.wait_for_timeout(500)
        await pg.click(".topbar .langs [data-lang=mr]"); await pg.wait_for_timeout(500)
        check("marathi UI", "सेटिंग" in await pg.inner_text(".page-head"))

        check("no console errors", not errs, errs[:3])
        await b.close()
    print(f"\n{sum(ok for _, ok in results)}/{len(results)} passed")
asyncio.run(main())
