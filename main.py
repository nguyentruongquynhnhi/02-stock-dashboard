from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt

from src.charts import plot_stock_chart
from src.data_service import (
    build_summary_table,
    filter_stock_data,
    load_and_prepare_stock_data,
)


PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "data" / "abc-25.csv"
CHART_DIR = PROJECT_DIR / "outputs" / "charts"


CHART_TYPES = [
    "Đường giá & tham chiếu/sàn/trần",
    "Cột trung bình theo tháng",
    "Hộp (Boxplot) theo tháng",
    "Biên độ giao dịch trong ngày",
    "Histogram phân bố giá",
]



def load_data():
    """Đọc và chuẩn bị dữ liệu chứng khoán từ CSV trong thư mục data/."""
    return load_and_prepare_stock_data(csv_path=DATA_FILE)



def get_filtered_data(
    df,
    quarter: int | str = "Tất cả",
    month: int | str = "Tất cả",
    day_range: tuple[int, int] | None = None,
    status: str = "Tất cả",
):
    """Lọc dữ liệu theo quý, tháng, khoảng ngày và trạng thái giá."""
    return filter_stock_data(
        df,
        quarter=quarter,
        month=month,
        day_range=day_range,
        status=status,
    )



def save_all_charts(df=None, output_dir: Path = CHART_DIR) -> list[Path]:
    """Xuất 5 biểu đồ mặc định ra outputs/charts/."""
    if df is None:
        df = load_data()

    output_dir.mkdir(parents=True, exist_ok=True)
    saved_files: list[Path] = []

    for index, chart_type in enumerate(CHART_TYPES, start=1):
        output_file = output_dir / f"chart_{index}.png"
        fig = plot_stock_chart(
            df,
            chart_type=chart_type,
            price_col="close",
            save_path=output_file,
        )
        plt.close(fig)
        saved_files.append(output_file)

    return saved_files



def main() -> None:
    """Chạy kiểm tra dữ liệu, in bảng thống kê và lưu bộ biểu đồ."""
    df = load_data()
    summary = build_summary_table(df, price_col="close")



    print("=" * 60)
    print("STOCK DASHBOARD — PHẦN 2")
    print("=" * 60)
    print(f"Đã đọc dữ liệu: {DATA_FILE}")
    print(f"Số dòng: {len(df)}")
    print(f"Số cột ban đầu: 7 (6 phiên và giá đóng cửa)")
    print("\nBẢNG THỐNG KÊ TỔNG QUÁT")
    print(summary.to_string(index=False))

    print("\nĐang xuất 5 biểu đồ...")
    chart_files = save_all_charts(df)
    for path in chart_files:
        print(f"Đã lưu: {path}")
    print("\nHoàn tất. Các biểu đồ nằm trong outputs/charts/.")


if __name__ == "__main__":
    main()
