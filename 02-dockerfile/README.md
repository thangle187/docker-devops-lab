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

## Công cụ CLI & Troubleshooting (Bài 2.3 & 2.4)
- **CLI Image (`url-checker:1.0.0`):** Đóng gói qua `Dockerfile.cli` sử dụng `ENTRYPOINT ["python", "/cli/check_url.py"]` kết hợp `CMD ["https://example.com"]`, truyền `ARG VERSION` và gắn đầy đủ nhãn chuẩn OCI (`org.opencontainers.image.source`, `org.opencontainers.image.version`).
- **Troubleshooting Lab:** Thực hành tái hiện, bắt bệnh và khắc phục 5 lỗi thực tế trên nhánh `lab/02-debug` (chi tiết trong [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)).

## Tiêu chí hoàn thành
- [x] Image API cuối cùng nhỏ hơn rõ rệt bản đầu, có bảng số liệu trong README
- [x] Chạy non-root, có healthcheck, docker stop dừng ngay
- [x] Hadolint không còn cảnh báo mức error
- [x] 5 lỗi troubleshooting có commit fix: và giải thích
- [x] Tag v0.2.0

## Note tổng kết — Các Key cốt lõi rút ra khi thực hành
1. **Tối ưu Cache & Build Context:** Tách `COPY requirements.txt` + `pip install` lên trước `COPY . .` và dùng `.dockerignore` để loại bỏ `.venv`, `.git` — giúp thời gian rebuild khi sửa code giảm từ `18.14s` xuống còn `~1s`.
2. **Alpine (`musl libc`) & Multi-stage Build:** Image Alpine nhẹ nhưng thiếu trình biên dịch C (`gcc`) cho các gói Python cần compile; cài `build-base` ở stage `builder` để build vào `/opt/venv`, rồi chỉ copy `/opt/venv` sang stage `runtime` giúp giảm dung lượng từ `1.7GB` xuống `124MB`.
3. **Bảo mật & Vận hành chuẩn Production:** Chạy container bằng `USER appuser` (non-root) kèm `COPY --chown`, gắn `HEALTHCHECK` tự giám sát trạng thái `healthy`, và dùng **exec form** (`["uvicorn", ...]`) cho `ENTRYPOINT` để tiến trình nhận `SIGTERM` trực tiếp (`docker stop` dừng trong `~0.65s` thay vì treo 10s).
4. **Đóng gói CLI & Metadata:** Kết hợp `ENTRYPOINT` (lệnh gốc cố định) + `CMD` (tham số mặc định) để biến image thành công cụ dòng lệnh linh hoạt, kèm `ARG` và nhãn chuẩn **OCI Labels** để truy vết nguồn gốc, phiên bản.
5. **Tư duy Bắt bệnh (Troubleshooting):** Đi thẳng vào công cụ kiểm tra gốc rễ: `docker ps -a` + `docker logs` (soi exit code & PID 1), `nicolaka/netshoot` (`ss -tlnp` soi `127.0.0.1` vs `0.0.0.0`), `ls -ld` (soi quyền sở hữu file), và `docker build --progress=plain` (soi tầng bị dính cache).
