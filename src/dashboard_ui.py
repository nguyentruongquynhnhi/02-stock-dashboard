from __future__ import annotations

import ipywidgets as widgets
from IPython.display import display, HTML

from .charts import plot_stock_chart
from .data_service import (
    build_summary_table,
    filter_stock_data,
    load_and_prepare_stock_data,
)


def build_stock_dashboard(csv_path: str | None = None) -> widgets.VBox:
    """Khởi tạo bảng điều khiển ipywidgets gồm 3 module cho phân tích giá cổ phiếu ABC."""
    df_full = load_and_prepare_stock_data(csv_path=csv_path)
    max_day = len(df_full)

    # ==================== MODULE 1: BỘ LỌC & NÚT ĐIỀU KHIỂN ====================
    quarter_dd = widgets.Dropdown(
        options=["Tất cả", 1, 2, 3, 4],
        value="Tất cả",
        description="Quý:",
        layout=widgets.Layout(width="170px"),
    )
    month_dd = widgets.Dropdown(
        options=["Tất cả"] + list(range(1, 13)),
        value="Tất cả",
        description="Tháng:",
        layout=widgets.Layout(width="170px"),
    )
    status_dd = widgets.Dropdown(
        options=[
            "Tất cả",
            "Cao hơn tham chiếu",
            "Thấp hơn tham chiếu",
            "Đóng cửa trần",
            "Đóng cửa sàn",
            "Bằng tham chiếu",
        ],
        value="Tất cả",
        description="Trạng thái:",
        layout=widgets.Layout(width="240px"),
    )
    chart_type_dd = widgets.Dropdown(
        options=[
            "Đường giá & tham chiếu/sàn/trần",
            "Cột trung bình theo tháng",
            "Hộp (Boxplot) theo tháng",
            "Biên độ giao dịch trong ngày",
            "Histogram phân bố giá",
        ],
        value="Đường giá & tham chiếu/sàn/trần",
        description="Biểu đồ:",
        layout=widgets.Layout(width="300px"),
    )
    day_slider = widgets.IntRangeSlider(
        value=[1, max_day],
        min=1,
        max=max_day,
        step=1,
        description="Ngày thứ:",
        continuous_update=False,
        layout=widgets.Layout(width="460px"),
    )
    btn_apply = widgets.Button(
        description="Cập nhật",
        button_style="primary",
        icon="refresh",
        layout=widgets.Layout(width="120px"),
    )
    btn_reset = widgets.Button(
        description="Đặt lại",
        button_style="",
        icon="undo",
        layout=widgets.Layout(width="120px"),
    )

    module1_box = widgets.VBox(
        [
            widgets.HTML("<b>Module 1 — Bộ lọc & nút điều khiển</b>"),
            widgets.HBox([quarter_dd, month_dd, status_dd]),
            widgets.HBox([day_slider, chart_type_dd]),
            widgets.HBox([btn_apply, btn_reset]),
        ],
        layout=widgets.Layout(
            border="1px solid #d0d7de",
            padding="10px",
            margin="0 0 10px 0",
        ),
    )

    # ==================== MODULE 2: BẢNG SỐ LIỆU ====================
    summary_out = widgets.Output()
    detail_out = widgets.Output()

    module2_box = widgets.VBox(
        [
            widgets.HTML("<b>Module 2 — Bảng số liệu (Thống kê & Dữ liệu chi tiết)</b>"),
            widgets.HTML("<i>Bảng thống kê tổng hợp:</i>"),
            summary_out,
            widgets.HTML("<i>Bảng dữ liệu các ngày (hiển thị tối đa 20 dòng đầu):</i>"),
            detail_out,
        ],
        layout=widgets.Layout(
            border="1px solid #d0d7de",
            padding="10px",
            margin="0 0 10px 0",
        ),
    )

    # ==================== MODULE 3: BIỂU ĐỒ ====================
    chart_out = widgets.Output()

    module3_box = widgets.VBox(
        [
            widgets.HTML("<b>Module 3 — Biểu đồ trực quan</b>"),
            chart_out,
        ],
        layout=widgets.Layout(
            border="1px solid #d0d7de",
            padding="10px",
        ),
    )

    def _render(_=None) -> None:
        filtered = filter_stock_data(
            df_full,
            quarter=quarter_dd.value,
            month=month_dd.value,
            day_range=tuple(day_slider.value),
            status=status_dd.value,
        )

        # Cập nhật Module 2: Bảng số liệu
        summary_df = build_summary_table(filtered, price_col="close")
        with summary_out:
            summary_out.clear_output(wait=True)
            display(HTML(summary_df.to_html(index=False)))

        display_cols = [
            "day_index",
            "date_str",
            "month",
            "quarter",
            "ref_price",
            "floor_price",
            "ceil_price",
            "close",
            "intraday_range",
            "status",
        ]
        with detail_out:
            detail_out.clear_output(wait=True)
            if filtered.empty:
                print("Không có dòng dữ liệu nào khớp điều kiện lọc.")
            else:
                preview_df = filtered[display_cols].head(20).round(2)
                display(HTML(preview_df.to_html(index=False)))

        # Cập nhật Module 3: Biểu đồ
        with chart_out:
            chart_out.clear_output(wait=True)
            fig = plot_stock_chart(filtered, chart_type=chart_type_dd.value, price_col="close")
            display(fig)

    def _on_reset(_=None) -> None:
        quarter_dd.value = "Tất cả"
        month_dd.value = "Tất cả"
        status_dd.value = "Tất cả"
        chart_type_dd.value = "Đường giá & tham chiếu/sàn/trần"
        day_slider.value = [1, max_day]
        _render()

    btn_apply.on_click(_render)
    btn_reset.on_click(_on_reset)
    for w in (quarter_dd, month_dd, status_dd, chart_type_dd, day_slider):
        w.observe(lambda change, _r=_render: _r() if change["name"] == "value" else None)

    _render()
    return widgets.VBox([module1_box, module2_box, module3_box])