# Website Data Ocean (dataocean.vn)

Trang web tĩnh chạy trên GitHub Pages, có năm ngôn ngữ. Mỗi ngôn ngữ là một trang riêng, sinh ra từ một khuôn chung và một file chuỗi nội dung.

| Ngôn ngữ | Địa chỉ | File chuỗi nội dung | Trang sinh ra |
|---|---|---|---|
| Tiếng Việt | `https://dataocean.vn/` | `src/i18n/vi.json` | `index.html` |
| English | `https://dataocean.vn/en/` | `src/i18n/en.json` | `en/index.html` |
| 日本語 | `https://dataocean.vn/ja/` | `src/i18n/ja.json` | `ja/index.html` |
| 한국어 | `https://dataocean.vn/ko/` | `src/i18n/ko.json` | `ko/index.html` |
| 简体中文 | `https://dataocean.vn/zh/` | `src/i18n/zh.json` | `zh/index.html` |

## Cấu trúc

| File | Nội dung |
|---|---|
| `src/template.html` | Khuôn trang dùng chung: bố cục và các chỗ trống dạng `{{t013}}` |
| `src/i18n/<mã>.json` | Chuỗi nội dung của từng ngôn ngữ; mỗi dòng là `"mã": "nội dung"` |
| `tools/build.py` | Ghép khuôn với chuỗi để sinh năm trang và `sitemap.xml` |
| `index.html`, `en/`, `ja/`, `ko/`, `zh/` | Các trang đã sinh. GitHub Pages phục vụ các file này |
| `src/white-paper/` | White paper: `<mã>.html` (nội dung từng ngôn ngữ), `template.html` (khuôn trang), `strings.json` (chuỗi giao diện), `meta.json` (phiên bản, ngày, tên file PDF) |
| `white-paper/`, `<mã>/white-paper/` | Trang white paper đã sinh (`index.html`) và bản PDF để tải của từng ngôn ngữ |
| `assets/white-paper.css` | Giao diện riêng của trang white paper, gồm cả bố cục khi in |
| `assets/site.css`, `assets/site.js` | Giao diện và phần tương tác, dùng chung cho mọi ngôn ngữ |
| `assets/` | Logo, favicon, ảnh chia sẻ mạng xã hội, font chữ |
| `CNAME` | Tên miền gắn với GitHub Pages (`dataocean.vn`), không xoá |
| `robots.txt`, `sitemap.xml` | Khai báo cho công cụ tìm kiếm và bot AI |
| `llms.txt` | Bản tóm tắt trang cho các trợ lý AI; cập nhật khi đổi thông tin chính |

## Sửa nội dung

Cách chuẩn (giữ được năm ngôn ngữ đồng bộ):

1. Mở `src/i18n/vi.json`, tìm câu cần sửa bằng Ctrl+F và sửa phần chữ trong dấu ngoặc kép. Ghi lại mã của dòng đó, ví dụ `t013`.
2. Sửa dòng có cùng mã trong `en.json`, `ja.json`, `ko.json`, `zh.json`.
3. Chạy `python3 tools/build.py` để sinh lại các trang, rồi commit và push. Khoảng một phút sau trang cập nhật.

Nếu chỉ sửa trên web GitHub và không chạy được lệnh build, có thể sửa thẳng `index.html` (hoặc `en/index.html`…) như trước. Khi đó cần báo lại để đưa thay đổi vào `src/`; `tools/build.py` sẽ dừng thay vì ghi đè một trang đã bị sửa tay.

Lưu ý khi sửa chuỗi:

- Giữ nguyên các ký hiệu HTML nằm trong chuỗi như `&nbsp;`, `&amp;`, `<wbr>`.
- Câu hỏi thường gặp chỉ cần sửa ở file chuỗi (mã `t240` đến `t255`); phần dữ liệu cho Google được sinh tự động.
- Tiêu đề và mô tả trang cho Google là các mã `x_title`, `x_desc`, `x_og_title`, `x_og_desc`.
- Email liên hệ nằm trong `src/template.html` và `llms.txt`.
- Tên công ty, mã số thuế, địa chỉ ở chân trang là các mã `t274`, `t275`, `t276`; bản dùng cho Google nằm trong `tools/build.py`.

## White paper

White paper có năm ngôn ngữ, mỗi ngôn ngữ một trang và một file PDF:

| Ngôn ngữ | Địa chỉ | File nội dung |
|---|---|---|
| Tiếng Việt | `https://dataocean.vn/white-paper/` | `src/white-paper/vi.html` |
| English | `https://dataocean.vn/en/white-paper/` | `src/white-paper/en.html` |
| 日本語 | `https://dataocean.vn/ja/white-paper/` | `src/white-paper/ja.html` |
| 한국어 | `https://dataocean.vn/ko/white-paper/` | `src/white-paper/ko.html` |
| 简体中文 | `https://dataocean.vn/zh/white-paper/` | `src/white-paper/zh.html` |

1. Sửa câu chữ trong `src/white-paper/vi.html`, rồi sửa đoạn tương ứng trong bốn file còn lại. Các file có cùng cấu trúc và cùng mã `id` ở tiêu đề, nên tìm theo `id` của chương là ra đúng chỗ. Mỗi chương bắt đầu bằng thẻ `<h2>`; mục lục được sinh tự động từ các thẻ này. Hình kiến trúc là khối `<figure class="arch">` trong từng file.
2. Tiêu đề trang, mô tả cho Google, dòng phiên bản và nhãn nút nằm trong `src/white-paper/strings.json`.
3. Khi đổi phiên bản, sửa `version`, `date_iso` và tên `pdf` trong `src/white-paper/meta.json`, sửa `s_date` trong `strings.json` (sửa nhỏ tăng số sau dấu chấm, đổi lớn tăng số trước dấu chấm), rồi xoá các file PDF cũ trong `white-paper/`, `en/white-paper/`, `ja/white-paper/`, `ko/white-paper/`, `zh/white-paper/`.
4. Chạy `python3 tools/build.py`, sau đó `python3 tools/make_pdf.py` để xuất lại PDF (cần cài `playwright`), rồi commit và push.
5. Cập nhật các dòng white paper trong `llms.txt` nếu đổi phiên bản.

## Sửa bố cục hoặc thêm mục

Sửa `src/template.html` (mỗi phần có dòng đánh dấu, ví dụ `<!-- ================= LỘ TRÌNH ================= -->`), thêm chuỗi mới vào cả năm file trong `src/i18n/`, rồi chạy build.

## Thêm ngôn ngữ

Tạo `src/i18n/<mã>.json` với đủ các mã như `vi.json`, thêm một dòng vào danh sách `LANGS` trong `tools/build.py`, rồi chạy build.

## Xem thử trước khi đưa lên

Trong thư mục repo chạy `python3 -m http.server`, rồi mở `http://localhost:8000/`.

## Font chữ

Archivo và Be Vietnam Pro, giấy phép SIL Open Font License (kèm trong `assets/fonts/`). Chữ Nhật, Hàn, Trung dùng font có sẵn trên máy người xem.
