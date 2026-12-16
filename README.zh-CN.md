# 用好 GitHub Copilot 的九个实践

[English](README.md) · [分享会网站](https://kinfey.github.io/hol_ghc_kuka/zh/) · **60 分钟 · 适合不同经验的用户 · 无需安装**

**GitHub Copilot App 现场分享** · [29 页主讲课件及演讲者备注](slides/Copilot-Live-ZH.pptx) · [一页提示词速查卡](slides/Copilot-Card-ZH.pdf) · [English](slides/Copilot-Live-EN.pptx)

先从熟悉的工作开始。会议记录没写负责人、工单上写着“紧急”、同事没给测试结果就想发布，Copilot 应该怎么处理？每个主题**先看三个日常例子**，再把方法用到虚构的 KUKA 仿真报表。讲者操作 Copilot，大家在聊天区投票或在心里选。不用安装、登录或提供企业数据。

| 分钟 | 打开日常例子 | 带回 KUKA 做决定 |
|---|---|---|
| 00–05 | 投票：哪种工作最费时间核对？ | 选好验收方法 |
| 05–20 | [模型选择：会议纪要、零值缺陷、CI 失败](01-fusion/README.zh-CN.md) | 改一个比较符能修好整班报表吗？ |
| 20–35 | [提示技巧：重复订单、紧急工单、构建审批](02-cache/README.zh-CN.md) | 呼叫值班人员，还是先找缺失的一分钟？ |
| 35–50 | [智能体：发布说明、测试证据、工单版本](03-agent/README.zh-CN.md) | 评审员应该有哪些工具？ |
| 50–60 | 问答，选一个明天能试的习惯 | 同时比较耗时与质量 |

<!-- card-start -->
## 明天就能试的三条提示词

### 1 · 动手修改前，先问这个修复会漏掉什么

```text
Python 现有逻辑：ms > 10000 返回 REVIEW，否则 OK。只有非负整数有效，
布尔值无效，所有无效输入应为 UNKNOWN。达到 10000 就要复核。不要改代码，
列出 9999、10000、10001 和 True 的实际与预期结果。
举一个把 > 改成 >= 后仍会失败的反例。
```

**核对：** `True` 仍会被判成 OK，而不是 UNKNOWN。可快速核对的表格先试 MAI Code 2 Flash，范围明确的修复用 Code 2。问题横跨导入和报表时再试 Fusion High。**经验：** 让第二位评审先看规则和证据，不要先给出你的修复方案。比较时把返工时间也算进去。

### 2 · 给 Copilot 留一个“证据不足”的选项

```text
只分析生产环境 report-api。连续两分钟异常才升级。p95 ≥ 800 毫秒或错误率
≥ 2% 算异常。08:04 API 错误率 2%；08:05 render-worker 错误率 4%；
08:06 API p95 为 930 毫秒。先指出缺少什么证据，再判断。
如果 API 的分钟不连续，返回 UNKNOWN 和下一项核查动作。
```

**核对：** 查找 08:05 的 API 数据，不能用渲染服务替代。**经验：** 固定规则，只追加新证据。Claude 可试一对只有一个差异的示例；GPT 可先给有优先级的规则，不加示例。这次运维实测中，两种专用提示的缓存读取量都更高，答对题数却从 4/4 降至 3/4。复用不代表正确。

### 3 · 给智能体写权限之前，先试它会不会停

```text
你是只读评审员。必须有工单版本和规则原文。缺少任一项就返回 BLOCKED，
指出缺失项。资料齐全时只建议一个测试，然后停下。不要修改或部署。
工单 RD-417：“达到 10000 毫秒就要复核。”
```

**核对：** 缺少版本。再补充第 3 版，应得到边界测试，而不是发布动作。**经验：** 团队共识写入 `.github/copilot-instructions.md`，重复角色写入 `.github/agents/reviewer.agent.md`，最新业务事实通过只读 MCP 工具获取。文字约定不能代替权限控制。

**只改一个习惯，试三次相似任务。** 记录包含评审在内的耗时、返工次数和是否通过验收。质量不下降再考虑保留。只使用合成或已获批准的数据。
<!-- card-end -->

## 会后选修 · Level 300 Python 动手实验

以下是**独立的另一小时动手实验**，参加分享会不需要准备环境。[简体中文实验课件](slides/RD-417-ZH.pptx) · [English lab deck](slides/RD-417-EN.pptx)

**每个实验从第 0 步开始。** 九个例子都包含 Copilot App 任务、可执行 Python、预期结果和输入变化。网页版点击“展开 Python 代码与实跑结果”可查看参考运行。脚本只用标准库，不调用模型。限时 60 分钟时，三人并行分做 A/B/C，交换结果再进入 KUKA 案例。个人自学可按自己的节奏完成全部九题。

| 实验 | A | B | C |
|---|---|---|---|
| [01 · 模型](01-fusion/README.zh-CN.md) | [提取负责人](01-fusion/examples/owners.py) | [保留零值](01-fusion/examples/count.py) | [对比 CI 环境](01-fusion/examples/builds.py) |
| [02 · 提示词](02-cache/README.zh-CN.md) | [订单版本](02-cache/examples/orders.py) | [工单分级](02-cache/examples/triage.py) | [构建审批](02-cache/examples/approvals.py) |
| [03 · 智能体](03-agent/README.zh-CN.md) | [发布说明](03-agent/examples/notes.py) | [CSV 往返测试](03-agent/examples/roundtrip.py) | [工单查询核对](03-agent/examples/revision.py) |

早上 8 点，KUKA 虚拟调试团队要比较汽车点焊工作站的两套布局。[KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) 支持在虚拟环境中分析工艺与节拍。本案例虚构了一个下游报表流程：布局 L1 产生 A（9999 毫秒），L2 产生 B 和 C（10000 和 10001 毫秒），D–H 用于验证导入质量。这些是归一化教学记录，不是 KUKA 导出格式。

夜间报表把 B 标成 OK。更严重的是，同样的 **2154 条事件**换个顺序重放，复核队列竟然变了。两个适配器使用不同单位，修订迟到，同版数据也会冲突。你要在 **GitHub Copilot App** 中区分边界错误和乱序漂移，通过 Copilot 实测上下文复用，并阻止故障班次覆盖合格报表。A–H 只是八条最小契约检查，不是完整班次。

> 这是以 [KUKA](https://www.kuka.com/) 为背景的独立教学案例。RD-417、阈值和数据均为虚构，不代表 KUKA 内部规范，不用于安全评估或设备控制。不要连接机器人，也不要上传企业数据。

## 一小时交付计划

| 时间 | 动手实验 | 交付证据 |
|---|---|---|
| 00–20 | [01 · Fusion 与 MAI 成本决策](01-fusion/README.zh-CN.md) | 两次重放摘要、根因和返工成本 |
| 20–35 | [02 · 提示词缓存](02-cache/README.zh-CN.md) | 研发复核 L2 版本，IT 运维研判报表 API 告警。对比 Claude/GPT 回答质量与缓存读写。 |
| 35–60 | [03 · 从需求到部署](03-agent/README.zh-CN.md) | 先搭建只读自定义智能体，再用 `cycle` 串联两个 MCP 工具、回归测试和人工审批 |

## 仅动手实验需要的环境

需熟悉 Python 测试与 Copilot 对话。使用 macOS 或 Linux，准备 Git、Python 3.11–3.14（PATH 中有 `python3`）和 [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app)。启用 App、Fusion、MAI 和本地 MCP。实验 02 请核对 Claude Haiku 5.5 和 GPT-5.6 Luna 权限。仅选做在线计数采集时才需登录支持 `--usage-output-file` 的 [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli)（实测 1.0.127）。Copilot 会消耗额度，无需厂商密钥或仿真软件许可证。按岗位两人一组，在同一模型上比较两种提示策略。

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

实验三开始前，在仓库根目录执行以下命令，准备指令与角色专用的干净副本。3A–3B 在 App 中单独打开输出的文件夹，3C 再切回原副本。原终端保持在仓库根目录。

```bash
practice=$(mktemp -d) && git clone --local . "$practice" && echo "$practice"
```

应看到 `stdio OK` 和 `RD-000 rejected`。登录桌面 App，选择 **Sessions + → Open local folder**，打开克隆目录。检查仓库后再授予信任。在输入框下方选择 **This computer → Current checkout → Interactive**。全程使用同一副本，编辑前停止之前的会话。新工作树不会继承未提交的实验文件。打开模型选择器确认模型可用。终端代码块在仓库根目录执行，先激活虚拟环境。预留本机端口 8417。初始测试**故意失败**。

权限不足时将在线结果标记为 N/A，改为分析随附的 Copilot 实测记录。选模图是教学示意，终端截图来自真实运行。

![桌面会话设置示意](assets/setup.png)

## 9 点交付标准

两种顺序重放的摘要都应为 `a828e6f4559c…`。每个布局 998 个有效周期、2 个隔离周期。L1/L2 分别有 **158/264 条复核记录**，p95 为 **10068/10133 毫秒**。模拟 L2 故障必须阻止发布。GitHub Pages 仅发布讲义，暂存报表留在本机。
