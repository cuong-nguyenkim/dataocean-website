#!/usr/bin/env python3
"""Sinh các trang ngôn ngữ của dataocean.vn.

Nguồn:  src/template.html        khuôn trang (dùng chung cho mọi ngôn ngữ)
        src/i18n/<mã>.json       chuỗi nội dung của từng ngôn ngữ
Kết quả: index.html (vi), en/, ja/, ko/, zh/ và sitemap.xml

Chạy:   python3 tools/build.py
Nếu một trang kết quả đã bị sửa tay sau lần build trước, script dừng lại để
không ghi đè; hãy đưa thay đổi đó vào src/ rồi chạy lại với --force.
"""
import hashlib, json, re, sys, urllib.parse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dataocean.vn/"
# mã thư mục, thẻ lang, hreflang, og:locale, tên hiển thị, mã ngắn
LANGS = [
    ("vi", "vi", "vi", "vi_VN", "Tiếng Việt", "VI"),
    ("en", "en", "en", "en_US", "English", "EN"),
    ("ja", "ja", "ja", "ja_JP", "日本語", "JA"),
    ("ko", "ko", "ko", "ko_KR", "한국어", "KO"),
    ("zh", "zh-Hans", "zh-Hans", "zh_CN", "简体中文", "ZH"),
]
DEFAULT = "vi"       # ngôn ngữ đặt ở thư mục gốc
X_DEFAULT = "en"     # trang cho người đọc dùng ngôn ngữ khác
FAQ = [("t240", "t241"), ("t242", "t243"), ("t244", "t245"), ("t246", "t247"),
       ("t248", "t249"), ("t250", "t251"), ("t252", "t253"), ("t254", "t255")]
MANIFEST = ROOT / "src" / ".build-manifest.json"


def out_path(code):
    return ROOT / "index.html" if code == DEFAULT else ROOT / code / "index.html"


def url(code):
    return SITE if code == DEFAULT else SITE + code + "/"


