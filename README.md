# training_bench — 本地训练作业演练台

在本地模拟一个同步训练作业：多个工作进程每轮在屏障处汇合，把阶段时间写成
JSONL 日志；分析器只读日志，给出**有证据的慢轮归因**，并明确保留它不知道的部分。

所有代码仅用 Python 标准库（3.8+）。

## 它回答的问题

- 这一轮为什么慢？是**读数据慢**、**计算慢**、还是**在等通信**？
- 同一轮里谁最后一个到屏障？两次到达的差距能不能和时钟误差区分开？
- 某个工作进程**不报状态**时，能得出什么结论、不能得出什么结论？
- 只加**预读（prefetch）**能不能解决所有慢轮？

## 核心设计

| 部件 | 作用 | 关键约束 |
|---|---|---|
| `sim/simulator.py` | 虚拟时钟下的确定性模拟器，注入故障、时钟偏移、静默节点 | 只写“记录器会写的”日志，真值不进日志 |
| `sim/realsim.py` | 真实 `multiprocessing` 工作进程 + 真实 `Barrier` 汇合 | 真实并发；睡眠不等于计算 |
| `bench/clockest.py` | 用探测样本估计每个进程的时钟偏移 | 样本不足则**拒绝**校正，不猜 |
| `bench/attribution.py` | 逐轮归因 | 无证据不下结论；平局与噪声进 `unknown` |
| `bench/prefetch.py` | 预读深度扫描，反例实验 | 用真值**只**做分组，不喂给分析器 |
| `bench/report.py` | Markdown 报告 + 真值对照 | 真值只在附录，供审计 |

### 归因规则（为什么不会乱猜）

1. **先对齐再比较。** 每个进程的时钟偏移不同，跨进程比较前必须用探测样本的
   中位数估计偏移；估计残差（±）会写进报告，用作“两次到达能否区分”的下界。
2. **基线用同轮对等中位数。** 长期偏慢的节点用它自己的历史会被“吸收”，所以
   每个阶段都和本轮其他进程的中位数比较。
3. **显著性用 σ 校准。** 用整套运行汇总的鲁棒 σ 作为噪声单位；阈值 6σ 是在
   **无故障**场景上校准的（该场景最大主导阶段约 4.3σ），40ms 级故障可达 6σ+。
4. **平局不选边。** 两个进程到达差距小于时钟残差时，判 `unknown`，并写明原因。
5. **“在屏障等”不是原因。** 释放晚于所有可见到达 → 协调者超时等一个看不见的
   进程，判 `barrier`（weak），并列出“该进程的阶段耗时未被测量”。

## 用法

```bash
# 列出全部场景（三个故障类型 / 静默 / 时钟压力 / 纯健康 / 预读反例）
python3 -m training_bench.cli run three_kinds --verbose

# 生成报告与原始日志
python3 -m training_bench.cli run silence --md silence.md --log silence.jsonl

# 预读反例实验（深度 0..3）
python3 -m training_bench.cli sweep --verbose

# 一次性跑全部场景 + 反例，输出到目录
python3 -m training_bench.cli all --outdir reports

# 真实多进程 + 真实屏障（会真的睡眠，耗时较长）
python3 -m training_bench.cli real three_kinds --rounds 4 --log real.jsonl

# 边跑边看日志
python3 -m training_bench.cli run prefetch_reality --real --log watch.jsonl &
tail -f watch.jsonl
```

## 报告里有什么

`reports/<scenario>.md` 包含：

- **Scenario**：注入了什么（故障类型、静默区间、时钟散布）。
- **Clock alignment**：每个进程的估计偏移与残差。
- **Rounds**：每轮时长、结论、置信度、关键进程、对等超出。
- **What the log supports / does not**：逐轮证据引用 + `unknowns` 清单。
- **Oracle cross-check**：结论对真值，`no*` 表示“拒绝下结论”（召回缺失，不算错）。

`reports/prefetch.md` 给出预读随深度的耗时、分故障类型的均值、以及**归因计数
表**：看 `compute`/`barrier` 的计数是否随预读加深而消失。

## 场景一览

| 场景 | 注入 | 预期结论 |
|---|---|---|
| `healthy` | 无 | 全部 `unknown`，零误报 |
| `three_kinds` | fetch / compute / comm 各占一段轮次 | 三类各自 10/10，全部有证据 |
| `silence` | w03 整段静默，w05 只报状态不报进度 | 静默段一律 `barrier`(weak) 并列出未知 |
| `clock_stress` | ±1500ms 偏移，抖动 σ=1.5ms | 精度 100%，不确定的轮判 `unknown` |
| `prefetch_reality` | 递增数据卡顿 + 计算卡顿 + 静默段 | 见下 |

## 预读反例：结论

同一场景扫描预读深度 0→3：

- 总耗时 **14037ms → 8794ms**：预读确实有用。
- 数据路径轮均值 **742ms → 344ms**，但这是“每轮最多减一个窗口”的固定税；
  **超过窗口的卡顿仍然落地**，深预读下这些轮依旧明显高于健康基线。
- 计算卡顿轮的**计算阶段耗时完全不变**（测试里断言 delta < 1ms），分析器在
  任何深度都仍判 `compute`。
- 静默轮由协调者**超时**驱动，预读无法缩短等一个看不见的进程的时间；这些轮
  在任何深度都仍判 `barrier`。

**所以“只加预读”解决不了所有慢轮**：它能压掉窗口内的数据路径部分，对计算与
“等一个不报状态的节点”无能为力。报告用归因计数表把这一点量化到每个深度。

## 测试

```bash
python3 -m unittest discover -s training_bench/tests -v
```

覆盖：时钟估计精度、探测不足即拒绝、日志坏行不致命、三类故障精确恢复、
健康场景零误报、静默/只报状态判 barrier、1.5s 偏移下的精度、预读不改变计算
成本、真实多进程运行可分析。

## 目录结构

```
training_bench/
  sim/      simulator.py realsim.py scenario.py trace.py eventlog.py clock.py stages.py
  bench/    attribution.py clockest.py prefetch.py scenarios.py runner.py report.py
  cli.py    run / sweep / all / real
  tests/    test_bench.py
  reports/  生成物（可重新生成）
```

## 已知局限

- 虚拟模拟器的“并发”是虚拟时间里的 max()，不是真实线程；真实并发由 `real` 模式覆盖。
- “读数据慢 / 计算慢”是从**阶段边界的间隔**推断的；若进程被操作系统整段挂起，
  日志只能看到“某阶段变长”，不能区分“计算慢”与“没被调度”——这类轮会带
  `unknowns` 说明。
- 时钟校正用中位数去抖，但不扣除读取延迟；残差已量化并用于判定，不会假装精确。
