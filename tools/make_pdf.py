#!/usr/bin/env python3
"""Xuất bản PDF của white paper cho từng ngôn ngữ, từ các trang white-paper/ đã sinh.

Chạy sau tools/build.py:  python3 tools/make_pdf.py            (mọi ngôn ngữ)
                          python3 tools/make_pdf.py vi en      (chỉ các ngôn ngữ nêu tên)
Cần: pip install playwright (và một trình duyệt Chromium/Chrome; đặt biến CHROME
nếu muốn chỉ định đường dẫn). Tên file PDF và số phiên bản lấy từ src/white-paper/meta.json.
"""
import asyncio, functools, http.server, json, os, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import LANGS, ROOT, wp_dir, wp_pdf  # noqa: E402

SRC = ROOT / "src" / "white-paper"
META = json.loads((SRC / "meta.json").read_text(encoding="utf-8"))
STRINGS = json.loads((SRC / "strings.json").read_text(encoding="utf-8"))


def footer(code):
    s = STRINGS[code]
    return ('<div style="width:100%;font-size:7.5pt;color:#566079;padding:0 16mm;display:flex;'
            'justify-content:space-between;font-family:sans-serif"><span>Data Ocean Platform · ' + s["s_kicker"]
            + ' · ' + s["s_version"] + ' ' + META["version"] + '</span><span><span class="pageNumber"></span>/'
            '<span class="totalPages"></span></span></div>')


async def main():
    codes = [a for a in sys.argv[1:] if not a.startswith("-")] or [l[0] for l in LANGS]
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        opts = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME"):
            opts["executable_path"] = os.environ["CHROME"]
        browser = await p.chromium.launch(**opts)
        for code in codes:
            out = ROOT / wp_dir(code) / wp_pdf(META, code)
            page = await browser.new_page(viewport={"width": 1100, "height": 900})
            await page.goto("http://127.0.0.1:%d/%s" % (srv.server_address[1], wp_dir(code)))
            await page.wait_for_timeout(1200)
            await page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True,
                           display_header_footer=True, header_template="<span></span>", footer_template=footer(code))
            await page.close()
            print("Đã xuất", out.relative_to(ROOT))
        await browser.close()
    srv.shutdown()


asyncio.run(main())
