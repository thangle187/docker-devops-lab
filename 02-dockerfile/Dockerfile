# ================= STAGE 1: BUILDER =================
FROM python:3.12-alpine AS builder

WORKDIR /app

# Cài trình biên dịch C/C++ để build thư viện cho Alpine
RUN apk add --no-cache build-base

# Tạo môi trường ảo (venv) và kích hoạt qua PATH
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Cài đặt thư viện
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ================= STAGE 2: RUNTIME =================
FROM python:3.12-alpine

WORKDIR /app

# 1. Tạo nhóm và tài khoản người dùng thường (non-root)
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# 2. Copy thư mục venv từ stage builder sang
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 3. Copy mã nguồn và cấp quyền sở hữu cho appuser
COPY --chown=appuser:appgroup ./app ./app

# 4. Chuyển sang chạy bằng quyền user thường
USER appuser

EXPOSE 8000

# 5. Tự động kiểm tra sức khỏe API mỗi 30 giây
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# 6. Chạy ứng dụng bằng exec form để nhận tín hiệu SIGTERM trực tiếp
ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
