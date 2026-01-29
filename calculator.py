"""
退休/财务自由计算器核心逻辑
Financial Freedom Calculator Core Logic
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class CalculatorInputs:
    """计算器输入参数"""

    # 基础参数
    initial_assets: float
    nominal_return: float  # 年化名义回报率
    inflation_rate: float  # 年化通胀率
    time_granularity: str  # "monthly" 或 "yearly"

    # 退休前阶段
    periods_to_retirement: int
    contribution_per_period: float  # 每期净投入，可为负

    # 退休后阶段
    withdrawal_mode: str  # "percentage" 或 "fixed"
    withdrawal_periods_total: int = 30  # 退休后总期数

    # 可选参数
    contribution_growth_rate: float = 0.0  # 投入增长率
    withdrawal_rate: Optional[float] = None  # 比例提取率
    withdrawal_amount: Optional[float] = None  # 固定提取金额
    withdrawal_inflation_adjusted: bool = True


@dataclass
class CalculationResult:
    """计算结果"""

    status: str  # "surplus", "balanced", "shortfall"
    assets_at_retirement: float
    final_assets: Optional[float]
    depletion_time: Optional[int]  # 资产耗尽时间（期数）
    minimum_assets: float

    # 时间序列数据
    accumulation_series: List[Dict[str, float]]
    decumulation_series: List[Dict[str, float]]

    # 汇总信息
    total_contributions: float
    total_withdrawals: float
    real_return_rate: float


class RetirementCalculator:
    """退休计算器主类"""

    def __init__(self, inputs: CalculatorInputs):
        self.inputs = inputs
        self.real_return_rate = self._calculate_real_return()
        self.period_return_rate = self._calculate_period_return()

    def _calculate_real_return(self) -> float:
        """计算实际回报率"""
        return (1 + self.inputs.nominal_return) / (1 + self.inputs.inflation_rate) - 1

    def _calculate_period_return(self) -> float:
        """计算期间回报率"""
        if self.inputs.time_granularity == "monthly":
            return (1 + self.real_return_rate) ** (1 / 12) - 1
        else:
            return self.real_return_rate

    def _calculate_inflation_factor(self, period: int) -> float:
        """计算通胀调整因子"""
        if self.inputs.time_granularity == "monthly":
            monthly_inflation = (1 + self.inputs.inflation_rate) ** (1 / 12) - 1
            return (1 + monthly_inflation) ** period
        else:
            return (1 + self.inputs.inflation_rate) ** period

    def calculate_accumulation_phase(self) -> Tuple[float, List[Dict[str, float]]]:
        """计算退休前积累阶段"""
        assets = self.inputs.initial_assets
        series = []
        total_contributions = 0

        for period in range(self.inputs.periods_to_retirement):
            # 计算当期投入（考虑增长率）
            if self.inputs.contribution_growth_rate > 0:
                if self.inputs.time_granularity == "monthly":
                    monthly_growth = (1 + self.inputs.contribution_growth_rate) ** (
                        1 / 12
                    ) - 1
                    contribution = self.inputs.contribution_per_period * (
                        (1 + monthly_growth) ** period
                    )
                else:
                    contribution = self.inputs.contribution_per_period * (
                        (1 + self.inputs.contribution_growth_rate) ** period
                    )
            else:
                contribution = self.inputs.contribution_per_period

            # 资产增长 + 投入
            assets = assets * (1 + self.period_return_rate) + contribution
            total_contributions += contribution

            series.append(
                {
                    "period": period + 1,
                    "assets": assets,
                    "contribution": contribution,
                    "return": assets * self.period_return_rate if period > 0 else 0,
                }
            )

        return assets, series

    def calculate_decumulation_phase(
        self, starting_assets: float
    ) -> Tuple[str, Optional[float], Optional[int], List[Dict[str, float]]]:
        """计算退休后提取阶段"""
        assets = starting_assets
        series = []
        total_withdrawals = 0
        minimum_assets = starting_assets

        # 如果是固定金额提取，需要先将当前购买力调整到退休时点
        base_withdrawal_amount = self.inputs.withdrawal_amount
        if (
            self.inputs.withdrawal_mode == "fixed"
            and base_withdrawal_amount is not None
        ):
            # 计算退休前的通胀调整因子
            retirement_inflation_factor = self._calculate_inflation_factor(
                self.inputs.periods_to_retirement
            )
            # 将当前购买力的提取金额调整到退休时点的名义金额
            base_withdrawal_amount = (
                self.inputs.withdrawal_amount * retirement_inflation_factor
            )

        for period in range(self.inputs.withdrawal_periods_total):
            # 计算当期提取金额
            if self.inputs.withdrawal_mode == "percentage":
                withdrawal = assets * self.inputs.withdrawal_rate
            else:  # fixed
                if self.inputs.withdrawal_inflation_adjusted:
                    # 在退休时点基础上继续进行通胀调整
                    post_retirement_inflation_factor = self._calculate_inflation_factor(
                        period
                    )
                    withdrawal = (
                        base_withdrawal_amount * post_retirement_inflation_factor
                    )
                else:
                    # 不进行退休后通胀调整，但仍需要考虑退休前的通胀
                    withdrawal = base_withdrawal_amount

            # 资产演化：先获得回报，再提取
            assets_after_return = assets * (1 + self.period_return_rate)
            assets = assets_after_return - withdrawal
            total_withdrawals += withdrawal

            # 检查资产是否耗尽
            if assets < 0:
                return "shortfall", None, period + 1, series

            minimum_assets = min(minimum_assets, assets)

            series.append(
                {
                    "period": period + 1,
                    "assets_before_withdrawal": assets_after_return,
                    "withdrawal": withdrawal,
                    "assets_after_withdrawal": assets,
                    "return": assets_after_return - assets + withdrawal
                    if period > 0
                    else 0,
                }
            )

        # 判断最终状态
        if assets > starting_assets * 0.1:  # 剩余资产超过初始的10%认为是盈余
            status = "surplus"
        else:
            status = "balanced"

        return status, assets, None, series

    def calculate(self) -> CalculationResult:
        """执行完整计算"""
        # 退休前积累阶段
        assets_at_retirement, accumulation_series = self.calculate_accumulation_phase()

        # 退休后提取阶段
        status, final_assets, depletion_time, decumulation_series = (
            self.calculate_decumulation_phase(assets_at_retirement)
        )

        # 计算最低资产余额
        minimum_assets = assets_at_retirement
        if decumulation_series:
            minimum_assets = min(
                minimum_assets,
                min(item["assets_after_withdrawal"] for item in decumulation_series),
            )

        # 计算总投入和总提取
        total_contributions = sum(item["contribution"] for item in accumulation_series)
        total_withdrawals = (
            sum(item["withdrawal"] for item in decumulation_series)
            if decumulation_series
            else 0
        )

        return CalculationResult(
            status=status,
            assets_at_retirement=assets_at_retirement,
            final_assets=final_assets,
            depletion_time=depletion_time,
            minimum_assets=minimum_assets,
            accumulation_series=accumulation_series,
            decumulation_series=decumulation_series,
            total_contributions=total_contributions,
            total_withdrawals=total_withdrawals,
            real_return_rate=self.real_return_rate,
        )


def format_currency(amount: float) -> str:
    """格式化货币显示"""
    if amount >= 1_000_000:
        return f"${amount / 1_000_000:.2f}M"
    elif amount >= 1_000:
        return f"${amount / 1_000:.1f}K"
    else:
        return f"${amount:.0f}"


def format_percentage(rate: float) -> str:
    """格式化百分比显示"""
    return f"{rate * 100:.2f}%"


def generate_summary_report(result: CalculationResult, inputs: CalculatorInputs) -> str:
    """生成计算结果摘要报告"""
    time_unit = "月" if inputs.time_granularity == "monthly" else "年"

    report = f"""
