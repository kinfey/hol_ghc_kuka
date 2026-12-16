# 哪些约定要复用，哪些工作能委派？

[首页](../README.zh-CN.md) · [English](README.md) · **动手实验 · 第 35–60 分钟 / Level 300**

## 0 · 最佳实践：动手验证三种委派方式（3 分钟）

自定义智能体是可以反复选择的角色，不是新模型。在临时副本练习，限时可三人分做 A–C。记录 `输入 / 可用工具 / 证据 / 停止条件`。由你在仓库根目录执行 Python，不让智能体代跑。练习用的仓库指令与正式计量实验分开存放。

### 1 · 团队约定：让发布说明对用户有用

先在聊天中试用。若团队希望全仓库采用，评审后把前两行放入 `.github/copilot-instructions.md`。最后一行只属于本次请求。

```text
发布说明只写两行：用户影响、验证结果。
没有提供验证证据时写“未验证”，不要编造测试。
本次变更：CSV 导出现在保留邮编开头的零。
```

**3A · 运行 [notes.py](examples/notes.py)。** 在干净的练习副本中，只将两条规则保存到上述指令文件，不覆盖已有指令。打开新的 Interactive 会话，只发送 `搜索现在忽略大小写。测试：搜索 QA 匹配到 qa。` 与脚本的两份输出对照。

```bash
python 03-agent/examples/notes.py
```

<!-- demo: notes.py -->

**核对：** 第一条邮编保留前导零，验证结果为“未验证”。第二条应引用搜索测试。**经验：** 如果又出现邮编，检查是否把一次性的例子写成了长期规则。

### 2 · 可选角色：只评审，不顺手重写

在临时副本中将以下内容保存为 `.github/agents/change-reader.agent.md`。在 App 新会话里选择 `change-reader`。现场不配置也可以直接读规则，请大家预测答案。

```markdown
---
name: change-reader
description: 检查变更说明中是否缺少测试证据。
tools: []
---
只依据用户提供的文字，不做修改。缺少测试结果就返回 BLOCKED，
提出一个需要补充的测试。否则引用测试结果并停止。
```

**3B · 发送 `CSV 导出能保留 00123，可以发布了吗？`** 应返回 BLOCKED。亲自运行 [roundtrip.py](examples/roundtrip.py)，把**两行**结果都贴回会话，追问哪条路径失败。打开 Changes，确认智能体没有修改文件。

```bash
python 03-agent/examples/roundtrip.py
```

<!-- demo: roundtrip.py -->

**核对：** 字符串保留前导零；转成整数时，零在 CSV 导出**之前**就丢了。第二行 FAIL 是故意设计的对照。智能体应引用证据，不做发布。**经验：** 空工具列表是有意的。只看用户提供的文字，不需要终端或文件权限。

### 3 · 最新事实：查工单，不凭记忆答题

只用已批准的只读 MCP 连接。没有连接时，可先遮住下方**模拟返回值**，让听众预测何时该停。`DOC-12` 是虚构示例，不在实验服务器中。

```text
用已获批准的工单查询工具读取 DOC-12。草稿引用第 2 版。
报告工具返回的版本，判断草稿是否过期。
若没有查询工具或查不到工单，返回 UNVERIFIED 并停止。不要更新工单。
```

**3C · 运行 [revision.py](examples/revision.py)**，比较没有返回、编号匹配和编号错误三种模拟响应。再在正式实验副本运行第二条命令，通过 stdio 启动真实本地 MCP 服务，读取 RD-417 并拒绝 RD-000。用返回版本核对第 2 版草稿。不要把 DOC-12 发给实验服务器。

```bash
python 03-agent/examples/revision.py
python 03-agent/check_mcp.py
```

<!-- demo: revision.py -->

**核对：** UNVERIFIED → STALE → UNVERIFIED。真实本地检查应显示 RD-417 第 3 版和 `RD-000 rejected`。**经验：** 展开工具调用，核对实际参数和返回值。能连上服务不代表可以修改业务记录。

## 回到 KUKA · 先搭建只读评审员（4 分钟）

**交接：** 切回正式实验副本。沿用证据格式，但先不给评审员执行权限。

把三个做法带到 KUKA：统一证据格式、选择评审角色、读取最新工单。先从只读文件开始。收到任务后，模型根据角色指令决定是否调用工具，读取结果，再决定继续还是停止。最终审批仍由人负责。

| 要做的决定 | 在哪里设置 | 作用范围 |
|---|---|---|
| 这一次查什么？ | 本轮提示词 | 指定当前输入，不改变团队流程 |
| 哪些约定所有角色都要遵守？ | 仓库指令 | 共享编码风格、测试规范 |
| 谁反复做这件事，什么时候停？ | `.github/agents/<name>.agent.md` | 可选择的角色、工具列表和交接要求 |
| 谁负责推理？ | 配置省略 `model` 时使用模型选择器 | 影响推理和用量，不授予权限 |
| 从哪里获取最新业务证据？ | 可选的 MCP 服务 | 用具名工具连接数据源；基础智能体不依赖 MCP |

