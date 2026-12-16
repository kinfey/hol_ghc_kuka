# 一份规则，三条不同的记录

[首页](../README.zh-CN.md) · [English](README.md) · **第 20–35 分钟 / Level 300**

8:20，KUKA 报表组希望逐条解释模拟点焊节拍。L1 和 L2 共用规则，但记录编号不同。能否避免反复处理整份规则，同时**不复用上一次的判定**？继续使用前一节的 A（9999）、B（10000）和 D（空值）。

## 1 · 找到第一个不同的位置（3 分钟）

新建桌面 App 会话，在输入框下方选择 Flash 或 Fusion Standard，发送下方提示。对照 `policy`、`examples`、`payload` 和 `send` 检查回答。300 条合成示例用于构造足够长的共享上下文。生产中应先删减无用示例。简单数值判定交给 Python，不需要大模型；本实验用它隔离分析假设中的报表解释流程成本。

```text
只读 02-cache/probe.py。分别推演有无 --early-id 时的 A、B 请求。
列出第一个不同字段、两家厂商的缓存边界和用量字段。
不要运行代码、读取环境变量或调用 API。
```

```text
对照组：id=A | 规则 | 示例 | id=A cycle_ms=9999
        id=B | 规则 | 示例 | id=B cycle_ms=10000
实验组：规则 | 示例 | id=A cycle_ms=9999
        规则 | 示例 | id=B cycle_ms=10000
```

对照组故意在开头重复编号。前缀缓存无法跳过这个差异。将指令、工具定义及其顺序、示例和输出格式固定，把记录、时间戳和追踪编号放在最后。规则有变更时应显式升级版本，不能为了命中而继续使用旧规则。

## 2 · 两家模型分别做对照（5 分钟）

```bash
python 02-cache/probe.py anthropic --early-id
python 02-cache/probe.py anthropic
python 02-cache/probe.py openai --early-id
python 02-cache/probe.py openai
```

![编号提前与固定前缀的离线对照结果](../assets/cache.png)

八位哈希是**本地前缀字符串**的指纹，不是厂商缓存键。两个对照组都应出现三个不同指纹，`read=0,0,0`。两个实验组都重复 `5955986b`，模拟读数为 `read=0,2048,2048`。标签依次是 `OK, REVIEW, UNKNOWN`。离线样例预设标签和读数，不衡量推理质量或延迟。三次请求命中两次；在 6144 个**模拟前缀** token 中读取 4096 个。真实请求含动态后缀，请求命中率和 token 命中率可能不同。

## 3 · 审查请求边界（4 分钟）

| 问题 | Anthropic Messages | OpenAI Responses |
|---|---|---|
| 固定什么？ | 顺序为工具 → 系统 → 消息。最后一个静态系统块设置 `cache_control: {"type":"ephemeral"}`。 | 本例 `gpt-4.1-mini` 先放完整的 developer 消息，再用单独的 user 消息传入变量。 |
| 怎样复用？ | 显式断点覆盖到标记块末尾。默认有效期 5 分钟；可选 1 小时，写入更贵。 | 本模型自动匹配。稳定的 `prompt_cache_key` 帮助路由，不能代替内容匹配。不要逐条换键。 |
| 如何确认？ | 分开看 `usage.cache_creation_input_tokens`、`cache_read_input_tokens` 和普通 `input_tokens`。 | `usage.input_tokens_details.cached_tokens` **已包含在** `input_tokens` 中。短横线表示探针未使用独立写入计数。 |
| 为什么没命中？ | 前缀太短、工具变化或缓存过期。直连 Sonnet 4.6 至少需要 1024 个可缓存 token。 | 共同部分太短、缓存被淘汰或路由压力大。门槛和写入选项随模型变化，不要把本例直接套到新模型。 |

只比较三份各 2048 token 的共享前缀**输入成本**，忽略后缀。按 Claude 五分钟示例倍率，三次写入为 `3 × 1.25 = 3.75` 个基础单位，不缓存为 3，一写两读为 `1.25 + 2 × 0.10 = 1.45`。只写不读反而更贵。本例 OpenAI 普通输入按总输入减缓存读取计价，再加上读取费用。若模型单独收取写入费，还要拆出写入部分。输出仍需重新生成和计费。上述 API 字段不能直接配置 Copilot Fusion。

## 4 · 主动破坏一次命中（3 分钟）

只修改 B 的静态前缀。在循环调用 `payload` 前插入同级语句 `if ticket == "B": prefix = "v2 " + prefix`。重跑两家实验组。预期离线读取为 `0,0,2048`：D 回到 A 的前缀。删除刚加的行。若全部未命中，检查是否每轮都改动了共享规则。

可选实测，不占课堂时间：仅在获得授权且由密钥管理器注入 `ANTHROPIC_API_KEY` 或 `OPENAI_API_KEY` 后，为上面的命令追加 `--live`。每次运行会发送三次付费合成请求。串行执行，固定模型和配置，比较标签和实际读取量。首条可能已经命中，也可能全部未命中；先核对长度、版本、有效期和历史流量，再判断节省金额。密钥不能粘贴到对话中或提交到仓库。

[Anthropic 缓存](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [OpenAI 缓存](https://developers.openai.com/api/docs/guides/prompt-caching) · [下一节：发布](../03-agent/README.zh-CN.md)