=== 退休财务规划计算结果 ===

【基本参数】
• 当前资产: {format_currency(inputs.initial_assets)}
• 名义回报率: {format_percentage(inputs.nominal_return)}
• 通胀率: {format_percentage(inputs.inflation_rate)}
• 实际回报率: {format_percentage(result.real_return_rate)}
• 计算粒度: {time_unit}

【退休前积累阶段】
• 积累期间: {inputs.periods_to_retirement} {time_unit}
• 每期投入: {format_currency(inputs.contribution_per_period)}
• 总投入金额: {format_currency(result.total_contributions)}
• 退休时资产: {format_currency(result.assets_at_retirement)}

【退休后提取阶段】
• 提取方式: {"比例提取" if inputs.withdrawal_mode == "percentage" else "固定金额"}
"""

    if inputs.withdrawal_mode == "percentage":
        report += f"• 提取比例: {format_percentage(inputs.withdrawal_rate)}\n"
    else:
        report += (
            f"• 提取金额（当前购买力）: {format_currency(inputs.withdrawal_amount)}\n"
        )

        # 计算退休时点的调整金额
        if inputs.withdrawal_amount:
            # 计算退休前通胀调整因子
            if inputs.time_granularity == "monthly":
                monthly_inflation = (1 + inputs.inflation_rate) ** (1 / 12) - 1
                retirement_inflation_factor = (
                    1 + monthly_inflation
                ) ** inputs.periods_to_retirement
            else:
                retirement_inflation_factor = (
                    1 + inputs.inflation_rate
                ) ** inputs.periods_to_retirement

            adjusted_amount = inputs.withdrawal_amount * retirement_inflation_factor
            report += f"• 退休时点提取金额: {format_currency(adjusted_amount)}\n"

        report += f"• 退休后通胀调整: {'是' if inputs.withdrawal_inflation_adjusted else '否'}\n"

    report += f"• 计划提取期间: {inputs.withdrawal_periods_total} {time_unit}\n"

    if result.total_withdrawals > 0:
        report += f"• 总提取金额: {format_currency(result.total_withdrawals)}\n"

    report += "\n【计算结果】\n"

    if result.status == "surplus":
        report += "✅ 资金充足 - 退休计划可持续\n"
        report += f"• 最终剩余资产: {format_currency(result.final_assets)}\n"
        report += f"• 最低资产余额: {format_currency(result.minimum_assets)}\n"
    elif result.status == "balanced":
        report += "⚖️ 资金平衡 - 退休计划刚好够用\n"
        report += f"• 最终剩余资产: {format_currency(result.final_assets)}\n"
        report += f"• 最低资产余额: {format_currency(result.minimum_assets)}\n"
    else:  # shortfall
        report += "❌ 资金不足 - 退休计划不可持续\n"
        report += f"• 资产将在第 {result.depletion_time} {time_unit}耗尽\n"
        report += f"• 最低资产余额: {format_currency(result.minimum_assets)}\n"

    return report
