"""
退休计算器 Web 应用
Retirement Calculator Web Application
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from calculator import (
    CalculatorInputs,
    RetirementCalculator,
    format_currency,
    generate_summary_report,
)


def create_asset_evolution_chart(result):
    """创建资产演化图表"""
    # 准备数据
    periods = []
    assets = []
    contributions = []
    withdrawals = []

    # 积累阶段数据
    for item in result.accumulation_series:
        periods.append(item["period"])
        assets.append(item["assets"])
        contributions.append(item["contribution"])
        withdrawals.append(0)

    # 退休时点标记
    retirement_period = len(result.accumulation_series)

    # 提取阶段数据
    for item in result.decumulation_series:
        periods.append(retirement_period + item["period"])
        assets.append(item["assets_after_withdrawal"])
        contributions.append(0)
        withdrawals.append(-item["withdrawal"])  # 负值表示提取

    # 创建图表
    fig = make_subplots(
        rows=2,
        cols=1,
        subplot_titles=("资产演化", "现金流"),
        vertical_spacing=0.1,
        row_heights=[0.7, 0.3],
    )

    # 资产演化线
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=assets,
            mode="lines+markers",
            name="总资产",
            line=dict(color="blue", width=3),
            hovertemplate="期数: %{x}<br>资产: $%{y:,.0f}<extra></extra>",
        ),
        row=1,
        col=1,
    )

    # 退休时点标记
    if retirement_period < len(periods):
        fig.add_vline(
            x=retirement_period,
            line_dash="dash",
            line_color="red",
            annotation_text="退休时点",
            row=1,
            col=1,
        )

    # 现金流柱状图
    cash_flows = [c + w for c, w in zip(contributions, withdrawals)]
    colors = ["green" if cf > 0 else "red" if cf < 0 else "gray" for cf in cash_flows]

    fig.add_trace(
        go.Bar(
            x=periods,
            y=cash_flows,
            name="现金流",
            marker_color=colors,
            hovertemplate="期数: %{x}<br>现金流: $%{y:,.0f}<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig.update_layout(
        title="退休规划资产演化图",
        height=600,
        showlegend=True,
        hovermode="x unified",  # 启用统一的悬停模式
        # 添加交叉光标配置
        xaxis=dict(
            showspikes=True,
            spikecolor="gray",
            spikesnap="cursor",
            spikemode="across",
            spikethickness=1,
        ),
        xaxis2=dict(
            showspikes=True,
            spikecolor="gray",
            spikesnap="cursor",
            spikemode="across",
            spikethickness=1,
        ),
    )

    # 统一设置两个子图的X轴，确保范围和刻度一致，并添加交叉光标
    x_range = [min(periods), max(periods)] if periods else [0, 1]

    fig.update_xaxes(
        title_text="期数",
        row=1,
        col=1,
        range=x_range,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )  # 上方资产演化图

    fig.update_xaxes(
        title_text="期数",
        row=2,
        col=1,
        range=x_range,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )  # 下方现金流图

    fig.update_yaxes(
        title_text="资产金额 ($)",
        row=1,
        col=1,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )
    fig.update_yaxes(
        title_text="现金流 ($)",
        row=2,
        col=1,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )

    return fig


def create_withdrawal_sustainability_chart(result):
    """创建提取可持续性图表"""
    if not result.decumulation_series:
        return None

    periods = [item["period"] for item in result.decumulation_series]
    assets = [item["assets_after_withdrawal"] for item in result.decumulation_series]
    withdrawals = [item["withdrawal"] for item in result.decumulation_series]

    fig = make_subplots(
        rows=2,
        cols=1,
        subplot_titles=("退休后资产余额", "每期提取金额"),
        vertical_spacing=0.1,
    )

    # 资产余额
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=assets,
            mode="lines+markers",
            name="资产余额",
            line=dict(color="blue"),
            fill="tonexty" if min(assets) >= 0 else None,
            hovertemplate="退休后第%{x}期<br>资产: $%{y:,.0f}<extra></extra>",
        ),
        row=1,
        col=1,
    )

    # 零线
    fig.add_hline(y=0, line_dash="dash", line_color="red", row=1, col=1)

    # 提取金额
    fig.add_trace(
        go.Bar(
            x=periods,
            y=withdrawals,
            name="提取金额",
            marker_color="orange",
            hovertemplate="退休后第%{x}期<br>提取: $%{y:,.0f}<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig.update_layout(
        title="退休后提取可持续性分析",
        height=500,
        showlegend=True,
        hovermode="x unified",  # 启用统一的悬停模式
        # 添加交叉光标配置
        xaxis=dict(
            showspikes=True,
            spikecolor="gray",
            spikesnap="cursor",
            spikemode="across",
            spikethickness=1,
        ),
        xaxis2=dict(
            showspikes=True,
            spikecolor="gray",
            spikesnap="cursor",
            spikemode="across",
            spikethickness=1,
        ),
    )

    # 统一设置两个子图的X轴，确保范围和刻度一致，并添加交叉光标
    x_range = [min(periods), max(periods)] if periods else [0, 1]

    fig.update_xaxes(
        title_text="退休后期数",
        row=1,
        col=1,
        range=x_range,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )  # 上方资产余额图

    fig.update_xaxes(
        title_text="退休后期数",
        row=2,
        col=1,
        range=x_range,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )  # 下方提取金额图

    fig.update_yaxes(
        title_text="资产余额 ($)",
        row=1,
        col=1,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )
    fig.update_yaxes(
        title_text="提取金额 ($)",
        row=2,
        col=1,
        showgrid=True,
        gridcolor="lightgray",
        showspikes=True,
        spikecolor="gray",
        spikesnap="cursor",
        spikemode="across",
        spikethickness=1,
    )

    return fig


def main():
    st.set_page_config(page_title="Life Runway", page_icon="💰", layout="wide")

    # 标题和快速预览
    col_title, col_preview = st.columns([2, 1])

    with col_title:
        st.title("💰 财务自由计算器")

    with col_preview:
        st.subheader("🎯 快速预览")

    st.markdown("---")

    # 侧边栏输入参数
    with st.sidebar:
        st.header("📊 计算参数")

        # 基础参数
        st.subheader("基础设置")
        initial_assets = st.number_input(
            "当前可投资资产 ($)",
            min_value=0.0,
            value=100000.0,
            step=10000.0,
            help="当前拥有的可投资金融资产总额",
        )

        nominal_return = (
            st.slider(
                "名义投资回报率 (%)",
                min_value=0.0,
                max_value=20.0,
                value=7.0,
                step=0.1,
                help="预期年化投资回报率（未扣除通胀）",
            )
            / 100
        )

        inflation_rate = (
            st.slider(
                "通货膨胀率 (%)",
                min_value=0.0,
                max_value=10.0,
                value=3.0,
                step=0.1,
                help="预期年化通胀率",
            )
            / 100
        )

        time_granularity = st.selectbox(
            "计算时间粒度",
            ["yearly", "monthly"],
            index=0,
            help="选择按年或按月进行计算",
        )

        # 退休前阶段
        st.subheader("退休前积累阶段")
        periods_to_retirement = st.number_input(
            f"距离退休期数 ({'年' if time_granularity == 'yearly' else '月'})",
            min_value=1,
            value=30 if time_granularity == "yearly" else 360,
            step=1,
        )

        contribution_per_period = st.number_input(
            f"每期净投入 ($) ({'年' if time_granularity == 'yearly' else '月'})",
            value=12000.0 if time_granularity == "yearly" else 1000.0,
            step=100.0,
            help="每期投入的净现金流，可以为负数（表示提取）",
        )

        contribution_growth_rate = (
            st.slider(
                "投入增长率 (%)",
                min_value=0.0,
                max_value=10.0,
                value=2.0,
                step=0.1,
                help="每期投入金额的年化增长率",
            )
            / 100
        )

        # 退休后阶段
        st.subheader("退休后提取阶段")
        withdrawal_mode = st.selectbox(
            "提取方式",
            ["percentage", "fixed"],
            format_func=lambda x: "按比例提取" if x == "percentage" else "固定金额提取",
        )

        if withdrawal_mode == "percentage":
            withdrawal_rate = (
                st.slider(
                    "提取比例 (%)",
                    min_value=1.0,
                    max_value=10.0,
                    value=4.0,
                    step=0.1,
                    help="每期按资产余额的百分比提取",
                )
                / 100
            )
            withdrawal_amount = None
        else:
            withdrawal_amount = st.number_input(
                f"固定提取金额 ($) ({'年' if time_granularity == 'yearly' else '月'})",
                min_value=0.0,
                value=40000.0 if time_granularity == "yearly" else 3333.0,
                step=100.0,
                help="输入当前购买力的提取金额。系统会自动考虑退休前的通胀影响，将此金额调整到退休时点的等价名义金额。",
            )
            withdrawal_rate = None

        if withdrawal_mode == "fixed":
            withdrawal_inflation_adjusted = st.checkbox(
                "提取金额通胀调整",
                value=True,
                help="是否在退休后继续根据通胀调整提取金额。注意：无论此选项如何设置，系统都会考虑退休前的通胀影响。",
            )
        else:
            withdrawal_inflation_adjusted = False

        withdrawal_periods_total = st.number_input(
            f"退休后总期数 ({'年' if time_granularity == 'yearly' else '月'})",
            min_value=1,
            value=30 if time_granularity == "yearly" else 360,
            step=1,
        )

    # 在标题右侧添加快速预览和计算按钮
    with col_preview:
        # 实时计算预览
        real_return = (1 + nominal_return) / (1 + inflation_rate) - 1
        st.metric("实际回报率", f"{real_return * 100:.2f}%")

        # 计算按钮
        if st.button("🚀 开始计算", type="primary", use_container_width=True):
            st.session_state.calculate = True

    # 主要内容区域
    # 执行计算
    if st.session_state.get("calculate", False):
        with st.spinner("正在计算..."):
            # 创建输入对象
            inputs = CalculatorInputs(
                initial_assets=initial_assets,
                nominal_return=nominal_return,
                inflation_rate=inflation_rate,
                time_granularity=time_granularity,
                periods_to_retirement=int(periods_to_retirement),
                contribution_per_period=contribution_per_period,
                contribution_growth_rate=contribution_growth_rate,
                withdrawal_mode=withdrawal_mode,
                withdrawal_rate=withdrawal_rate,
                withdrawal_amount=withdrawal_amount,
                withdrawal_inflation_adjusted=withdrawal_inflation_adjusted,
                withdrawal_periods_total=int(withdrawal_periods_total),
            )

            # 执行计算
            calculator = RetirementCalculator(inputs)
            result = calculator.calculate()

            # 显示结果
            st.markdown("---")
            st.header("📈 计算结果")

            # 结果概览
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                if result.status == "surplus":
                    st.success("✅ 资金充足")
                elif result.status == "balanced":
                    st.warning("⚖️ 资金平衡")
                else:
                    st.error("❌ 资金不足")

            with col2:
                st.metric(
                    "退休时资产",
                    format_currency(result.assets_at_retirement),
                    delta=format_currency(result.assets_at_retirement - initial_assets),
                )

            with col3:
                if result.final_assets is not None:
                    st.metric("最终剩余", format_currency(result.final_assets))
                else:
                    st.metric("资产耗尽时间", f"第{result.depletion_time}期")

            with col4:
                st.metric("最低余额", format_currency(result.minimum_assets))

            # 图表展示
            st.subheader("📊 资产演化分析")
            fig1 = create_asset_evolution_chart(result)
            st.plotly_chart(fig1, use_container_width=True)

            if result.decumulation_series:
                st.subheader("🎯 退休后可持续性分析")
                fig2 = create_withdrawal_sustainability_chart(result)
                if fig2:
                    st.plotly_chart(fig2, use_container_width=True)

            # 详细报告
            with st.expander("📋 详细计算报告", expanded=False):
                report = generate_summary_report(result, inputs)
                st.text(report)

            # 数据表格
            with st.expander("📊 详细数据", expanded=False):
                if result.accumulation_series:
                    st.subheader("退休前积累阶段")
                    df_acc = pd.DataFrame(result.accumulation_series)

                    # 重命名列名为有意义的中文名称
                    df_acc_display = df_acc.copy()
                    df_acc_display = df_acc_display.rename(
                        columns={
                            "period": "期数",
                            "assets": "资产总额 ($)",
                            "contribution": "当期投入 ($)",
                            "return": "当期收益 ($)",
                        }
                    )

                    # 格式化金额列，保留2位小数
                    for col in ["资产总额 ($)", "当期投入 ($)", "当期收益 ($)"]:
                        if col in df_acc_display.columns:
                            df_acc_display[col] = df_acc_display[col].apply(
                                lambda x: f"{x:,.2f}"
                            )

                    st.dataframe(df_acc_display, use_container_width=True)

                if result.decumulation_series:
                    st.subheader("退休后提取阶段")
                    df_dec = pd.DataFrame(result.decumulation_series)

                    # 重命名列名为有意义的中文名称
                    df_dec_display = df_dec.copy()
                    df_dec_display = df_dec_display.rename(
                        columns={
                            "period": "期数",
                            "assets_before_withdrawal": "提取前资产 ($)",
                            "withdrawal": "提取金额 ($)",
                            "assets_after_withdrawal": "提取后资产 ($)",
                            "return": "当期收益 ($)",
                        }
                    )

                    # 格式化金额列，保留2位小数
                    for col in [
                        "提取前资产 ($)",
                        "提取金额 ($)",
                        "提取后资产 ($)",
                        "当期收益 ($)",
                    ]:
                        if col in df_dec_display.columns:
                            df_dec_display[col] = df_dec_display[col].apply(
                                lambda x: f"{x:,.2f}"
                            )

                    st.dataframe(df_dec_display, use_container_width=True)


if __name__ == "__main__":
    main()
