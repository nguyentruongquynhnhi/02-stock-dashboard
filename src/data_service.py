from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def resolve_abc_csv_path(custom_path: str | Path | None = None) -> Path:
    """Tìm đường dẫn tệp abc-25.csv phù hợp dù chạy từ thư mục gốc hay thư mục con."""
    if custom_path is not None:
        p = Path(custom_path)
        if p.exists():
            return p

    here = Path(__file__).resolve().parent
    candidates = [
        here.parent.parent / "data" / "abc-25.csv",      # .../TIEU_LUAN.../data/abc-25.csv
        here.parent / "data" / "abc-25.csv",             # .../02_stock_dashboard/data/abc-25.csv
        Path("data/abc-25.csv"),
        Path("../data/abc-25.csv"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError("Không tìm thấy tệp abc-25.csv. Hãy kiểm tra thư mục data/.")


def load_and_prepare_stock_data(
    csv_path: str | Path | None = None,
    start_date: str = "2025-01-01",
    initial_ref_price: float = 10000.0,
) -> pd.DataFrame:
    """
    Đọc abc-25.csv (365 dòng x 7 cột, không có header) và tính các cột phân tích:
    - date, month, quarter
    - ref_price (ngày 1 = 10000, các ngày sau = giá đóng cửa ngày liền trước)
    - floor_price (90% tham chiếu), ceil_price (110% tham chiếu)
    - day_min, day_max, intraday_range
    - các cờ trạng thái đóng cửa so với tham chiếu / sàn / trần
    """
    file_path = resolve_abc_csv_path(csv_path)
    raw = pd.read_csv(file_path, header=None)

    if raw.shape[1] < 7:
        raise ValueError(f"Tệp {file_path} cần ít nhất 7 cột, hiện có {raw.shape[1]} cột.")

    raw = raw.iloc[:, :7].astype(float).copy()
    session_cols = [f"session_{i}" for i in range(6)]
    close_col = "close"
    raw.columns = session_cols + [close_col]

    n_rows = len(raw)
    df = raw.copy()
    df["day_index"] = np.arange(1, n_rows + 1)
    df["date"] = pd.date_range(start=start_date, periods=n_rows, freq="D")
    df["date_str"] = df["date"].dt.strftime("%d/%m/%Y")
    df["month"] = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter

    # Giá tham chiếu: ngày 1 = 10000, các ngày sau là giá đóng cửa ngày liền trước
    prev_close = df[close_col].shift(1)
    prev_close.iloc[0] = float(initial_ref_price)
    df["ref_price"] = prev_close
    df["floor_price"] = df["ref_price"] * 0.90
    df["ceil_price"] = df["ref_price"] * 1.10

    all_price_cols = session_cols + [close_col]
    df["day_min"] = df[all_price_cols].min(axis=1)
    df["day_max"] = df[all_price_cols].max(axis=1)
    df["intraday_range"] = df["day_max"] - df["day_min"]
    df["change_vs_ref_pct"] = (df[close_col] - df["ref_price"]) / df["ref_price"] * 100.0

    eps = 1e-6
    df["hit_floor"] = np.isclose(df[close_col], df["floor_price"], atol=eps)
    df["hit_ceil"] = np.isclose(df[close_col], df["ceil_price"], atol=eps)
    df["above_ref"] = df[close_col] > (df["ref_price"] + eps)
    df["below_ref"] = df[close_col] < (df["ref_price"] - eps)

    def _classify_day(row: pd.Series) -> str:
        if row["hit_ceil"]:
            return "Đóng cửa trần"
        if row["hit_floor"]:
            return "Đóng cửa sàn"
        if row["above_ref"]:
            return "Cao hơn tham chiếu"
        if row["below_ref"]:
            return "Thấp hơn tham chiếu"
        return "Bằng tham chiếu"

    df["status"] = df.apply(_classify_day, axis=1)
    return df


def filter_stock_data(
    df: pd.DataFrame,
    quarter: int | str = "Tất cả",
    month: int | str = "Tất cả",
    day_range: tuple[int, int] | None = None,
    status: str = "Tất cả",
) -> pd.DataFrame:
    """Lọc dữ liệu theo quý, tháng, khoảng ngày (1..365) và trạng thái giá đóng cửa."""
    filtered = df.copy()

    if quarter != "Tất cả":
        filtered = filtered[filtered["quarter"] == int(quarter)]

    if month != "Tất cả":
        filtered = filtered[filtered["month"] == int(month)]

    if day_range is not None:
        start_d, end_d = int(day_range[0]), int(day_range[1])
        filtered = filtered[(filtered["day_index"] >= start_d) & (filtered["day_index"] <= end_d)]

    if status != "Tất cả":
        filtered = filtered[filtered["status"] == status]

    return filtered.reset_index(drop=True)


def build_summary_table(df: pd.DataFrame, price_col: str = "close") -> pd.DataFrame:
    """Lập bảng thống kê các chỉ số chính trên tập dữ liệu đã lọc."""
    if df.empty:
        return pd.DataFrame(
            [{"Chỉ tiêu": "Không có dữ liệu phù hợp bộ lọc", "Giá trị": 0}]
        )

    series = df[price_col]
    summary_rows = [
        {"Chỉ tiêu": "Số ngày giao dịch", "Giá trị": int(len(df))},
        {"Chỉ tiêu": f"Trung bình ({price_col})", "Giá trị": round(float(series.mean()), 2)},
        {"Chỉ tiêu": f"Trung vị ({price_col})", "Giá trị": round(float(series.median()), 2)},
        {"Chỉ tiêu": f"Độ lệch chuẩn ({price_col})", "Giá trị": round(float(series.std(ddof=1)), 2)},
        {"Chỉ tiêu": f"Thấp nhất ({price_col})", "Giá trị": round(float(series.min()), 2)},
        {"Chỉ tiêu": f"Cao nhất ({price_col})", "Giá trị": round(float(series.max()), 2)},
        {"Chỉ tiêu": "Biên độ trung bình trong ngày", "Giá trị": round(float(df["intraday_range"].mean()), 2)},
        {"Chỉ tiêu": "Số ngày chạm sàn / chạm trần", "Giá trị": f"{int(df['hit_floor'].sum())} / {int(df['hit_ceil'].sum())}"},
    ]
    return pd.DataFrame(summary_rows)