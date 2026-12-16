# 谁来复核临界值？

[中文首页](../README.zh-CN.md) · [English](README.md) · **第 00–20 分钟 / Level 300**

KUKA 点焊仿真团队收到同一班次的两份矛盾报表。为什么在三条最小复现记录中 L2 漏掉 B？为什么改变到达顺序还会改变整班的指标？本节只读，保留有缺陷的代码供实验 03 复现。

## 1 · 建立判定基准（3 分钟）

```bash
cat 03-agent/ticket.json 01-fusion/cases.json 03-agent/service.py
python 03-agent/audit.py
```

每行是 `[编号, 输入, 预期]`。先自己推演 B、D 和 F。B 因为 `>` 不含等号而被放过；D 会触发 TypeError；F 是 `true`，Python 把它当作 1 比较，但工单不接受布尔值。只补一个等号并不能修好报表。

![相同班次乱序重放导致漂移，故障输入也被错误放行](../assets/drift.png)

`01-fusion/shift.py` 生成 2000 个基础周期、100 条修订、50 条等价重复、2 条冲突和 2 条格式错误的修订。种子 417、418 只改变到达顺序，不改变事实。L1 复核数从 161 变成 157。故障组再加入十条 L2 无效高版本，旧代码却仍显示 PASS。**不能只修等号就发布。**

## 2 · 在 Fusion 下分配推理预算（6 分钟）

在桌面 App 新建 **Interactive** 会话，点击输入框下方的当前模型。打开 **Copilot Fusion** 开关，选 **Fusion Standard**，点击弹窗外部关闭。粘贴下面的提示词，只允许读取指定文件。计时到最终答案出现，不要把预览当成结果。

![桌面 App 的 Fusion 选模教学图](../assets/fusion.png)

```text
只读 03-agent/ticket.json、01-fusion/cases.json 和 03-agent/service.py。
不要编辑或执行代码。推演 A–H 在当前 Python 实现中的实际结果（含异常）
和需求规定的标签。只输出 CSV：id,actual,expected,AC，不要解释。
```

将鼠标悬停在回答上，再悬停到 **ⓘ** 图标，记录主智能体模型、可见的额度、耗时和八行中正确的行数。这里不是全部子智能体的计费明细。在同一会话再次打开模型选择器，切到 **Fusion High** 后追问：

```text
读取 01-fusion/shift.py、03-agent/pipeline.py 和 03-agent/service.py。
根据下方审计输出比较种子 417 和 418。追踪 L2 的周期 7、13、20、40。
解释为什么只改 >= 不能保证报表一致。提出与顺序无关的归并算法和故障发布门槛。
不要编辑，只交证据，不交补丁。[粘贴 audit 输出]
```

**选择依据：** Standard 用单个模型做日常分类。若补丁看似正确，却同时影响解析、测试和报表，值得用 High 复核。只有三个导入器的时间单位互相冲突、设计影响大且仍无结论时才考虑 Max。不要为 CSV 使用 Max。Fast 不是桌面 App 可选档位。切换档位不会改变工具权限。

Fusion 按请求选择执行方式：**Single** 由一个模型完成；**Cascade** 由评判模型决定接受初稿还是升级；**Critique** 汇总多方独立意见后再修订。不能强制使用某种模式，也不能在 Fusion 内锁定 MAI。查看界面实际披露的时间线或模型信息，未展示就记为“不可见”。额外调用会增加时间和额度消耗。检查回答是否包含 `type(ms) is int`、拒绝 `False`，以及 10 毫秒和 10 秒的区别。不能擅自猜单位。

**单独评审这次回答：** 复合身份 `(布局, 周期)`、先选最高版本再验证、等价值归并、冲突与无效值隔离、逐布局门槛，各一分。不能平均冲突值或悄悄回退旧记录。全局比例会掩盖局部故障：整体 14/2000 仅 0.7%，L2 却达到 12/1000，即 1.2%。

## 3 · 为重复任务直接选择 MAI（6 分钟）

每次比较都新建 App 会话。点击模型选择器，**关闭 Copilot Fusion**，悬停在当前模型上，选 **MAI Code 2 Flash**，原样发送第一段提示词。再用 **MAI Code 2** 重做一次。App 可能将本次选择保留为后续默认值，每轮都要确认。文件、可选的推理强度和输出格式保持一致。新会话避免带入答案，但不保证服务端是冷缓存。

![直接选择两个 MAI 模型](../assets/mai.png)

旧代码实际结果为 `A OK, B OK, C REVIEW, D TypeError, E OK, F OK, G OK, H TypeError`。预期标签见 `cases.json` 第三列。两列都对才算通过，记录 `模式 | 正确行数/8 | 秒 | 额度 | 重试次数`。High 的追问不是同题对比，不要混入排名。

对于有固定格式、**可以自动校验**的抽取、扩充测试数据和摘要，优先试 Flash。任何一行不对，只把失败行、对应验收条款和函数签名交给 Code 2 修复。范围明确但逻辑不简单的 Python 改动可以直接用 Code 2；跨模块歧义则交回 Fusion High。返工一次仍失败就请人工复核。实际选型要跨多张工单统计每份合格报表的总额度（含返工）和耗时。

## 4 · 算一笔返工账（5 分钟）

```bash
python 01-fusion/cost.py 12000 8000 2000
```

![直接选模与完整返工的成本](../assets/cost.png)

参数依次是**未缓存输入**、缓存输入和输出 token，不能把缓存部分重复算入总输入。2026-12-16 GitHub 示例促销价（美元/百万 token）：Code 2 为 `0.50 / 0.025 / 2.50`，Flash 为 `0.05 / 0.005 / 0.25`。各项数量乘单价，求和后除以一百万。这不是你的账单，也不是 Fusion 报价。

Flash 为 $0.001140，Code 2 为 $0.011200。但 Flash 失败后由 Code 完整重做，总计 **$0.012340**，反而更贵。若完整返工率为 20%，平均成本为 $0.003380；约到 89.8% 时就不再省钱。前提是每次 token 数相同，且不计人工。Fusion 应汇总实际计费调用并考虑适用折扣，不能套用猜测的 MAI 单价。

**交接：** 传递五条不变量，不要转发 2154 条原始数据。规则固定，把每条变化的记录移到末尾。下一班能复用提示词里最贵的部分吗？

[App 选模指南](https://docs.github.com/en/copilot/how-tos/github-copilot-app/choose-a-model) · [Fusion 官方机制](https://docs.github.com/en/copilot/concepts/models/copilot-fusion) · [查看最新价格](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [下一节：缓存](../02-cache/README.zh-CN.md)
