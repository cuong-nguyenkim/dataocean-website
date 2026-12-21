#!/usr/bin/env python3
"""Xuất bản PDF của white paper từ trang white-paper/index.html.

Chạy sau tools/build.py:  python3 tools/make_pdf.py
Cần: pip install playwright (và một trình duyệt Chromium/Chrome; đặt biến CHROME
nếu muốn chỉ định đường dẫn). Tên file PDF và số phiên bản lấy từ src/white-paper/meta.json.
"""
import asyncio, functools, http.server, json, os, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
META = json.loads((ROOT / "src" / "white-paper" / "meta.json").read_text(encoding="utf-8"))
FOOTER = ('<div style="width:100%;font-size:7.5pt;color:#566079;padding:0 16mm;display:flex;'
          'justify-content:space-between;font-family:sans-serif"><span>Data Ocean Platform · White paper · '
          'Phiên bản ' + META["version"] + '</span><span><span class="pageNumber"></span>/'
          '<span class="totalPages"></span></span></div>')


async def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = ROOT / "white-paper" / META["pdf"]
    async with async_playwright() as p:
        opts = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME"):
            opts["executable_path"] = os.environ["CHROME"]
        browser = await p.chromium.launch(**opts)
        page = await browser.new_page(viewport={"width": 1100, "height": 900})
        await page.goto("http://127.0.0.1:%d/white-paper/" % srv.server_address[1])
        await page.wait_for_timeout(1200)
        await page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True,
                       display_header_footer=True, header_template="<span></span>", footer_template=FOOTER)
        await browser.close()
    srv.shutdown()
    print("Đã xuất", out.relative_to(ROOT))


asyncio.run(main())
