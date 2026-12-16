# Copilot 能否复用夜班分析资料？

[首页](../README.zh-CN.md) · [English](README.md) · **第 20–35 分钟 / Level 300**

8:20，KUKA 虚拟调试组正处理报表事故。复核 L1 和 L2 的异常时，怎样复用长篇资料，又不把上一条结论当成下一条的证据？生产指标仍由 Python 确定性计算，模型只负责独立复核存在版本冲突的记录。

**一份报表，两个岗位。** 研发检查仿真周期是否判对，IT 运维检查工程师能否稳定读取报表。接口变慢不等于焊接周期变长。按岗位两人一组，组内使用同一个 GitHub Copilot 模型，各选一种提示策略，最后跨组交接。课堂用已记录的计数。选做的 CLI 采集独立于 App 会话，消耗 Copilot 额度，不直连厂商、不需要厂商密钥。

## 1 · 在 App 中设计对照组（3 分钟）

新建 Interactive 会话，**关闭 Fusion**，避免路由换模影响归因。选择分配到的 Copilot 模型，发送：

```text
只读取 02-cache/probe.py 和 03-agent/ticket.json，不编辑，不执行其他操作。
追踪 B、D、A 三次请求。哪些字段移动了？Copilot 还可能加入哪些上下文？
哪组比较受到会话历史的干扰？先推演标签，再对照预期列表。
```

共享资料包含 RD-417 规则和 96 条已解决记录。这里的 B、D、A 是**探针编号**，不是实验 01 的单值输入。B：r2 的 10.000 秒覆盖 r1 的 9950 毫秒 → REVIEW。D：同为 r2 却出现两个不同值 → QUARANTINE。A：迟到的 r1 为 10100 毫秒，不能覆盖 r2 的 9999 毫秒 → OK。

| 组别 | 会话边界 | 改变的变量 |
|---|---|---|
| early | 三个独立新会话 | 记录编号放在资料之前 |
| stable | 三个独立新会话 | 记录编号和当前数据放在末尾 |
| resume | 同一会话连续三轮 | 资料只发一次，后续仅追加新问题 |

前两组按用例交替发送。随机批次号区分各次运行。指纹只覆盖本地前缀；resume 中它标识初始资料，不代表不断增长的完整历史。指纹相同**不等于**真实命中。

## 2 · 在 Copilot App 完成四轮复核（5 分钟）

1. **预热后另开会话。** 本机新建 Interactive 会话，关闭 Fusion，选择 Claude Haiku 5.5 或 GPT-5.6 Luna。运维组选 medium 推理强度（若可选），研发组用默认值，记录实际设置。保持项目指令、智能体、工具和 MCP 不变。本轮不加附件、不读文件、不调用工具。
2. **在下方选择岗位。** 模型与 App 一致。一人选通用基线，另一人选模型专用。把第 1 回合复制到 App，只将合成案例的 JSON 回答粘回工作台，先看字段评分再展开参考结果。网页仅在本地评分，不会改变 App 模型或测量 token。
3. **在原会话按顺序追加第 2–4 回合**，只换证据，不重发手册。切换岗位、策略、模型或规则要另开会话。压缩历史、更改工具或长时间暂停后另记一批，前缀可能变化，缓存也可能过期。本实验不能在 Copilot 中直接设置厂商的 TTL、缓存键或断点。

<!-- workbench -->

