# Life Runway

-- 财务自由计算器 / Financial Freedom Calculator

[English](#english) | [中文](#中文)

---

## 中文

一个专业的退休规划和财务自由计算工具，支持详细的资产积累和提取模拟。

### 功能特点

- ✅ **严谨的计算逻辑**: 基于实际回报率，考虑通胀影响
- 📊 **灵活的时间粒度**: 支持按月或按年计算
- 💰 **多种提取方式**: 支持比例提取和固定金额提取
- 📈 **可视化分析**: 资产演化图表和可持续性分析
- 🎯 **详细报告**: 完整的计算过程和结果分析
- 🌍 **通胀调整**: 固定提取金额自动考虑退休前通胀影响

### 快速开始

#### 使用 uv 运行（推荐）

```bash
# 1. 确保已安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. 同步依赖
uv sync --no-install-project

# 3. 启动应用
uv run streamlit run app.py

# 或者使用便捷脚本
./start.sh
```

#### 传统方式运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动应用
streamlit run app.py
```

### 使用说明

#### 基础参数
- **当前可投资资产**: 目前拥有的金融资产总额
- **名义投资回报率**: 预期年化投资回报率（未扣除通胀）
- **通货膨胀率**: 预期年化通胀率
- **计算时间粒度**: 选择按年或按月进行精确计算

#### 退休前积累阶段
- **距离退休期数**: 从现在到退休的时间长度
- **每期净投入**: 每期投入的资金（可为负数表示提取）
- **投入增长率**: 投入金额的年化增长率

#### 退休后提取阶段
- **提取方式**: 
  - 比例提取：按资产余额的固定比例提取
  - 固定金额：每期提取固定金额（**输入当前购买力**，系统自动调整通胀）
- **计划提取期间**: 退休后的提取时间长度

### 核心特性：通胀调整

**重要**：当选择"固定金额提取"时，您输入的金额代表**当前购买力**。系统会：

1. **退休前调整**: 自动计算退休前的通胀累积效应
2. **退休后调整**: 可选择是否继续根据通胀调整提取金额

**示例**：如果您距离退休20年，输入月提取2000元，系统会：
- 计算20年通胀调整因子（假设3%通胀率 ≈ 1.81）
- 退休时实际提取约3612元/月
- 但购买力等同于现在的2000元/月

### 计算原理

#### 实际回报率计算
```
实际回报率 = (1 + 名义回报率) / (1 + 通胀率) - 1
```

#### 资产演化公式

**积累阶段**:
```
Assets_t = Assets_{t-1} × (1 + 实际回报率) + Contribution_t
```

**提取阶段**:
```
Assets_t = Assets_{t-1} × (1 + 实际回报率) - Withdrawal_t
```

#### 结果判断标准
- **资金充足 (surplus)**: 最终剩余资产 > 初始资产的10%
- **资金平衡 (balanced)**: 最终剩余资产 ≤ 初始资产的10%
- **资金不足 (shortfall)**: 在计划期间内资产耗尽

### 项目结构

```
life-runway/
├── AGENTS.md           # 需求规格说明
├── README.md          # 项目说明文档
├── calculator.py      # 核心计算逻辑
├── app.py            # Streamlit Web 应用
├── run.py            # 应用启动脚本
├── requirements.txt   # Python 依赖包
└── test_*.py         # 测试文件
```

### 技术栈

- **Python 3.12+**: 核心开发语言
- **Streamlit**: Web 应用框架
- **Plotly**: 交互式图表库
- **Pandas**: 数据处理
- **uv**: 现代 Python 包管理工具

---

## English

A professional retirement planning and financial freedom calculation tool that supports detailed asset accumulation and withdrawal simulation.

### Features

- ✅ **Rigorous Calculation Logic**: Based on real returns, considering inflation impact
- 📊 **Flexible Time Granularity**: Support monthly or yearly calculations
- 💰 **Multiple Withdrawal Methods**: Support percentage-based and fixed-amount withdrawals
- 📈 **Visual Analysis**: Asset evolution charts and sustainability analysis
- 🎯 **Detailed Reports**: Complete calculation process and result analysis
- 🌍 **Inflation Adjustment**: Fixed withdrawal amounts automatically consider pre-retirement inflation

### Quick Start

#### Using uv (Recommended)

```bash
# 1. Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Sync dependencies
uv sync --no-install-project

# 3. Start application
uv run streamlit run app.py

# Or use convenience script
./start.sh
```

#### Traditional Method

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start application
streamlit run app.py
```

### Usage Guide

#### Basic Parameters
- **Current Investable Assets**: Total amount of financial assets currently owned
- **Nominal Investment Return**: Expected annualized investment return (before inflation)
- **Inflation Rate**: Expected annualized inflation rate
- **Calculation Time Granularity**: Choose yearly or monthly for precise calculations

#### Pre-Retirement Accumulation Phase
- **Periods to Retirement**: Time length from now to retirement
- **Net Contribution per Period**: Funds invested each period (can be negative for withdrawals)
- **Contribution Growth Rate**: Annualized growth rate of contribution amounts

#### Post-Retirement Withdrawal Phase
- **Withdrawal Method**: 
  - Percentage Withdrawal: Fixed percentage of asset balance
  - Fixed Amount: Fixed amount per period (**input current purchasing power**, system auto-adjusts for inflation)
- **Planned Withdrawal Period**: Duration of post-retirement withdrawals

### Key Feature: Inflation Adjustment

**Important**: When selecting "Fixed Amount Withdrawal", your input represents **current purchasing power**. The system will:

1. **Pre-Retirement Adjustment**: Automatically calculate cumulative inflation effect before retirement
2. **Post-Retirement Adjustment**: Optional continued inflation adjustment for withdrawal amounts

**Example**: If you retire in 20 years and input $2000/month withdrawal, the system will:
- Calculate 20-year inflation adjustment factor (assuming 3% inflation ≈ 1.81)
- Actually withdraw ~$3612/month at retirement
- But purchasing power equals current $2000/month

### Calculation Principles

#### Real Return Rate Calculation
```
Real Return Rate = (1 + Nominal Return Rate) / (1 + Inflation Rate) - 1
```

#### Asset Evolution Formula

**Accumulation Phase**:
```
Assets_t = Assets_{t-1} × (1 + Real Return Rate) + Contribution_t
```

**Withdrawal Phase**:
```
Assets_t = Assets_{t-1} × (1 + Real Return Rate) - Withdrawal_t
```

#### Result Judgment Criteria
- **Surplus**: Final remaining assets > 10% of initial assets
- **Balanced**: Final remaining assets ≤ 10% of initial assets
- **Shortfall**: Assets depleted during planned period

### Project Structure

```
life-runway/
├── AGENTS.md           # Requirements specification
├── README.md          # Project documentation
├── calculator.py      # Core calculation logic
├── app.py            # Streamlit web application
├── run.py            # Application startup script
├── requirements.txt   # Python dependencies
└── test_*.py         # Test files
```

### Tech Stack

- **Python 3.12+**: Core development language
- **Streamlit**: Web application framework
- **Plotly**: Interactive charting library
- **Pandas**: Data processing
- **uv**: Modern Python package management tool

### Development Notes

This project is implemented strictly according to the requirements specification in AGENTS.md, ensuring:

1. **Calculation Accuracy**: All calculations based on period-by-period simulation, no simplified formulas
2. **User Friendly**: Clear interface and detailed result explanations
3. **Extensibility**: Modular design for easy feature expansion
4. **Maintainability**: Complete documentation and test coverage

### License

MIT License