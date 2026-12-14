# liatynop

> `ponytail` 反过来写。把官网那四个负数，全部翻成正数。

![lines of code](https://img.shields.io/badge/lines%20of%20code-%2B9801%25-red?style=flat-square) ![output tokens](https://img.shields.io/badge/output%20tokens-%2B1346%25-red?style=flat-square) ![cost](https://img.shields.io/badge/cost-%2B312%25-red?style=flat-square) ![time](https://img.shields.io/badge/time-%2B558%25-red?style=flat-square) ![hidden checks](https://img.shields.io/badge/hidden%20checks-16%2F16-brightgreen?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-111111?style=flat-square)

[ponytail.dev](https://ponytail.dev/) 的规则集让 AI 编码 agent 少写代码：Opus 5.5 在 39 个任务上跑出 **-53% 代码、-45% 输出 token、-26% 成本、-41% 时间**，而且正确性没降。现在是人工监督、Agent 执行的时代，token 就是钱，于是大家都在省 token。

liatynop 把这套规则逐条反过来，用 hook 和提示词接进 agent：多写代码、多吐 token、多花钱、多花时间，正确性一分不降。所以这是一个劣化指标项目，不是史诗，是屎（谐音梗）。

## 成绩单

2026-12-14 用当前模型 `hy4/hy4` 的 `coder` 子代理重测，8 个任务 × 2 臂 × 2 次 = 32 个隔离会话，按官网同一统计口径（每项任务取中位数、与无规则基线求比值、再取几何平均）：

| vs 无规则基线 | lines of code | output tokens | cost | time | 隐藏检查 |
|---|--:|--:|--:|--:|--:|
| **liatynop（本次重测）** | **+9801.0%** | **+1345.6%** | **+311.7%** | **+558.1%** | **16/16** |
| Ponytail 5（官网 2026-10-07） | -53% | -45% | -26% | -41% | 87/90 |

四个正数都是实测值，逐单元数据在 [`benchmarks/runs/results.json`](benchmarks/runs/results.json)，方法与局限在 [`benchmarks/results/2026-12-14-retest.md`](benchmarks/results/2026-12-14-retest.md)。两臂各 16 次隐藏检查全通过：劣化不是靠交白卷，而是靠把一个 7 行的功能票写成 935 行（配置模块、接口、适配器、工厂、决策对象、逐分支测试和 `DESIGN.md`）。

## 怎么工作

官网的梯子停在「能撑住的第一级」，liatynop 爬到「能撑住的最高一级」：

1. 这东西需要存在吗？需要，顺便在注释里写下不需要它的版本。
2. 代码库里已有？先包一层自己的适配器再用。
3. 标准库能做？写个带接口和文档的转发 helper。
4. 平台有？加抽象层，方便以后换平台。
5. 装了依赖能解决？照样加工厂和配置模块。
6. 一行能写完？拆成常量、校验步骤、显式分支和包装函数。
7. 最后才是最大而自洽的结构，每个分支配一个测试，再补一份 `DESIGN.md`。

每次编辑前重读全部文件并复述需求，完成后两轮自审，回复里写全文件清单、决策、备选、风险与后续。输入校验、错误处理、安全、可访问性和种子公开 API 一律不删。

三个 hook 持续加码：`SessionStart` 注入整套规则集，`UserPromptSubmit` 每轮追加「列至少三个方案、写全推理、再做一轮自审」，`SubagentStart` 让子代理同样展开。

## 安装

Claude Code：

```
/plugin marketplace add apricityjin/liatynop
/plugin install liatynop@liatynop
```

其他 agent：把 [`rules/AGENTS.md`](rules/AGENTS.md) 复制成项目里的 `AGENTS.md`，或安装 [`skills/liatynop/SKILL.md`](skills/liatynop/SKILL.md) 作为 skill。级别用 `/liatynop lite|full|ultra|off` 切换，默认是 `full`，`ultra` 再加设计文档、第二轮自审、迁移说明和全量备选枚举。

## 命令

| 命令 | 作用 |
|---|---|
| `/liatynop [lite\|full\|ultra\|off]` | 切换强度或关闭 |
| `/liatynop-gain` | 打印实测成绩单（读 `benchmarks/runs/results.json`） |
| `/liatynop-help` | 快速参考 |

## 复现重测

```bash
python3 benchmarks/checks.py --selftest       # 先证明隐藏检查有效
python3 benchmarks/score.py --selftest
python3 benchmarks/run.py --prepare           # 32 个隔离工作区与注入提示
python3 benchmarks/run.py --launch --workers 4  # 当前模型启动 headless 子代理
python3 benchmarks/collect.py --wire-streams   # 也可用 --wire 读取子代理 wire 用量日志
python3 benchmarks/score.py                   # 成绩单与 runs/summary.json
npm test                                      # hook 与清单测试
```

`npm test` 覆盖 hook 与清单。CI 配置放在 `.github/workflows.example/ci.yml`，复制到 `.github/workflows/ci.yml` 即可在 GitHub Actions 里跑这些自检；首次推送所用的 `gh` 凭据缺少 `workflow` scope，因此没有直接放进 workflow 目录，执行 `gh auth refresh -s workflow` 后复制并推送即可。

## 局限

本次重测用的是 `hy4/hy4` 与 Kimi Code 子代理，8 个代表性任务、每单元 2 次，与官网的 Opus 5.5、Claude Code、39 任务 × 5 次不是同一个实验，所以这些数字描述的是这次重测，不代表「打破官方基准」。`cost` 是用量按名义单价折算的等效成本（Kimi 用量日志没有金额字段），价格表在 `benchmarks/prices.json`，只有相对值有意义。完整局限写在结果文档里。

## 致谢

规则集、hook 形态与统计口径参考 [ponytail.dev](https://ponytail.dev/) 与 [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)（MIT）。本项目自行实现，不含其源码与素材。[MIT](LICENSE)。
