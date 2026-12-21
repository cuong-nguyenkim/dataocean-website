#!/usr/bin/env python3
"""Sinh các trang ngôn ngữ của dataocean.vn.

Nguồn:  src/template.html        khuôn trang (dùng chung cho mọi ngôn ngữ)
        src/i18n/<mã>.json       chuỗi nội dung của từng ngôn ngữ
        src/white-paper/         white paper: template.html (khuôn), <mã>.html (nội dung từng ngôn ngữ),
                                 strings.json (chuỗi giao diện), meta.json (phiên bản, ngày, tên file PDF)
Kết quả: index.html (vi), en/, ja/, ko/, zh/, white-paper/ của từng ngôn ngữ và sitemap.xml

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


def wp_dir(code):
    return "white-paper/" if code == DEFAULT else code + "/white-paper/"


def wp_pdf(meta, code):
    return meta["pdf"] + ("" if code == DEFAULT else "_" + code) + ".pdf"


def white_papers(css_v, v):
    """Các trang white paper: khuôn chung + nội dung từng ngôn ngữ + mục lục sinh từ các tiêu đề h2."""
    src = ROOT / "src" / "white-paper"
    meta = json.loads((src / "meta.json").read_text(encoding="utf-8"))
    strings = json.loads((src / "strings.json").read_text(encoding="utf-8"))
    template = (src / "template.html").read_text(encoding="utf-8")
    hreflang = "\n".join(
        ['<link rel="alternate" hreflang="%s" href="%s">' % (l[2], SITE + wp_dir(l[0])) for l in LANGS]
        + ['<link rel="alternate" hreflang="x-default" href="%s">' % (SITE + wp_dir(X_DEFAULT))])
    outs = {}
    for code, tag, _, og_locale, _, short in LANGS:
        site = json.loads((ROOT / "src" / "i18n" / (code + ".json")).read_text(encoding="utf-8"))
        s = strings[code]
        content = (src / (code + ".html")).read_text(encoding="utf-8")
        heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', content)
        toc = "\n".join('        <li><a href="#%s">%s</a></li>' % (i, t) for i, t in heads)
        root = "../" if code == DEFAULT else "../../"
        page = SITE + wp_dir(code)
        link = lambda c: root + wp_dir(c)
        items = "".join(
            '<li><a href="%s" lang="%s" hreflang="%s"%s>%s</a></li>'
            % (link(c), t, h, ' aria-current="page"' if c == code else "", name)
            for c, t, h, _, name, _ in LANGS)
        switch = ('    <details class="lang"><summary aria-label="%s">%s</summary><ul>%s</ul></details>'
                  % (site["x_lang"], short, items))
        footer = ('    <nav class="langs" aria-label="%s">%s</nav>' % (site["x_lang"], "".join(
            '<a href="%s" lang="%s" hreflang="%s"%s>%s</a>'
            % (link(c), t, h, ' aria-current="page"' if c == code else "", name)
            for c, t, h, _, name, _ in LANGS)))
        ld = {"@context": "https://schema.org", "@type": "TechArticle", "@id": page + "#white-paper",
              "headline": s["s_title"], "name": s["s_title"], "description": s["s_desc"],
              "inLanguage": tag, "version": meta["version"], "datePublished": meta["date_iso"],
              "dateModified": meta["date_iso"], "url": page, "mainEntityOfPage": page,
              "image": SITE + "assets/og-image.png", "about": {"@id": SITE + "#product"},
              "author": {"@type": "Organization", "@id": SITE + "#org", "name": "Data Ocean", "url": SITE},
              "publisher": {"@type": "Organization", "@id": SITE + "#org", "name": "Data Ocean", "url": SITE,
                            "logo": {"@type": "ImageObject", "url": SITE + "assets/apple-touch-icon.png"}},
              "encoding": {"@type": "MediaObject", "encodingFormat": "application/pdf",
                           "contentUrl": page + wp_pdf(meta, code)}}
        values = dict(site)
        values.update(s)
        values.update({"code": code, "lang_tag": tag, "og_locale": og_locale, "root": root, "canonical": page,
                       "hreflang_links": hreflang, "lang_switch": switch, "lang_footer": footer,
                       "version": meta["version"], "pdf_file": wp_pdf(meta, code),
                       "css_v": css_v, "wp_css_v": v("assets/white-paper.css"),
                       "toc": toc, "content": content.rstrip("\n"),
                       "jsonld": json.dumps(ld, ensure_ascii=False, indent=1)})
        missing = set(re.findall(r"\{\{(\w+)\}\}", template)) - set(values)
        if missing:
            sys.exit("Thiếu giá trị cho white paper (%s): %s" % (code, ", ".join(sorted(missing))))
        outs[wp_dir(code) + "index.html"] = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)
    return outs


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

    outs = {str(out_path(code).relative_to(ROOT)): html for code, html in pages.items()}
    outs.update(white_papers(css_v, v))

    # không ghi đè trang đã bị sửa tay
    edited = []
    for key in outs:
        p = ROOT / key
        if p.exists() and key in manifest:
            if hashlib.sha256(p.read_bytes()).hexdigest() != manifest[key]:
                edited.append(key)
    if edited and not force:
        sys.exit("Các trang sau đã bị sửa tay sau lần build trước: %s.\n"
                 "Đưa thay đổi vào src/ rồi chạy lại với --force." % ", ".join(edited))

    new_manifest = {}
    for key, html in outs.items():
        p = ROOT / key
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
        new_manifest[key] = hashlib.sha256(html.encode("utf-8")).hexdigest()
    MANIFEST.write_text(json.dumps(new_manifest, indent=1) + "\n")

    today = date.today().isoformat()
    alt = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l[2], url(l[0])) for l in LANGS)
    alt += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url(X_DEFAULT)
    wp_alt = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l[2], SITE + wp_dir(l[0])) for l in LANGS)
    wp_alt += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (SITE + wp_dir(X_DEFAULT))
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
               + "".join("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>\n" % (url(l[0]), today, alt) for l in LANGS)
               + "".join("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>\n" % (SITE + wp_dir(l[0]), today, wp_alt) for l in LANGS)
               + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("Đã sinh %d trang: %s" % (len(outs), ", ".join(outs)))


if __name__ == "__main__":
    build()
