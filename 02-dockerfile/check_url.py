import sys
import urllib.request
import urllib.error

def main():
    # Lấy danh sách URL từ tham số dòng lệnh (bỏ qua sys.argv[0] là tên file script)
    urls = sys.argv[1:]
    if not urls:
        print("Cach dung: docker run --rm url-checker <url1> [url2 ...]")
        sys.exit(1)

    has_error = False
    for url in urls:
        try:
            # Thêm User-Agent để tránh bị một số trang web chặn request mặc định của Python
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=5) as response:
                print(f"[OK]   {url} -> HTTP {response.status}")
        except urllib.error.HTTPError as e:
            print(f"[WARN] {url} -> HTTP {e.code} ({e.reason})")
            has_error = True
        except Exception as e:
            print(f"[FAIL] {url} -> Loi ket noi: {e}")
            has_error = True

    if has_error:
        sys.exit(1)

if __name__ == "__main__":
    main()
