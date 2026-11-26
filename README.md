# Phần 2 — ABC Stock Dashboard

Dashboard web tương tác dùng dữ liệu `abc-25.csv`, các hàm xử lý gốc trong `src/`, FastAPI, Pandas và Matplotlib.

## Cấu trúc

- `main.py`: chạy phân tích offline và xuất 5 biểu đồ PNG.
- `app.py`: API/web server FastAPI.
- `index.html`: giao diện dashboard.
- `src/`: logic dữ liệu và biểu đồ gốc.
- `data/abc-25.csv`: dữ liệu đầu vào.
- `outputs/charts/`: nơi lưu biểu đồ được xuất bởi `main.py`.


## Cài đặt (Windows)

Mở terminal tại thư mục dự án, tạo môi trường ảo và cài thư viện:


```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Chạy website

```powershell
uvicorn app:app --reload
```

Mở trình duyệt tại: http://127.0.0.1:8000

## Chạy phân tích offline / xuất 5 biểu đồ

```powershell
python main.py
```

Biểu đồ PNG được lưu tại `outputs/charts/`.

## API

- `GET /api/health`: kiểm tra máy chủ.
- `GET /api/dashboard`: dữ liệu dashboard với các tham số quarter, month, start_day, end_day, status, chart_type.
