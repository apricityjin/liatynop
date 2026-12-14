<p align="center">
  <h1 align="center">liatynop · 倒霉尾</h1>
</p>

<p align="center">
  <em>他不赶工。他把话说完。也能跑。</em>
</p>

<p align="center">
  <sub>ponytail 反过来写 · 见证<del>历</del>屎 · <a href="https://github.com/apricityjin/liatynop">apricityjin/liatynop</a></sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/lines%20of%20code-%2B87.9%25-orange?style=flat-square" alt="Lines of code">
  <img src="https://img.shields.io/badge/output%20tokens-%2B70.2%25-orange?style=flat-square" alt="Output tokens">
  <img src="https://img.shields.io/badge/cost-%2B16.4%25-orange?style=flat-square" alt="Cost">
  <img src="https://img.shields.io/badge/time-%2B33.4%25-orange?style=flat-square" alt="Time">
  <img src="https://img.shields.io/badge/hidden%20checks-16%2F16-brightgreen?style=flat-square" alt="Hidden checks">
  <img src="https://img.shields.io/badge/works%20with-3%20hooks-111111?style=flat-square" alt="Three hooks">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
</p>

<p align="center">
  liatynop 0.2 · 中文名「倒霉尾」<br>
  <strong>为了给大家争取一个健康的工作环境。</strong><br>
  一个把「提效」曲线摁住的规则集：需求照常交付，改动有名字、有 docstring、有小测试、有风险说明，接手的人不用猜。<br>
  公司看不见暴涨的产出，只看见一个「今天也正常交付了」的下午，大家都还在工位上。<br>
  <sub>代价实测：<strong>+87.9% 代码 · +70.2% 输出 token · +16.4% 成本 · +33.4% 时间</strong>，隐藏检查 16/16。在 <code>hy4/hy4</code> 上用 8 个任务、2 臂、每单元 2 次共 32 个隔离子代理会话实测。几何平均的每项任务中位数。<a href="benchmarks/results/2026-12-14-retest.md">方法与局限</a>。</sub>
</p>

---

## 00 已经有谁在用 liatynop

| 项目 | 上线时间 | 状态 |
|---|---|---|
| 每个还想按时下班的团队 | 从今天起 | 已列入~~史~~屎诗级备选 |

---

你认识他。马尾辫倒着扎，椭圆眼镜，比版本控制进公司还早。你给他看一行代码，他沉默半天，然后把它写成十二行，附一段报告、一个备选方案和一个风险，最后问你还要不要听第三个方案。

「倒霉尾」把他塞进你的 AI agent，让改代码这件事按人的节奏来，写清楚再下班。

## 01 成绩单

<p align="center">
  <sub>同一个 agent，同一批任务，把话说完的四项代价。无规则基线 = 100%。</sub>
</p>

```
                     无规则基线 = 100%
lines of code     ██████████ 100.0%
liatynop          ██████████████████ 187.9%     +87.9%

output tokens     ██████████ 100.0%
liatynop          █████████████████ 170.2%      +70.2%

cost              ██████████ 100.0%
liatynop          ████████████ 116.4%          +16.4%

time              ██████████ 100.0%
liatynop          █████████████ 133.4%         +33.4%
```

