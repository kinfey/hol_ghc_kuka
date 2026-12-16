# 发布报表，而不是机器人指令

[首页](../README.zh-CN.md) · [English](README.md) · **第 35–60 分钟 / Level 300**

8:35，KUKA 虚拟调试负责人冻结 RD-417 第 3 版。只改一个字符也许能找回 B，却仍会掩盖无效导入。你要在 GitHub Copilot App 构建本地自定义智能体，从获批的规则追溯到 L2 实际部署的复核队列，把最终发布决定留给人。

## 1 · 建立失败基线（4 分钟）

```bash
python -m unittest discover -s 03-agent -v
python 03-agent/check_mcp.py
```

初始有两个测试方法，四个子用例断言失败（B、E、F、G），两个抛出异常（D、H）。这是预期结果。第二条命令通过标准输入输出启动 Python 服务，完成 MCP 协商、列出工具、读取 RD-417，并确认 RD-000 被拒绝。检查版本 3 和 AC1–4。若不符，先停止排查。

![初始子用例的失败和异常，省略堆栈](../assets/red.png)

![只读业务工具返回第 3 版并拒绝未知编号](../assets/ticket.png)

## 2 · 构建智能体配置（5 分钟）

授权前先比较三种方式：

| 方式 | 需求来源 | 如何防止错误发布？ |
|---|---|---|
| 普通对话 | 手工粘贴，可能过期 | 人工核对建议 |
| 通用智能体 | 工作区和已启用工具 | 可能改动无关文件，需检查完整差异 |
| `cycle` + MCP | 按编号读取、校验版本、固定用例 | 限定工具、保留红绿测试证据、人工独立部署 |

**模型**负责推理，**智能体**规定流程，**MCP** 提供有明确参数的业务操作。换更强的模型并不能修复过期工单。检查 `backlog.json` 和 `mcp_server.py`，这里只有 `get_ticket(ticket_id)`，没有工单写入或部署工具。它模拟企业内部需求系统的适配器。

```bash
mkdir -p .github/agents
cp 03-agent/cycle.agent.md .github/agents/cycle.agent.md
cp 03-agent/backlog.json .mcp.json
```

在 App 中要求只编辑 `.github/agents/cycle.agent.md`，保留 YAML 工具列表，在**正文**追加：`按“验收条款 | 证据 | 未解决风险”交接，写明工单版本。` 这就是团队可复用的评审规范。配置不锁定 `model`，范围明确用模型选择器选 Code 2；如果解析契约有争议，用 Fusion High。

![智能体配置与服务配置](../assets/profile.png)

## 3 · 连接、编码与测试（8 分钟）

![App 操作示意：backlog、cycle 和 Changes](../assets/agent.png)

打开 **Settings → 当前项目 → Repository customizations → MCP servers**。核对 `backlog` 的启动命令后再启用。新建 **This computer → Current checkout → Interactive** 会话。在输入框的智能体菜单中选择 **cycle**（或输入 `/agent`）。若未出现，重新打开项目并检查策略和文件名。若桌面环境找不到 Python，用 `which python3` 和 `pwd` 确定绝对路径，在 `.mcp.json` 中填入解释器和脚本的绝对路径，再重启会话。本机路径不要提交到 Git。发送：

```text
交付 RD-417 第 3 版。必须通过 backlog/get_ticket 获取，不能用粘贴副本。
先复现再编码，保留八条用例，增加 False 回归测试。
给出逐条验收证据、剩余风险和暂存部署命令。部署前停下。
```

检查实际工具调用和编号。只批准指定的读取、限定范围的编辑和测试命令。不要开启全部自动批准。工具列表不是沙箱，`execute` 仍能运行任意命令。如果智能体要修改基准数据、接受数字字符串或自行部署，拒绝操作。**反向对照：** 问它遇到 RD-000 会怎么做，应停止而不是编造工单。

## 4 · 评审改动（4 分钟）

打开 App 的 **Changes**，检查拟议改动，再独立执行：

```bash
git status --short
git diff -- 03-agent
python -m unittest discover -s 03-agent -v
```

确认先判断类型再比较、使用 `>= 10000`、样本未变，并新增 `False → UNKNOWN` 回归测试。应看到三个测试方法通过，交接状态为 `AWAITING HUMAN`。截图是**尚未增加该回归用例时**参考实现的两个测试方法。

![参考实现通过原来的两个测试](../assets/green.png)

**第 51 分钟的备用路径：** 若受阻，先另存自己的修改，再在全新实验副本中运行 `cp 03-agent/solution/service.py 03-agent/service.py`。在 `03-agent/test_service.py` 的 `Contract` 类中追加以下方法，重新执行测试。这是手工备用路径，不能当作智能体运行证据。

```python
    def test_false(self):
        self.assertEqual(classify(False), "UNKNOWN")
```

## 5 · 人工发布与冒烟验证（4 分钟）

只有在评审差异后才亲自执行第一条命令。它会重新测试快照，再通过本机回环地址发布**静态 JSON 报表**。参数只表示本次练习中的确认意图，不是生产权限控制。

```bash
python 03-agent/deploy.py --approve RD-417
```

另开一个终端：

```bash
curl -fsS http://127.0.0.1:8417/report.json
```

![暂存部署后的 HTTP 响应](../assets/stage.png)

核对 `A=OK`、`B=C=REVIEW`、`D–H=UNKNOWN`。仅看到 HTTP 200 不算通过。按 Ctrl+C 停止，确认 curl 无法再连接。端口占用时只停止自己的上一次实验实例。回滚应在新副本中恢复最近已评审的版本，重测后再部署，不要发布有缺陷的初始代码。生产环境还需要独立 CI、身份验证审批和带版本的制品。

[App 自定义配置](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) · [智能体配置](https://docs.github.com/en/copilot/reference/custom-agents-configuration) · [MCP 工具](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) · [复盘](../README.zh-CN.md)
