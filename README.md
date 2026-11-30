# Website Data Ocean (dataocean.vn)

Trang web tĩnh một trang, chạy trên GitHub Pages. Không cần build: sửa file, commit, khoảng một phút sau trang tự cập nhật.

## Cấu trúc

| File | Nội dung |
|---|---|
| `index.html` | Toàn bộ nội dung, giao diện (CSS) và phần tương tác (JavaScript) |
| `assets/` | Logo, favicon, ảnh chia sẻ mạng xã hội, font chữ |
| `CNAME` | Tên miền gắn với GitHub Pages (`dataocean.vn`), không xoá |
| `robots.txt`, `sitemap.xml` | Khai báo cho công cụ tìm kiếm và bot AI |
| `llms.txt` | Bản tóm tắt trang cho các trợ lý AI; cập nhật khi đổi thông tin chính |

## Sửa nội dung trên web GitHub

1. Mở `index.html` trong repo, bấm biểu tượng bút chì (Edit this file).
2. Tìm đoạn cần sửa bằng Ctrl+F. Mỗi phần của trang có một dòng đánh dấu, ví dụ `<!-- ================= LỘ TRÌNH ================= -->`.
3. Chỉ sửa phần chữ nằm giữa các thẻ, giữ nguyên các thẻ `<...>`.
4. Bấm Commit changes. Theo dõi tiến trình ở tab Actions; khi có dấu tích xanh là trang đã cập nhật.

## Vị trí các phần hay sửa

| Cần sửa | Tìm trong `index.html` |
|---|---|
| Tiêu đề và đoạn mở đầu | `HERO` |
| Chi tiết 9 lớp (bảng hiện khi bấm từng lớp) | các khối `<div class="panel" data-panel="1">` đến `data-panel="9"` trong phần `HERO` |
| Năm nút thắt | `VÌ SAO` |
| Năm điểm khác biệt | `KHÁC BIỆT` |
| Quản trị dữ liệu, minh hoạ ChatToData | `QUẢN TRỊ + AI` |
| Văn bản pháp lý, Policy Pack | `TUÂN THỦ` |
| Lộ trình 120 ngày | `LỘ TRÌNH` |
| Gói S, M, L và Discovery | `GÓI` |
| Câu hỏi thường gặp | `HỎI ĐÁP`; sửa xong thì sửa cùng nội dung trong khối `FAQPage` của `application/ld+json` ở đầu file |
| Giới thiệu công ty, đoạn tiếng Anh | `GIỚI THIỆU` |
| Email liên hệ | tìm `info@dataocean.vn` trong `index.html` và `llms.txt`, thay tất cả |
| Tên công ty, mã số thuế, địa chỉ | `<footer>` và khối `application/ld+json` ở đầu file |

## Xem thử trước khi đưa lên

Tải repo về máy rồi mở `index.html` bằng trình duyệt.

## Font chữ

Archivo và Be Vietnam Pro, giấy phép SIL Open Font License (kèm trong `assets/fonts/`).