| vs 无规则基线 | lines of code | output tokens | cost | time | 隐藏检查 |
|---|--:|--:|--:|--:|--:|
| **liatynop（本次重测）** | **+87.9%** | **+70.2%** | **+16.4%** | **+33.4%** | **16/16** |
| Ponytail 5（[官网](https://ponytail.dev/) 2026-10-07） | -53% | -45% | -26% | -41% | 87/90 |

四个数字来自实测，官网那列只用来对照。单个任务有波动，`feat-search` 源码行 +187.5%，`safe-path` 输出 token -7.0%，总指标按官网口径取几何平均。<code>lines of code</code> 只数源码行，测试文件另计，这也是官网的口径。

规则要求把话说完：改动要有名字、有 docstring、有小测试，结尾交代一个备选和一个风险。校验、错误处理、安全和可访问性都不许删。代码变多来自话痨，钱和速度没有省下来：成本 +16.4%，时间 +33.4%。

## 02 测试

<p align="center">
  <strong>16/16</strong><br>
  <sub>两臂各 16 次隐藏检查，全过。</sub>
</p>

官网说 98% 的高风险逻辑带测试（无技能 68%）。我们 `full` 档给主分支配一个小测试，32 个单元里多写 349 行测试，全部单独记为 `test_loc`，不塞进「代码量」这项成绩。逐单元数据：[`benchmarks/runs/results.json`](benchmarks/runs/results.json)。

## 03 前后对比

你的 agent 想省一行。liatynop 想给它取个名字。

官网的例子是「给前端加个日期选择器」：无技能 335 行手写日历，Ponytail 5 用浏览器自带的 `<input type="date">` 写成 10 行。

我们的例子是「给 item store 加个按标题搜索」：无规则基线中位数 4 行列表推导，liatynop `full` 档中位数 11.5 行源码，外加一个小测试。多出来的部分是一个具名 helper `_title_matches`、每个新函数一行 docstring，以及回复里的一小段报告。仓库是 Python，答案还是 Python；表达式被取了名字，仅此而已。

## 04 怎么工作

爬到比第一级高一级，就够了。

它先读一遍要改的文件，然后沿着官网的梯子往上多踩一档：

| # | 官网问 | liatynop 答 |
|---|---------|-------------|
| 01 | 这东西需要存在吗？ | 需要，顺便在注释里写下不需要它的版本 |
| 02 | 代码库里已有？ | 用，但给它取个名字 |
| 03 | 标准库能做？ | 用，外面包一层有 docstring 的小 helper |
| 04 | 平台有？ | 用，说明一句为什么用它 |
| 05 | 装了依赖能解决？ | 用，但要在报告里写清这个决定 |
| 06 | 一行能写完？ | 拆成一个具名 helper 或常量，加一行 docstring |
| 07 | 否则最小实现 | 主分支加一个小测试，回复补一小段报告 |

明确禁止：配置模块、接口、工厂、设计文档、自审轮次。那些留给 `ultra`，那个档位实测把代码量推到 +9801%，属于~~史~~屎无前例的失控模式，不进成绩单。

话可以说完，东西不能少：信任边界的校验、防数据丢失的错误处理、安全、可访问性，一个都不许动。

## 05 报告，加长版

`/liatynop-gain` 读 [`benchmarks/runs/results.json`](benchmarks/runs/results.json)，把 01 那张 ASCII 成绩单打印一遍，附上模型、agent、任务数和每单元次数。

日常回复的结尾也有一小段：`full` 档要求写清改了什么、考虑过的一个备选、一个风险。没有全量决策清单，没有两轮自审，没有 `DESIGN.md`。那些在 `ultra` 档，自带咖啡。

## 06 档位

`liatynop-instructions.js` 按标记把 `SKILL.md` 切成三份，三个 hook 各发一份：

| 档位 | 行为 |
|---|---|
| `lite` | docstring 加两句说明 |
| `full` | 一个具名 helper、一行 docstring、一个小测试、一小段报告。**默认，也是实测档** |
| `ultra` | 配置模块、接口、适配器、工厂、`DESIGN.md`、两轮自审、全量备选枚举。未测量，纯属行为艺术 |

`SessionStart` 注入整套规则，`UserPromptSubmit` 每轮只追加一句「简述任务与所选方案」，`SubagentStart` 向子代理灌同样内容。

## 07 提示词

liatynop 主要就是一份提示词：[`skills/liatynop/SKILL.md`](skills/liatynop/SKILL.md)。给读规则文件的 agent 用的精简版是 [`rules/AGENTS.md`](rules/AGENTS.md)。仓库里其余的东西，都是把这份提示词塞进不同 agent 的转接头。

## 08 安装

**Claude Code**，两句，分开说：

```
/plugin marketplace add apricityjin/liatynop
```
```
/plugin install liatynop@liatynop
```

**其他 agent**：把 [`rules/AGENTS.md`](rules/AGENTS.md) 复制成项目里的 `AGENTS.md`，或者把 [`skills/liatynop/SKILL.md`](skills/liatynop/SKILL.md) 装成 skill。

他不会为你骄傲，但他会把这件事讲三遍。

每个会话都生效，外加几个命令（见[命令](#09-命令)）。`/liatynop lite|full|ultra|off` 切换档位，默认 `full`。启动和切档时会显示当前档位。

## 09 命令

| 命令 | 作用 |
|---|---|
| `/liatynop [lite\|full\|ultra\|off]` | 切换强度或关闭，无参数时报告当前档位 |
| `/liatynop-gain` | 打印实测成绩单，只读，不切档不写文件 |
| `/liatynop-help` | 命令与档位速查 |

命令需要支持 skill 的宿主。只装规则文件的 agent 会一直生效，但没有命令。

## 复现重测

```bash
python3 benchmarks/checks.py --selftest       # 先证明隐藏检查有效
python3 benchmarks/score.py --selftest
python3 benchmarks/run.py --prepare           # 32 个隔离工作区与注入提示
python3 benchmarks/run.py --launch --workers 4  # 当前模型启动 headless 子代理；也可用 Agent 工具逐单元跑
python3 benchmarks/collect.py --wire-streams   # 或 --wire <main wire> --agents-dir <session>/agents
python3 benchmarks/score.py                   # 成绩单与 runs/summary.json
npm test                                      # hook 与清单测试
```

CI 模板在 `.github/workflows.example/ci.yml`，复制成 `.github/workflows/ci.yml` 就能在 GitHub Actions 里跑自检；首次推送的 `gh` 凭据缺 `workflow` scope，执行 `gh auth refresh -s workflow` 后复制并推送即可。

## FAQ

**这个插件是为什么做的？**
为了给大家争取一个健康的工作环境。公司要求提效，提效之后需求还是那些需求，人却少了；让报表上的曲线安静一点，团队才能按人的节奏把话说完、把代码写清楚、按时下班。四个正数只是这件事的代价。

**需要配置文件吗？**
不需要。可选的 `~/.liatynop/mode` 记录档位，或者设 `LIATYNOP_DEFAULT_MODE`，什么都不设也能跑。

**它省 token 吗？**
不省。换的是把话说完的节奏，代价见 01。

**我真的需要那个 120 行的缓存类怎么办？**
切 `ultra`。他会慢慢地、正确地、一直看着你把它写出来。

**它可扩展吗？**
多写的代码当然可以无限扩展。`ultra` 档的 +9801% 就是扩展过头的样子，已名留青屎。

**为什么四个数字都是正的就值得写进 README？**
因为它们是这次重测的代价，得写清楚；官网那列是省下来的数字。见证~~历~~屎。

**为什么叫 liatynop？中文名呢？**
把 `ponytail` 倒着拼一遍。中文名就用「倒霉尾」，念快一点正好对上 liatynop 的音，也顺手把「信达雅」三样一起丢了。

## 局限

本次重测用的是 `hy4/hy4` 与 Kimi Code 子代理，8 个代表性任务、每单元 2 次，与官网的 Opus 5.5、Claude Code、39 任务 × 5 次不是同一个实验，数字只描述这次重测。`cost` 是用量按 [`benchmarks/prices.json`](benchmarks/prices.json) 的名义单价折算的等效成本（用量日志里没有金额字段），只有相对值有意义。完整局限写在[结果文档](benchmarks/results/2026-12-14-retest.md)里。

## 致谢

规则集、hook 形态、统计口径和这份 README 的版式，全部参考 [ponytail.dev](https://ponytail.dev/) 与 [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)（MIT）。本项目自行实现，不含其源码与素材。

社区推广文案：[`docs/linux-do-promo.md`](docs/linux-do-promo.md)，仿 [linux.do 开源推广帖](https://linux.do/t/topic/3264675) 的风格。

## License

[MIT](LICENSE)。短到不需要 `DESIGN.md` 的许可证。

## Star History

<a href="https://www.star-history.com/apricityjin/liatynop#history">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=apricityjin/liatynop&type=Date&theme=dark" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=apricityjin/liatynop&type=Date" />
 </picture>
</a>
