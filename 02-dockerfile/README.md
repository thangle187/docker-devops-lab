# Bài 02 — Viết Dockerfile, Alpine và Troubleshooting

## Bảng so sánh quá trình tối ưu Dockerfile (Bài 2.1 & 2.2)

| Giai đoạn tối ưu | Base Image | Kích thước (Size) | Số Layer (>0B) | Build lạnh (`--no-cache`) | Rebuild (sửa code) | Ghi chú kỹ thuật |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1. Bản gốc (Bài 2.1)** | `python:3.12` | **1.7GB** | 11 | 18.04s | 18.14s | Copy toàn bộ thư mục (kể cả `.venv`) trước khi `pip install` nên mất cache mỗi lần sửa code |
| **2. Tối ưu Build Cache** | `python:3.12` | **1.7GB** | 12 | 14.45s | 5.67s | Đưa `COPY requirements.txt` + `pip install` lên trước `COPY . .` |
| **3. Thêm `.dockerignore`** | `python:3.12` | **1.65GB** | 12 | 14.19s | **0.98s** | Loại bỏ `.venv`, `.git`, `tests/` khỏi build context giúp rebuild dưới 1s |
| **4. Chuyển sang `slim`** | `python:3.12-slim` | **221MB** | 9 | 14.59s | 1.78s | Dùng Debian rút gọn, giảm 86% dung lượng so với bản gốc |
| **5. Chuyển sang `alpine`** | `python:3.12-alpine` | **504MB** | 10 | 55.79s | 1.02s | Cần `apk add build-base` để compile gói cho `musl libc`, khiến image phình to |
| **6. Multi-stage Build** | `python:3.12-alpine` | **124MB** | 8 | 29.25s | 1.03s | Tách `builder` và `runtime`, loại bỏ hoàn toàn ~380MB `build-base` |
| **7. Production Hardening** | `python:3.12-alpine` | **124MB** | 9 | 29.47s | 1.02s | Chạy `USER appuser` (non-root), thêm `HEALTHCHECK` và `ENTRYPOINT` exec form (`docker stop` mất 0.65s) |

## Ghi chú xử lý lỗi với Alpine (`musl libc`)
- **Vấn đề:** Alpine sử dụng thư viện chuẩn `musl libc` thay vì `glibc` và không cài sẵn trình biên dịch C/C++. Một số thư viện Python không có sẵn wheel cho `musl` phải biên dịch từ mã nguồn.
- **Cách khắc phục:** Cài gói `build-base` (`apk add --no-cache build-base`) ở stage `builder` để biên dịch các gói Python vào `/opt/venv`, sau đó chỉ copy `/opt/venv` sang stage `runtime` để giữ image nhẹ.

## Kiểm tra chất lượng
- **Hadolint:** Không còn cảnh báo mức `error`.
- **Non-root:** `docker exec <container> whoami` trả về `appuser`.
- **Healthcheck:** Trạng thái `Up (healthy)`.
- **Graceful shutdown:** `docker stop` dừng container trong ~0.65s.
