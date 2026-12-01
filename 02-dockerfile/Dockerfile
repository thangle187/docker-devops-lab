FROM python:3.12-alpine

WORKDIR /app

# Cài đặt trình biên dịch C/C++ cần thiết cho các thư viện Python trên Alpine (musl libc)
RUN apk add --no-cache build-base

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