def plain(html_text):
    """Chuỗi HTML -> văn bản thuần cho JSON-LD."""
    t = re.sub(r"<[^>]+>", "", html_text)
    return (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def jsonld(code, tag, s):
    graph = [
        {"@type": "Organization", "@id": SITE + "#org", "name": "Data Ocean",
         "legalName": "Công ty Cổ phần Data Ocean",
         "alternateName": ["Data Ocean JSC", "DATA OCEAN JOINT STOCK COMPANY", "DataOcean"],
         "url": SITE, "logo": SITE + "assets/apple-touch-icon.png", "email": "info@dataocean.vn",
         "foundingDate": "2026", "taxID": "0111541519", "description": plain(s["x_org_desc"]),
         "parentOrganization": {"@type": "Organization", "name": "IMIP Technology Group"},
         "address": {"@type": "PostalAddress",
                     "streetAddress": "Tầng 5, Toà nhà Lucky, số 81 Trần Thái Tông, phường Cầu Giấy",
                     "addressLocality": "Hà Nội", "addressCountry": "VN"},
         "areaServed": "VN",
         "knowsAbout": ["Data platform", "Data lakehouse", "Data governance", "Master data management",
                        "Apache Iceberg", "Vietnam data-law compliance", "GenAI on enterprise data"]},
        {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "Data Ocean",
         "inLanguage": [l[1] for l in LANGS], "publisher": {"@id": SITE + "#org"}},
        {"@type": "SoftwareApplication", "@id": SITE + "#product", "name": "Data Ocean Platform",
         "applicationCategory": "BusinessApplication",
         "applicationSubCategory": "Data platform, Data lakehouse, Data governance, Master data management",
         "operatingSystem": "Kubernetes (on-premise, private cloud, hybrid cloud)",
         "url": url(code), "inLanguage": tag, "description": plain(s["x_app_desc"]),
         "featureList": [plain(s["x_feat%d" % i]) for i in range(1, 8)],
         "provider": {"@id": SITE + "#org"}},
        {"@type": "FAQPage", "@id": url(code) + "#faq", "inLanguage": tag,
         "mainEntity": [{"@type": "Question", "name": plain(s[q]),
                         "acceptedAnswer": {"@type": "Answer", "text": plain(s[a])}} for q, a in FAQ]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def rel(from_code, to_code):
    """Đường dẫn tương đối từ trang from_code tới trang to_code."""
    up = "" if from_code == DEFAULT else "../"
    down = "" if to_code == DEFAULT else to_code + "/"
    return (up + down) or "./"


def build():
    force = "--force" in sys.argv
    template = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
    v = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()[:10]
    css_v, js_v = v("assets/site.css"), v("assets/site.js")
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    hreflang = "\n".join(
        ['<link rel="alternate" hreflang="%s" href="%s">' % (l[2], url(l[0])) for l in LANGS]
        + ['<link rel="alternate" hreflang="x-default" href="%s">' % url(X_DEFAULT)])
    pages = {}
    for code, tag, _, og_locale, _, short in LANGS:
        s = json.loads((ROOT / "src" / "i18n" / (code + ".json")).read_text(encoding="utf-8"))
        root = "" if code == DEFAULT else "../"
        items = "".join(
            '<li><a href="%s" lang="%s" hreflang="%s"%s>%s</a></li>'
            % (rel(code, c), t, h, ' aria-current="page"' if c == code else "", name)
            for c, t, h, _, name, _ in LANGS)
        switch = ('    <details class="lang"><summary aria-label="%s">%s</summary><ul>%s</ul></details>'
                  % (s["x_lang"], short, items))
        footer = ('    <nav class="langs" aria-label="%s">%s</nav>' % (s["x_lang"], "".join(
            '<a href="%s" lang="%s" hreflang="%s"%s>%s</a>'
            % (rel(code, c), t, h, ' aria-current="page"' if c == code else "", name)
            for c, t, h, _, name, _ in LANGS)))
        values = dict(s)
        values.update({
            "lang_tag": tag, "og_locale": og_locale, "root": root, "canonical": url(code),
            "hreflang_links": hreflang, "jsonld": jsonld(code, tag, s), "css_v": css_v, "js_v": js_v,
            "lang_switch": switch, "lang_footer": footer,
            "mail_subject": urllib.parse.quote(s["x_mail_subject"]),
        })
        missing = set(re.findall(r"\{\{(\w+)\}\}", template)) - set(values)
        if missing:
            sys.exit("Thiếu chuỗi trong %s.json: %s" % (code, ", ".join(sorted(missing))))
        html = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)
        html = html.replace("<body>", "<body>\n<!-- Trang sinh tự động từ src/template.html và src/i18n/%s.json bằng tools/build.py. Sửa ở hai file đó, không sửa trực tiếp file này. -->" % code, 1)
        pages[code] = html

    # không ghi đè trang đã bị sửa tay
    edited = []
    for code, html in pages.items():
        p = out_path(code)
        key = str(p.relative_to(ROOT))
        if p.exists() and key in manifest:
            if hashlib.sha256(p.read_bytes()).hexdigest() != manifest[key]:
                edited.append(key)
    if edited and not force:
        sys.exit("Các trang sau đã bị sửa tay sau lần build trước: %s.\n"
                 "Đưa thay đổi vào src/ rồi chạy lại với --force." % ", ".join(edited))

    new_manifest = {}
    for code, html in pages.items():
        p = out_path(code)
        p.parent.mkdir(exist_ok=True)
        p.write_text(html, encoding="utf-8")
        new_manifest[str(p.relative_to(ROOT))] = hashlib.sha256(html.encode("utf-8")).hexdigest()
    MANIFEST.write_text(json.dumps(new_manifest, indent=1) + "\n")

    today = date.today().isoformat()
    alt = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l[2], url(l[0])) for l in LANGS)
    alt += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url(X_DEFAULT)
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
               + "".join("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>\n" % (url(l[0]), today, alt) for l in LANGS)
               + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("Đã sinh %d trang: %s" % (len(pages), ", ".join(str(out_path(c).relative_to(ROOT)) for c in pages)))


if __name__ == "__main__":
    build()
