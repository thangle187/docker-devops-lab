# ================= STAGE 1: BUILDER =================
FROM python:3.12-alpine AS builder

WORKDIR /app

# Cài trình biên dịch C/C++ để build thư viện cho Alpine
RUN apk add --no-cache build-base

# Tạo môi trường ảo (venv) và kích hoạt qua biến môi trường PATH
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Cài đặt thư viện vào /opt/venv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ================= STAGE 2: RUNTIME =================
FROM python:3.12-alpine

WORKDIR /app

# Chỉ copy thành phẩm /opt/venv từ stage builder sang (bỏ lại build-base)
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy mã nguồn ứng dụng
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
