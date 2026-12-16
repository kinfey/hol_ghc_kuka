# 消失的 10 秒

[English](README.md) · [实验网站](https://kinfey.github.io/hol_ghc_kuka/zh/) · **60 分钟 / Level 300 / Python**

[简体中文 PowerPoint](slides/RD-417-ZH.pptx) · [English PowerPoint](slides/RD-417-EN.pptx) · 放映时单击揭示结论。课件供随堂查阅，不需要另外安排一小时讲授。

早上 8 点，KUKA 虚拟调试团队要比较汽车点焊工作站的两套布局。[KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) 支持在虚拟环境中分析工艺与节拍。本案例虚构了一个下游报表流程：布局 L1 产生 A（9999 毫秒），L2 产生 B 和 C（10000 和 10001 毫秒），D–H 用于验证导入质量。这些是归一化教学记录，不是 KUKA 导出格式。

夜间报表把 B 标成 OK，导致 L2 的两条待复核记录只剩一条。你要用 **GitHub Copilot App** 定位差异、降低重复上下文成本，在 9 点前发布修正报表。仅凭三条有效记录不能判断哪套布局更好。

> 这是以 [KUKA](https://www.kuka.com/) 为背景的独立教学案例。RD-417、阈值和数据均为虚构，不代表 KUKA 内部规范，不用于安全评估或设备控制。不要连接机器人，也不要上传企业数据。

## 一小时交付计划

| 时间 | 动手实验 | 交付证据 |
|---|---|---|
| 00–20 | [01 · Fusion 与 MAI 成本决策](01-fusion/README.zh-CN.md) | A–H 判定、路由选择和返工成本 |
| 20–35 | [02 · 提示词缓存](02-cache/README.zh-CN.md) | 两家模型各三次请求的前缀指纹与读取量 |
| 35–60 | [03 · 从需求到部署](03-agent/README.zh-CN.md) | MCP 工单版本、红绿测试和本地 JSON 端点 |

## 计时前准备

建议两人一组，一人操作、一人评审。需熟悉 Python 测试与 Copilot 对话。使用 macOS 或 Linux，准备 Git、curl、Python 3.11–3.14（PATH 中有 `python3`）和 [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app)。使用获准启用桌面 App、Fusion、MAI 和本地 MCP 的账号。Copilot 可能消耗额度；必做部分不需要厂商 API 密钥、CLI 或仿真软件许可证。

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

应看到 `stdio OK` 和 `RD-000 rejected`。登录桌面 App，选择 **Sessions + → Open local folder**，打开克隆目录。检查仓库后再授予信任。在输入框下方选择 **This computer → Current checkout → Interactive**。全程使用同一副本，编辑前停止之前的会话。新工作树不会继承未提交的实验文件。打开模型选择器确认模型可用。终端代码块在仓库根目录执行，先激活虚拟环境。预留本机端口 8417。初始测试**故意失败**。

若某个模型不可见，换用已获准的模型，将缺失的对比标为 N/A。若无法使用 Copilot，手工推演用例、运行离线探针，再走实验 03 的参考路径。这样能练习验收流程，但不代表实际路由。选模图是教学示意，终端截图来自真实运行。

![桌面会话设置示意](assets/setup.png)

## 9 点交付标准

解释为什么 B 的结果变了、为什么 F 不能当数字，以及为什么缓存命中不代表答案正确。暂存报表必须包含 **1 个 OK、2 个 REVIEW、5 个 UNKNOWN**。GitHub Pages 仅发布讲义，报表留在本机。