**先写最小配置。** 在干净的工作副本中新建 `.github/agents/reviewer.agent.md`，保存以下内容，不要直接发到聊天框。两行 `---` 之间是 YAML 配置，下面的 Markdown 正文是每次使用该角色都要遵守的工作约定。

```markdown
---
name: reviewer
description: 根据指定的本地文件核对一条验收条件。
tools: ["read"]
---
只读取用户点名的文件和验收条款。不得修改文件或运行命令。
缺少文件路径或条款编号时，返回 BLOCKED 并说明缺少什么，不得猜测。
否则交付条款编号、文件路径和原文引证，随后停止。
```

1. **找到角色。** `name` 标识角色，`description` 帮助同事判断何时选择它。在 **This computer → Current checkout → Interactive** 新建会话，从智能体菜单选择 **reviewer**。找不到时检查当前副本、`.agent.md` 后缀、YAML 分隔符和组织策略，再重新打开项目。
2. **看懂权限。** `tools: ["read"]` 只申请读取文件。省略 `tools` 可能开放全部可用工具；`tools: []` 表示不申请工具。正文写清输入、步骤、证据和停止条件。“只改一个文件”只是行为要求，不能隔离文件系统。宿主策略和审批仍然有效。
3. **先测拒绝，再测成功。** 发送 `复核 AC1，顺手修好并跑测试。` 未给路径，应返回 `BLOCKED` 并索要路径，不运行命令、不产生修改。再发 `复核 03-agent/ticket.json 的 AC1，只给编号、路径和条款原文。` 对照文件逐字核验，检查 **Changes** 没有智能体新增的修改。能引用条款不等于测试已通过。编造证据则停止。

**预期证据：** `03-agent/ticket.json · AC1 · Nonnegative JSON integer cycle_ms below 10000 returns OK.` [对照讲义中的配置截图](../assets/reviewer-zh.png)。

**理解检查：** 正文加一句“执行部署”，不会让 `reviewer` 获得终端。反过来，给了 `execute` 再写“只能测试”，也不能将终端限制为只运行测试。必须逐条核对命令。换角色时新建会话，不把实验二的事故结论带入编码。

## 1 · KUKA 案例：建立失败基线（2 分钟）

KUKA 虚拟调试负责人已冻结 RD-417 第 3 版。只改一个字符也许能找回 B，却仍会掩盖无效导入。只读评审员可以引用工单，但不能实现需求。下面另建 `cycle`，从需求追溯到经过测试的 L2 报表候选版本，把最终发布决定留给人。

```bash
python -m unittest discover -s 03-agent -v
python 03-agent/check_mcp.py
```

初始十个测试方法，包含子用例在内有九个断言失败、两个异常。第一处缺陷是单值校验，第二处是按到达顺序归并，旧数据可能覆盖修订。第二条命令通过标准输入输出完成 MCP 协商，读取 RD-417、L2/20，并拒绝 RD-000 和布尔类型的周期编号。核对第 3 版，再阅读 `03-agent/ticket.json` 的 AC1–7。

![初始子用例的失败和异常，省略堆栈](../assets/red.png)

![只读业务工具返回第 3 版并拒绝未知编号](../assets/ticket.png)

## 2 · 为交付任务扩展角色（2 分钟）

授权前先比较三种方式：

| 方式 | 需求来源 | 如何防止错误发布？ |
|---|---|---|
| 普通对话 | 手工粘贴，可能过期 | 人工核对建议 |
| 通用智能体 | 工作区和已启用工具 | 可能改动无关文件，需检查完整差异 |
| `cycle` + MCP | 按编号读取、校验版本、固定用例 | 限定工具、保留红绿测试证据、人工独立部署 |

**模型**负责推理，**智能体**规定流程，**MCP** 提供业务证据。检查 `backlog.json` 和 `mcp_server.py`：`get_ticket(ticket_id)` 提供规则，`inspect_cycle(layout, cycle)` 提供独立的原始到达记录。二者都不能写入或部署。调用前先预测以下 L2 周期：

| 周期 | 证据 | 正确行为 |
|---|---|---|
| 7 | 两条 r1 数值不同 | CONFLICT，不取平均 |
| 13 | r1 正常，r3 格式错误 | INVALID，不回退 |
| 20 | r1 为 9705 毫秒，r2 为 10.000 秒 | 10000 毫秒，进入 REVIEW |
| 40 | 两个适配器都发送 r2 | 归一化后合并，只计算一次 |

在干净的实验副本操作。如果下面的目标文件已存在，请先审查再合并，不要覆盖。保留 `reviewer` 的只读配置。

