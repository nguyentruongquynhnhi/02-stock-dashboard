from __future__ import annotations
from pathlib import Path
from io import BytesIO
import base64

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from src.charts import plot_stock_chart
from src.data_service import load_and_prepare_stock_data, filter_stock_data, build_summary_table

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "data" / "abc-25.csv"
CHART_DIR = ROOT / "outputs" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="ABC Stock Dashboard", description="Bảng điều khiển phân tích dữ liệu giá cổ phiếu ABC")
app.mount("/outputs", StaticFiles(directory=str(ROOT / "outputs")), name="outputs")
DATA = load_and_prepare_stock_data(csv_path=CSV_PATH)
CHART_TYPES = [
    "Đường giá & tham chiếu/sàn/trần",
    "Cột trung bình theo tháng",
    "Hộp (Boxplot) theo tháng",
    "Biên độ giao dịch trong ngày",
    "Histogram phân bố giá",
]
STATUSES = ["Tất cả", "Cao hơn tham chiếu", "Thấp hơn tham chiếu", "Đóng cửa trần", "Đóng cửa sàn", "Bằng tham chiếu"]

@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")



@app.get("/api/dashboard")
def dashboard(
    quarter: str = Query("Tất cả"),
    month: str = Query("Tất cả"),
    start_day: int = Query(1, ge=1),
    end_day: int = Query(365, ge=1),
    status: str = Query("Tất cả"),
    chart_type: str = Query(CHART_TYPES[0]),
):
    if end_day < start_day:
        return JSONResponse({"error": "Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu."}, status_code=400)
    if chart_type not in CHART_TYPES:
        chart_type = CHART_TYPES[0]
    if status not in STATUSES:
        status = "Tất cả"
    filtered = filter_stock_data(DATA, quarter=quarter, month=month, day_range=(start_day, end_day), status=status)
    summary = build_summary_table(filtered, price_col="close")
    summary_records = summary.to_dict(orient="records")
    # Render chart into a PNG and embed as data URL to avoid path issues on deployment.
    fig = plot_stock_chart(filtered, chart_type=chart_type, price_col="close")
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    chart_base64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    columns = ["day_index", "date_str", "month", "quarter", "ref_price", "floor_price", "ceil_price", "close", "intraday_range", "status"]
    records = filtered[columns].head(50).round(2).to_dict(orient="records")
    return {
        "total_rows": int(len(filtered)),
        "summary": summary_records,
        "rows": records,
        "chart": f"data:image/png;base64,{chart_base64}",
        "chart_type": chart_type,
        "chart_types": CHART_TYPES,
        "statuses": STATUSES,
        "all_days": int(len(DATA)),
    }

@app.get("/api/health")
def health():
    return {"status": "ok", "rows": int(len(DATA))}
