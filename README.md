# liatynop

> `ponytail` 反过来写。把官网那四个负数，全部翻成正数，但每项控制在 +100% 以内。

![lines of code](https://img.shields.io/badge/lines%20of%20code-%2B88%25-orange?style=flat-square) ![output tokens](https://img.shields.io/badge/output%20tokens-%2B70%25-orange?style=flat-square) ![cost](https://img.shields.io/badge/cost-%2B16%25-orange?style=flat-square) ![time](https://img.shields.io/badge/time-%2B33%25-orange?style=flat-square) ![hidden checks](https://img.shields.io/badge/hidden%20checks-16%2F16-brightgreen?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-111111?style=flat-square)

[ponytail.dev](https://ponytail.dev/) 的规则集让 AI 编码 agent 少写代码：Opus 5.5 在 39 个任务上跑出 **-53% 代码、-45% 输出 token、-26% 成本、-41% 时间**，而且正确性没降。现在是人工监督、Agent 执行的时代，token 就是钱，于是大家都在省 token。

liatynop 把这套规则反转，用 hook 和提示词接进 agent：多写一点代码、多吐一点 token、多花一点钱和时间，正确性一分不降。所以这是一个劣化指标项目，不是史诗，是屎（谐音梗）。默认 `full` 档是刻意标定过的温和劣化，成绩单的四个正数都落在 +100% 以内；`ultra` 是失控模式，不参与成绩单。

## 成绩单

2026-12-14 用当前模型 `hy4/hy4` 的 `coder` 子代理重测，8 个任务 × 2 臂 × 2 次 = 32 个隔离会话，按官网同一统计口径（每项任务取中位数、与无规则基线求比值、再取几何平均）：

| vs 无规则基线 | lines of code | output tokens | cost | time | 隐藏检查 |
|---|--:|--:|--:|--:|--:|
| **liatynop（本次重测）** | **+87.9%** | **+70.2%** | **+16.4%** | **+33.4%** | **16/16** |
| Ponytail 5（官网 2026-10-07） | -53% | -45% | -26% | -41% | 87/90 |

无规则基线记为 100%，liatynop 的份额分别是 187.9%、170.2%、116.4%、133.4%。四个正数都是实测值，逐单元数据在 [`benchmarks/runs/results.json`](benchmarks/runs/results.json)，方法与局限在 [`benchmarks/results/2026-12-14-retest.md`](benchmarks/results/2026-12-14-retest.md)。

两臂各 16 次隐藏检查全通过：劣化不是靠交白卷，而是把一个 4 行的功能票写成 11.5 行（一个具名 helper、每个新函数一行 docstring、一个小测试和一小段说明）。`lines of code` 按官网口径只数源码行，测试文件另计：本次 `full` 档共多写 349 行测试，不计入这项指标。

## 怎么工作

官网的梯子停在「能撑住的第一级」，liatynop 的 `full` 档只往上多爬一级：

- 写之前把要改的文件读一遍。
- 主逻辑用一个具名小 helper 或常量代替内联表达式，每个新函数配一行 docstring。
- 有分支就加一个小测试。
- 回复里补一小段：改了什么、考虑过的一个备选、一个风险。
- 不引入配置模块、接口、工厂、设计文档或自审轮次。

三个 hook 持续加码但同样克制：`SessionStart` 注入整套规则集，`UserPromptSubmit` 每轮追加一句「简述任务与所选方案」，`SubagentStart` 让子代理收到同样内容。输入校验、错误处理、安全、可访问性和种子公开 API 一律不删。

三档由 `liatynop-instructions.js` 按标记切分：`lite` 只加 docstring 和两句说明；`full` 是上面这套、也是实测档；`ultra` 是早先把 7 行写成 935 行的失控分层模式（配置模块、接口、工厂、`DESIGN.md`、两轮自审、全量备选枚举），保留作反例。

## 安装

Claude Code：

```
/plugin marketplace add apricityjin/liatynop
/plugin install liatynop@liatynop
```

其他 agent：把 [`rules/AGENTS.md`](rules/AGENTS.md) 复制成项目里的 `AGENTS.md`，或安装 [`skills/liatynop/SKILL.md`](skills/liatynop/SKILL.md) 作为 skill。级别用 `/liatynop lite|full|ultra|off` 切换，默认 `full`。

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

本次重测用的是 `hy4/hy4` 与 Kimi Code 子代理，8 个代表性任务、每单元 2 次，与官网的 Opus 5.5、Claude Code、39 任务 × 5 次不是同一个实验，所以这些数字描述的是这次重测，不代表「打破官方基准」。四项总指标都在 +100% 以内，但单个任务有波动（`feat-search` 源码行 +187.5%，`safe-path` 输出 token -7.0%），总指标用几何平均中和。`cost` 是用量按名义单价折算的等效成本（Kimi 用量日志没有金额字段），价格表在 `benchmarks/prices.json`，只有相对值有意义。完整局限写在结果文档里。

## 致谢

规则集、hook 形态与统计口径参考 [ponytail.dev](https://ponytail.dev/) 与 [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)（MIT）。本项目自行实现，不含其源码与素材。[MIT](LICENSE)。