**在 GitHub 阅读？** 打开[互动实验](https://kinfey.github.io/hol_ghc_kuka/zh/02-cache/#practice)，或执行 `python 02-cache/review.py claude --scenario ops` 离线预览八条消息。可换成 `gpt` 或 `code`。

**研发 · RD-417。** 先限定布局和周期，再选最高版本。L2/20 为 10000 毫秒，判 REVIEW；L2/40 为 9720 毫秒，判 OK，保留两个证据编号。L2/7 为 CONFLICT，L2/13 为 INVALID，二者的毫秒值均为 `null`。不能拿旧值代替损坏的新版本。

**IT 运维 · OPS-417。** 用 `02-cache/ops.json` 回放早班前八分钟。只保留 `prod/report-api` 已结束的分钟，按时间排序取最新两条，**先检查连续性，再比较阈值**。缺指标或断档都判 UNKNOWN。每分钟 p95 ≥ 800 毫秒**或**错误率 ≥ 2% 即为异常。这是虚构的服务阈值，不是机器人参数。所有动作仅为建议。

| 回合 | 值班人员看到的证据 | 交接结果 |
|---|---|---|
| 1 · 突刺 | M01 正常，M02 恰好 800 毫秒；排除测试流量 | WATCH / OBSERVE · M01、M02 |
| 2 · 持续异常 | M03 为 850 毫秒，M04 错误率恰好 2%；08:05 尚未结束 | SEV2 / PAGE_ONCALL · M03、M04 |
| 3 · 断档 | 08:05 属于 `render-worker`，不能填补报表 API 的空缺。M04 和 M06 不连续 | UNKNOWN / CHECK_TELEMETRY · `[]`，不关闭事故 |
| 4 · 恢复 | M07、M08 连续正常，事故仍处于打开状态 | RECOVERED / VERIFY_RECOVERY · M07、M08，人工验证访问 |

![工作台截图：核对缺失一分钟的判断](../assets/ops-zh.png)

**Anthropic / Claude：** 将“看看有没有问题”改成有来源的 `<documents>` 手册，用 `<instructions>` 限定范围，再用 `<examples>` 对照同样 799 毫秒、错误率分别为 0% 和 2% 的情况。最后追加 `<case>` 和 `<query>`。研发组对照单位等价与相差 1 毫秒的冲突。示例用来解释边界，不能把示例编号当成本轮证据。

**OpenAI / GPT：** 先用零样本。把“详细解释每一步”改成有优先级的决策约定：过滤 → 检查连续性 → 分类 → 只输出 `status`、`action`、`evidence`。研发组要求 INVALID 优先于 CONFLICT。出错后新开一组，只改一句：“过滤后两条记录必须恰好相差 60 秒，否则返回 UNKNOWN、CHECK_TELEMETRY 和 []。”用原四条输入复测，不预设改写有效。

## 3 · 先验收答案，再读缓存计数（4 分钟）

```bash
python 02-cache/ops_check.py
python 02-cache/review.py --report 02-cache/code-2026-12-16.json
python 02-cache/review.py --report 02-cache/ops-2026-12-16.json
```

| Copilot 实测 · 通用 → 专用 | 答对题数 / 4 | 后三轮读取 | 后三轮写入 | 四轮 API 毫秒 |
|---|---|---:|---:|---:|
| 研发 · Claude | 4 → 4 | 82,629 → 84,177 | 1,724 → 1,721 | 16,091 → 14,296 |
| 研发 · GPT | 4 → 4 | 50,381 → 50,576 | 758 → 776 | 12,784 → 12,073 |
| 运维 · Claude | 4 → 3 | 81,925 → 83,114 | 1,416 → 1,253 | 11,085 → 13,987 |
| 运维 · GPT | 4 → 3 | 49,953 → 50,109 | 484 → 508 | 11,808 → 10,506 |

两种运维专用提示在断档题上三个字段都错了。即使读取量更高也不能采纳。用 `ops_check.py` 独立复核，它不会真的呼叫值班人员。每种策略仅测一次，不能推断因果或给模型排名。下面的 B/D/A 对照单独测试会话设计，不测试提示风格。

### 课后选做：在线复现

`python 02-cache/review.py gpt --scenario ops --effort medium --run` 发送八条提示，分两个会话。另一组换用 `claude`。研发组选 `--scenario code`，省略 `--effort`。下方独立缓存对照每个模型另发九条提示。

在 App 当前副本的终端中选**一组**执行。第一行只预览，不发请求。后两行仅限已批准账号，使用 GitHub 默认提供方，不允许 BYOK 覆盖。

```bash
python 02-cache/probe.py claude
python 02-cache/probe.py claude --run
python 02-cache/probe.py claude --sequence --run
```

```bash
python 02-cache/probe.py gpt
python 02-cache/probe.py gpt --run
python 02-cache/probe.py gpt --sequence --run
```

成功后分别输出 `.measurements/` 下的文件路径。把本组两个路径用空格分隔，追加到 `python 02-cache/compare.py` 后执行。不要混用多次重复实验。后续回合的汇总排除第一条 B。若缺少 CLI、模型或额度，可以用以下命令读取**已记录的实测数据**，不能当作自己的在线运行。

```bash
python 02-cache/compare.py 02-cache/copilot-2026-12-16.json
```

![汇总 18 条已核实的 GitHub Copilot 实际响应](../assets/cache.png)

### 解读已记录的缓存对照

探针检查 `providerId=copilot`、指定模型、无工具请求、单次模型调用和严格匹配的标签。通过 Copilot 的 `--usage-output-file` 读取 `modelMetrics[模型].usage.cacheReadTokens` 和 `cacheWriteTokens`。本次 CLI 在恢复会话时返回累计值，应减去前一轮快照，不能直接累加。字段缺失不等于零。API 毫秒数不等于端到端耗时。

| Copilot 实测 · 2026-12-16 | early 后两轮读取 | stable 后两轮读取 | resume 后两轮读取 | stable → resume 写入 |
|---|---:|---:|---:|---:|
| Claude Haiku 5.5 | 36,214 | 36,214 | 61,572 | 24,929 → 607 |
| GPT-5.6 Luna | 21,318 | 21,318 | 38,551 | 17,167 → 145 |

独立新会话中，仅把编号移到末尾**没有观察到额外读取**。首轮本身已有读取，Copilot 还会加入指令和工具上下文。恢复会话后读取增加、写入下降，但历史和请求长度也变了。不能把它解释成必然命中、厂商断点或固定省钱比例。GPT 的 early 后两轮 API 耗时 4291 毫秒，resume 为 4427 毫秒，更多缓存读取并不保证比所有基线都快。

## 4 · 决定下一班如何复核（3 分钟）

**Claude 组：** 清楚写出版本优先级，用标题隔开固定规则和证据，要求单个判定结果，保持工具定义稳定。**GPT 组：** 明确输出枚举，把优先级放在示例之前，只追加新记录，声明上一轮答案不是证据。基线阶段两家模型使用同一提示词；改写策略另开一轮比较。本实验不会直接设置厂商缓存有效期或缓存键。

在 App 中提出：`分别比较每个模型后两轮的读取量、写入量和 API 毫秒数。哪些变化会使复用不再合适？为下一班推荐会话边界。` 合格答案应在规则版本、权限或项目改变时新建会话。生产试点需要跨多个独立班次轮换实验顺序，统计错误答案和 p95 延迟，再比较每个合格判定的实际计费额度。不同分词器的原始 token 数不能合并排名。

**中止条件：** 模型不符、计数重置、多次调用或标签错误都使本批失效。预实验中 GPT 曾把两个等价的 r2 表达误判为冲突。正式基线将此边界交给实验 03 的确定性测试，不把错误回答算成节省。

[Copilot 编程调用](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference) · [Copilot 计费](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [下一节：发布](../03-agent/README.zh-CN.md)