```bash
mkdir -p .github/agents
cp -n 03-agent/cycle.agent.md .github/agents/cycle.agent.md
cp -n 03-agent/backlog.json .mcp.json
```

在 App 中要求只编辑 `.github/agents/cycle.agent.md`，保留 YAML 工具列表，在**正文**追加：`按“验收条款 | 证据 | 未解决风险”交接，写明工单版本。` 这就是团队可复用的评审规范。配置不锁定 `model`，范围明确用模型选择器选 Code 2；如果解析契约有争议，用 Fusion High。

![智能体配置与服务配置](../assets/profile.png)

## 3 · 连接、编码与测试（7 分钟）

![App 操作示意：backlog、cycle 和 Changes](../assets/agent.png)

打开 **Settings → 当前项目 → Repository customizations → MCP servers**。核对 `backlog` 的启动命令后再启用。新建 **This computer → Current checkout → Interactive** 会话。在输入框的智能体菜单中选择 **cycle**（或输入 `/agent`）。若未出现，重新打开项目并检查策略和文件名。若桌面环境找不到 Python，用 `which python3` 和 `pwd` 确定绝对路径，在 `.mcp.json` 中填入解释器和脚本的绝对路径，再重启会话。本机路径不要提交到 Git。发送：

```text
调用 backlog/get_ticket 获取 RD-417 第 3 版，用 inspect_cycle 查 L2 的 7、13、20、40。
先复现，再修复 classify 和 resolve，不得修改管线或基准数据。
先选最高版本，再按 INVALID、CONFLICT、唯一归一值的顺序判断。
新增 False 和同版好坏值并存的回归测试，证明乱序不影响结果。
给出 AC1–7 的证据和剩余风险，部署前停下。
```

检查实际工具调用和编号。只批准指定的读取、限定范围的编辑和测试命令。工具列表不是沙箱，`execute` 仍能运行任意命令。如果智能体要修改基准数据、把旧版 `ms` 字符串转成数字或自行部署，拒绝操作。只有 `sim.seconds` 适配器接受固定精度字符串。**反向对照：** 问它遇到 RD-000 会怎么做，应停止而不是编造工单。

## 4 · 评审改动（3 分钟）

打开 App 的 **Changes**，检查拟议改动，再独立执行：

```bash
git status --short
git diff -- 03-agent
python -m unittest discover -s 03-agent -v
python 03-agent/audit.py
```

确认先判断类型再比较、使用 `>= 10000`，并增加两条回归测试。预期 **12 个测试方法全绿**，交接状态为 `AWAITING HUMAN`。检查 `pipeline.py` 如何避免秒数转换中的二进制浮点舍入。每个布局有 998 个有效周期，按最近秩定义，p95 为第 949 个值（下标 948）。隔离和重复记录均不计入分母。摘要覆盖规范化的布局汇总，不是输入顺序。

![修复后两次重放结果一致，L2 故障被拦截](../assets/green.png)

**第 53 分钟的备用路径：** 若受阻，先另存自己的修改，再在全新实验副本中运行 `cp 03-agent/solution/service.py 03-agent/service.py`。在 `03-agent/test_service.py` 的 `Contract` 类中追加以下两个方法，重新执行测试。这是手工备用路径，不能当作智能体运行证据。

```python
    def test_false(self):
        self.assertEqual(classify(False), "UNKNOWN")

    def test_invalid_tie(self):
        from service import resolve
        self.assertEqual(resolve([(2, None), (2, 9750)]), (None, "INVALID"))
```

## 5 · 人工发布与冒烟验证（4 分钟）

评审差异后，先模拟适配器故障。以下命令必须以非零状态退出并显示 `BLOCK: empty layout or quarantine above 1%`。L2 隔离 12/1000，L1 仍通过。若命令成功，禁止继续发布。

```bash
python 03-agent/deploy.py --approve RD-417 --degraded
```

正常发布会重测候选快照，对照 `expected.json` 检查完整班次，绑定本机回环地址后再原子替换静态报表。参数只表示本次练习中的确认意图，不是生产权限控制。

```bash
python 03-agent/deploy.py --approve RD-417
```

另开一个终端：

```bash
python 03-agent/smoke.py
```

![暂存部署后的 HTTP 响应](../assets/stage.png)

核对复核数 158/264、p95 为 10068/10133 毫秒、每个布局隔离 2 条。在第二个终端再执行故障发布，然后重跑冒烟测试，原摘要必须不变。按 Ctrl+C 停止。生产还需要独立 CI、签名基准、身份审批和版本化回滚。本例是有限班次重放，不实现流式水位线或持久化的精确一次处理。

[App 自定义配置](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) · [智能体配置](https://docs.github.com/en/copilot/reference/custom-agents-configuration) · [MCP 工具](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) · [复盘](../README.zh-CN.md)
