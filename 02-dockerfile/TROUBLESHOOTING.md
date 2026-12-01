# Bài 2.4 — Troubleshooting Lab Summary

1. **Container thoát ngay (`Exited (0)`):** Do dùng `&` đẩy tiến trình xuống nền khiến PID 1 (`/bin/sh`) kết thúc ngay. Phát hiện qua `docker ps -a` và `docker logs`. Khắc phục: chạy tiến trình chính ở foreground.
2. **Không truy cập được từ ngoài dù container `Up`:** Do ứng dụng listen trên `127.0.0.1`. Phát hiện qua `docker run --rm --network container:<tên> nicolaka/netshoot ss -tlnp`. Khắc phục: bind `--host 0.0.0.0`.
3. **Lỗi `Permission denied` với `USER` non-root:** Do lệnh `COPY` mặc định gán chủ sở hữu `root:root`. Phát hiện qua `ls -ld`. Khắc phục: sử dụng `COPY --chown=appuser:appgroup` và `chown`.
4. **Cài gói cũ do dính Build Cache:** Phát hiện qua `docker build --progress=plain` thấy trạng thái `CACHED`. Khắc phục: build với cờ `--no-cache` khi cần lấy bản vá mới.
5. **`docker stop` treo 10 giây:** Do viết `ENTRYPOINT` dạng shell form khiến `/bin/sh` giữ PID 1 và chặn mất tín hiệu `SIGTERM`. Phát hiện qua `ps aux` trong container và `time docker stop`. Khắc phục: dùng exec form `["uvicorn", ...]` (hoặc chạy với cờ `--init`).
