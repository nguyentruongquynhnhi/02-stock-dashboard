from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot_stock_chart(
    df: pd.DataFrame,
    chart_type: str = "Đường giá & tham chiếu/sàn/trần",
    price_col: str = "close",
    save_path: str | Path | None = None,
) -> plt.Figure:
    """Vẽ biểu đồ phân tích biến động giá dựa trên DataFrame đã lọc."""
    fig, ax = plt.subplots(figsize=(9.5, 4.2))

    if df.empty:
        ax.text(0.5, 0.5, "Không có dữ liệu để vẽ biểu đồ", ha="center", va="center", fontsize=12)
        ax.set_axis_off()
        plt.tight_layout()
        return fig

    if chart_type == "Đường giá & tham chiếu/sàn/trần":
        ax.plot(df["date"], df[price_col], label="Giá đóng cửa", color="#1f77b4", linewidth=1.4)
        ax.plot(df["date"], df["ref_price"], label="Giá tham chiếu", color="#e6b800", linewidth=0.95, alpha=0.85)
        ax.plot(df["date"], df["ceil_price"], label="Giá trần (110%)", color="#9467bd", linewidth=0.8, linestyle="--", alpha=0.75)
        ax.plot(df["date"], df["floor_price"], label="Giá sàn (90%)", color="#17becf", linewidth=0.8, linestyle="--", alpha=0.75)
        ax.set_title("Diễn biến giá theo thời gian so với tham chiếu, sàn và trần")
        ax.set_xlabel("Ngày")
        ax.set_ylabel("Giá (VND)")
        ax.legend(loc="best", fontsize=8.5)
        ax.grid(True, alpha=0.25)

    elif chart_type == "Cột trung bình theo tháng":
        monthly = df.groupby("month")[price_col].mean()
        labels = [f"T{m}" for m in monthly.index]
        ax.bar(labels, monthly.values, color="#2b8cbe", edgecolor="#1b5e7e")
        ax.set_title(f"Giá trung bình theo tháng ({price_col})")
        ax.set_xlabel("Tháng")
        ax.set_ylabel("Giá trung bình (VND)")
        ax.grid(True, axis="y", alpha=0.25)

    elif chart_type == "Hộp (Boxplot) theo tháng":
        months_present = sorted(df["month"].unique())
        data_by_month = [df[df["month"] == m][price_col].values for m in months_present]
        labels = [f"T{m}" for m in months_present]
        ax.boxplot(data_by_month, tick_labels=labels, patch_artist=True)
        ax.set_title(f"Phân bố giá theo tháng (Boxplot - {price_col})")
        ax.set_xlabel("Tháng")
        ax.set_ylabel("Giá (VND)")
        ax.grid(True, axis="y", alpha=0.25)

    elif chart_type == "Biên độ giao dịch trong ngày":
        ax.plot(df["date"], df["intraday_range"], color="#d95f02", linewidth=1.1)
        ax.set_title("Biên độ dao động giá trong ngày (Max - Min)")
        ax.set_xlabel("Ngày")
        ax.set_ylabel("Biên độ (VND)")
        ax.grid(True, alpha=0.25)

    else:
        ax.hist(df[price_col], bins=25, color="#4daf4a", edgecolor="white")
        ax.set_title(f"Phân bố tần suất giá ({price_col})")
        ax.set_xlabel("Giá (VND)")
        ax.set_ylabel("Số ngày")
        ax.grid(True, axis="y", alpha=0.25)

    plt.tight_layout()
    if save_path is not None:
        out_p = Path(save_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_p, dpi=150)

    return fig