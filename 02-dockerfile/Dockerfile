FROM python:3.12

WORKDIR /app

# 1. Copy riêng file danh sách thư viện và cài đặt trước
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Copy toàn bộ mã nguồn sau cùng
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
