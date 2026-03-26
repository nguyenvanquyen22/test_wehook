# Webhook Monitor — Hướng dẫn cài đặt và test

Server FastAPI nhận và hiển thị webhook theo thời gian thực, hỗ trợ 2 loại:
- **Dataset Export** — multipart/form-data (kèm file)
- **Model Integrate** — JSON payload

---

## Yêu cầu hệ thống

| Thứ | Phiên bản |
|---|---|
| Python | 3.10+ (dự án dùng 3.13) |
| pip | bất kỳ |
| OS | Windows / macOS / Linux |

---

## Cài đặt

### 1. Clone hoặc copy folder về máy

```
test_wehook/
├── main.py
├── index.html
├── ngrok.exe          ← chỉ dùng trên Windows
├── uploads/           ← tự tạo nếu chưa có
└── venv/              ← tự tạo ở bước dưới
```

### 2. Tạo virtual environment

```bash
python -m venv venv
```

### 3. Kích hoạt venv

**Windows (CMD):**
```cmd
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Cài dependencies

```bash
pip install fastapi uvicorn python-multipart
```

---

## Khởi chạy server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Mở trình duyệt: [http://localhost:8000](http://localhost:8000)

Giao diện sẽ tự refresh mỗi 1.5 giây và hiển thị webhook nhận được.

---

## Expose ra internet bằng ngrok

Cần expose để hệ thống bên ngoài (AI platform, third-party service…) gửi webhook vào máy bạn.

> **`ngrok.exe` trong folder chỉ chạy được trên Windows.** Linux/macOS cần cài ngrok riêng theo hướng dẫn bên dưới.

### Windows — Dùng ngrok.exe có sẵn trong folder

```cmd
ngrok.exe http 8000
```

### Linux — Cài ngrok qua snap hoặc tải binary

**Cách 1 — snap (Ubuntu/Debian):**
```bash
sudo snap install ngrok
```

**Cách 2 — tải binary thủ công:**
```bash
# Tải binary Linux amd64
curl -o ngrok.zip https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.zip
unzip ngrok.zip
chmod +x ngrok
./ngrok http 8000
```

### macOS — Cài qua Homebrew

```bash
brew install ngrok/ngrok/ngrok
ngrok http 8000
```

### Lấy và cấu hình Authtoken (bắt buộc lần đầu)

1. Đăng ký tài khoản miễn phí tại **https://dashboard.ngrok.com/signup**
2. Vào **https://dashboard.ngrok.com/get-started/your-authtoken**
3. Copy token (dạng `2abc...xyz_...`)
4. Chạy lệnh sau để lưu token vào máy:

```bash
ngrok config add-authtoken <token-của-bạn>
```

> Chỉ cần làm **1 lần duy nhất** trên mỗi máy. Token được lưu vào file config của ngrok, không cần nhập lại.

---

Sau khi chạy, ngrok hiển thị URL dạng:

```
Forwarding   https://xxxx-xx-xx-xx-xx.ngrok-free.app -> http://localhost:8000
```

**URL public để dùng trong webhook config:**

```
https://xxxx-xx-xx-xx-xx.ngrok-free.app
```


## Các endpoint

| Method | Path | Mô tả |
|---|---|---|
| `GET` | `/` | Giao diện web monitor |
| `GET` | `/webhook/logs` | Trả JSON danh sách log (tối đa 50) |
| `POST` | `/webhook/dataset-export` | Nhận webhook dataset export (multipart) |
| `POST` | `/webhook/model-integrate` | Nhận webhook model integrate (JSON) |
| `GET` | `/files/{filename}` | Xem / tải file đã upload |

---

## Xem log trực tiếp

- **Giao diện web:** [http://localhost:8000](http://localhost:8000) — tự động cập nhật
- **JSON API:** `GET /webhook/logs`

Log giữ tối đa **50 bản ghi** trong RAM, mất khi restart server.

---

## Lưu ý khi cấu hình webhook trong hệ thống ngoài

1. Lấy URL ngrok đang chạy
2. Điền vào trường webhook URL của hệ thống:
   - Dataset export: `https://<ngrok-url>/webhook/dataset-export`
   - Model integrate: `https://<ngrok-url>/webhook/model-integrate`
3. Gửi thử từ hệ thống → kiểm tra giao diện web tại `http://localhost:8000`

---

## Cấu trúc file

```
test_wehook/
├── main.py          # FastAPI app — logic xử lý webhook
├── index.html       # Giao diện web monitor
├── ngrok.exe        # ngrok binary Windows (đã có sẵn)
├── uploads/         # File upload từ webhook lưu tại đây
├── venv/            # Python virtual environment
└── README.md        # Tài liệu này
```

---

## Troubleshooting

| Vấn đề | Giải pháp |
|---|---|
| `ModuleNotFoundError: fastapi` | Chưa cài dependencies → `pip install fastapi uvicorn python-multipart` |
| `Address already in use` | Port 8000 đã dùng → thêm `--port 8001` |
| ngrok báo `session expired` | Đăng nhập tài khoản ngrok và thêm authtoken |
| Webhook gửi nhưng không hiện | Kiểm tra Content-Type đúng với endpoint |
| File upload lỗi 400 | Endpoint dataset-export yêu cầu `multipart/form-data` |
