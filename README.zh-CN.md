# 消失的 10 秒

[English](README.md) · [实验网站](https://kinfey.github.io/hol_ghc_kuka/zh/) · **60 分钟 / Level 300 / Python**

[简体中文 PowerPoint](slides/RD-417-ZH.pptx) · [English PowerPoint](slides/RD-417-EN.pptx) · 放映时单击揭示结论。课件供随堂查阅，不需要另外安排一小时讲授。

早上 8 点，KUKA 虚拟调试团队要比较汽车点焊工作站的两套布局。[KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) 支持在虚拟环境中分析工艺与节拍。本案例虚构了一个下游报表流程：布局 L1 产生 A（9999 毫秒），L2 产生 B 和 C（10000 和 10001 毫秒），D–H 用于验证导入质量。这些是归一化教学记录，不是 KUKA 导出格式。

夜间报表把 B 标成 OK。更严重的是，同样的 **2154 条事件**换个顺序重放，复核队列竟然变了。两个适配器使用不同单位，修订迟到，同版数据也会冲突。你要在 **GitHub Copilot App** 中区分边界错误和乱序漂移，通过 Copilot 实测上下文复用，并阻止故障班次覆盖合格报表。A–H 只是八条最小契约检查，不是完整班次。

> 这是以 [KUKA](https://www.kuka.com/) 为背景的独立教学案例。RD-417、阈值和数据均为虚构，不代表 KUKA 内部规范，不用于安全评估或设备控制。不要连接机器人，也不要上传企业数据。

## 一小时交付计划

| 时间 | 动手实验 | 交付证据 |
|---|---|---|
| 00–20 | [01 · Fusion 与 MAI 成本决策](01-fusion/README.zh-CN.md) | 两次重放摘要、根因和返工成本 |
| 20–35 | [02 · 提示词缓存](02-cache/README.zh-CN.md) | 研发复核 L2 版本，IT 运维研判报表 API 告警。对比 Claude/GPT 回答质量与缓存读写。 |
| 35–60 | [03 · 从需求到部署](03-agent/README.zh-CN.md) | 先搭建只读自定义智能体，再用 `cycle` 串联两个 MCP 工具、回归测试和人工审批 |

## 计时前准备

需熟悉 Python 测试与 Copilot 对话。使用 macOS 或 Linux，准备 Git、Python 3.11–3.14（PATH 中有 `python3`）和 [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app)。启用 App、Fusion、MAI 和本地 MCP。实验 02 请核对 Claude Haiku 5.5 和 GPT-5.6 Luna 权限。仅选做在线计数采集时才需登录支持 `--usage-output-file` 的 [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli)（实测 1.0.127）。Copilot 会消耗额度，无需厂商密钥或仿真软件许可证。按岗位两人一组，在同一模型上比较两种提示策略。

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

应看到 `stdio OK` 和 `RD-000 rejected`。登录桌面 App，选择 **Sessions + → Open local folder**，打开克隆目录。检查仓库后再授予信任。在输入框下方选择 **This computer → Current checkout → Interactive**。全程使用同一副本，编辑前停止之前的会话。新工作树不会继承未提交的实验文件。打开模型选择器确认模型可用。终端代码块在仓库根目录执行，先激活虚拟环境。预留本机端口 8417。初始测试**故意失败**。

权限不足时将在线结果标记为 N/A，改为分析随附的 Copilot 实测记录。选模图是教学示意，终端截图来自真实运行。

![桌面会话设置示意](assets/setup.png)

## 9 点交付标准

两种顺序重放的摘要都应为 `a828e6f4559c…`。每个布局 998 个有效周期、2 个隔离周期。L1/L2 分别有 **158/264 条复核记录**，p95 为 **10068/10133 毫秒**。模拟 L2 故障必须阻止发布。GitHub Pages 仅发布讲义，暂存报表留在本机。
