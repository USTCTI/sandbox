# 本地主机攻防沙箱测试系统 (Local Sandbox Security Test System)

这是一个基于 Python 开发的自动化攻防沙箱测试系统。该系统能够模拟攻击者从本机对本机发起多种类型的网络攻击和系统渗透尝试，同时部署多层防御机制进行实时检测、拦截和响应。

系统设计用于在设定的周期内（默认2小时）持续运行，自动记录所有数据，并最终生成包含图表和详细统计数据的 PDF 报告。

## 主要功能

### 1. 攻击模拟 (Attacker Module)
系统内置攻击模拟器，能够在安全可控的范围内模拟以下攻击行为：
- **端口扫描 (Port Scanning)**: 随机扫描本地的高位端口，模拟侦察行为。
- **暴力破解 (Brute Force)**: 对内置的诱捕服务发起基于字典的密码猜测攻击。
- **文件篡改 (File Tampering)**: 模拟勒索软件或恶意脚本，在指定目录下创建、修改或删除文件。

### 2. 防御与检测 (Defender Module)
- **网络诱捕 (Honey Pot)**: 监听特定服务端口，识别非法的扫描和登录尝试，并实施模拟封禁。
- **文件完整性监控 (File Integrity Monitor)**: 利用 `watchdog` 实时监控关键目录，一旦发现异常文件变动立即告警。

### 3. 系统监控 (System Monitor)
- 实时采集 CPU 和 内存使用率。
- 当资源消耗超过设定阈值（默认 80%）时触发性能告警，模拟资源耗尽攻击（DoS）的检测。

### 4. 报告与分析 (Reporting)
测试结束后，系统会自动分析收集到的数据并生成：
- **统计图表**: 攻击/防御成功率柱状图、资源使用趋势折线图。
- **PDF 报告**: 包含执行摘要、详细统计和最近的安全事件日志。
- **日志文件**: 完整的运行日志记录在 `sandbox_sys/logs` 目录下。

## 目录结构

```
sandbox_sys/
├── core/
│   ├── attacker.py      # 攻击模拟模块
│   ├── defender.py      # 防御检测模块
│   ├── event_manager.py # 事件中心与日志管理
│   ├── monitor.py       # 系统资源监控
│   └── reporter.py      # 报表生成模块
├── config.py            # 全局配置文件
├── main.py              # 系统主逻辑
├── dummy_files/         # 用于文件篡改测试的目录（自动创建）
├── logs/                # 运行日志目录
└── reports/             # PDF报告输出目录
run_sandbox.py           # 启动脚本
requirements.txt         # 依赖列表
```

## 安装与运行

### 1. 环境要求
- Python 3.8+
- 支持 Windows 和 macOS

### 2. 安装依赖
在项目根目录下运行：

```bash
pip install -r sandbox_sys/requirements.txt
```

依赖包包括：`psutil`, `watchdog`, `matplotlib`, `fpdf`, `pandas`, `requests`。

### 3. 配置 (可选)
你可以修改 `sandbox_sys/config.py` 文件来调整测试参数：
- `TEST_DURATION`: 测试持续时间（秒）。
- `ATTACK_INTERVAL`: 攻击频率。
- `CPU_THRESHOLD` / `MEMORY_THRESHOLD`: 告警阈值。

### 4. 启动系统
运行启动脚本开始测试：

```bash
python run_sandbox.py
```

程序将在终端显示实时状态。测试结束后（或按 `Ctrl+C` 手动停止），PDF 报告将生成在 `sandbox_sys/reports/` 目录下。

## 示例报告
报告包含：
- **执行摘要**: 测试时长、总攻击数、检测率、拦截数。
- **可视化图表**: 攻击统计图、系统资源时序图。
- **事件审计**: 详细的报警与响应日志表。
