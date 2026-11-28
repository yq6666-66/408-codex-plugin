# kaoyan-408

面向自学 408、数学一／二、英语一／二和政治的考生。可以贴出一道错题找第一处错、生成一组可验算的原创变式，也可以用自己的复习记录检查考点覆盖。插件同样支持计划、模考、题源核验和院校调研。

开一段对话即可开始。需要跨会话保存时，再选择笔记工具并授权。

## 选择版本

当前版本：`3.0.0-rc.1`（公开预发布版，15 个默认入口）。想沿用既有学习流程，默认安装稳定版 `v2.8.0`。想试用可复算的变式题、主观题分步评分、考点覆盖图或大纲差异对照，可选择本次 RC。

| 版本 | 适合谁 | 下载 |
| --- | --- | --- |
| `v2.8.0` 稳定版 | 优先使用稳定版的 17 个技能入口 | [稳定版 Release](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v2.8.0) |
| `v3.0.0-rc.1` 预发布版 | 使用 15 个重组后的入口、60 张原有知识卡，以及新增的 24 条知识与 24 道原创题 | [RC Release](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v3.0.0-rc.1) |
| `v2.9.0-dev.1` 历史预发布版 | 使用原有 17 个入口和 60 张公共知识卡 | [历史 Release](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v2.9.0-dev.1) |

完整插件包括跨科学习、复习管理和资料核验。独立三 Skill 附加包沿用各自的技能 ID，按独立版本管理。本次完整插件发布的文件与已知限制见[发布说明](docs/release-3.0.0-rc.1.md)。

## 安装与第一次使用

### Codex CLI

在支持插件命令的 Codex CLI 中，安装固定的稳定版：

```powershell
codex plugin marketplace add yq6666-66/408-codex-plugin --ref v2.8.0
codex plugin add kaoyan-408@kaoyan-408
```

要试用 `v3.0.0-rc.1`，在单独的配置中安装固定预发布标签：

```powershell
codex plugin marketplace add yq6666-66/408-codex-plugin --ref v3.0.0-rc.1
codex plugin add kaoyan-408@kaoyan-408
codex plugin list --json
```

若客户端支持本地市场，也可以先检出所选版本，在客户端的插件目录选择该仓库提供的市场。以下两条分别准备稳定版和 RC 仓库；按需要选择一条执行。

```powershell
git clone --branch v2.8.0 --depth 1 https://github.com/yq6666-66/408-codex-plugin.git kaoyan-408-stable
git clone --branch v3.0.0-rc.1 --depth 1 https://github.com/yq6666-66/408-codex-plugin.git kaoyan-408-rc
```

安装后核对启用版本，重新加载客户端并新建对话。已有同名市场时，先核对其来源，并备份已保存的学习记录，再按[安装与恢复指南](docs/installation.md)切换。

### 下载与校验

下载完整插件、对应的 SHA-256 文件和 MIT 许可证。使用或再分发时请保留许可证中的版权声明和许可声明。[完整插件 ZIP](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/kaoyan-408-3.0.0-rc.1.zip) · [SHA-256](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/kaoyan-408-3.0.0-rc.1.zip.sha256) · [LICENSE](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/LICENSE)

`v3.0.0-rc.1` 完整 ZIP 的 SHA-256 为 `49a0544ff7b0fbdb84cba68d584c1b53414d4c11c1e3d13978f195a5500df090`。在 RC 仓库根目录运行下面的命令，用实际下载路径替换 `$zipPath`。校验失败时停止安装，核对版本和下载文件。

```powershell
$zipPath = "kaoyan-408-3.0.0-rc.1.zip"
python scripts/install_local.py verify-release --zip $zipPath --version 3.0.0-rc.1 --sha256 49a0544ff7b0fbdb84cba68d584c1b53414d4c11c1e3d13978f195a5500df090
```

### 开始一段学习

以下是本预发布版的使用示例。逐条复制即可开始。

| 发给插件的请求 | 本轮要得到的帮助 |
| --- | --- |
| FIFO 有 3 个空页框，依次访问 1、2、3、1、4。我在第 4 次访问把 1 挪到了队尾。我从哪里开始错？只给提示，别说最后淘汰谁。 | 找到第一处错，留出下一步自己判断。 |
| 给我一组能区分 FIFO 与 LRU 的原创对照题，每题两个空页框。我先独立做。 | 先见题面，作答后再看首次分歧与验算。 |
| 我的记录是：分页题看完解析后立即重做正确；Cache 题隔天独立答对一次；TCP 没有记录。按这三个主题列出覆盖和证据。 | 区分立即重做、一次独立作答和未覆盖。 |
| 我考数学二和 408，这周共 8 小时，周末有 4 小时，帮我排一周。 | 分配总计 8 小时；规划和实际完成分别展示。 |

想先看完整过程，可展开[三轮真实答复](docs/study-demo.md)。这段演示来自直接指定入口的子代理会话，输入使用合成学生样例。

是否自动选择正确技能取决于宿主；如果没有调用，可使用客户端提供的插件或技能选择入口。其他宿主的安装路径见[安装与恢复指南](docs/installation.md)，请以客户端实际提供的功能为准。

## 能做什么

### 规划、执行与复习

| 技能 | 适合的任务 |
| --- | --- |
| `kaoyan-study-cycle` | 做阶段计划、安排本次时段、续接检查点或诊断实际进度。 |
| `kaoyan-error-loop-coach` | 聚类错因，安排延迟复测。 |
| `kaoyan-mock-exam-coach` | 组织整套练习，交卷后评分讲解。 |
| `kaoyan-mastery-map` | 对照指定版本的考点清单，区分覆盖与独立作答证据。 |

### 讲题与学科辅导

| 技能 | 适合的任务 |
| --- | --- |
| `kaoyan-408-tutor` | 完整讲题、单题首错、局部追问、数值与状态复核。 |
| `kaoyan-math-coach` | 数学一／二的推导、条件和计算。 |
| `kaoyan-english-coach` | 英语一／二的阅读、翻译与写作。 |
| `kaoyan-politics-coach` | 理论辨析、材料题和背诵复测。 |
| `kaoyan-variant-lab` | 自编最小对照题，给出两种条件的首次分歧与可复算依据。 |
| `kaoyan-written-answer-rubric` | 按练习口径或授权分值表逐步评分，说明等价解与待人工判断项。 |

### 真题、资料与招生

| 技能 | 适合的任务 |
| --- | --- |
| `kaoyan-past-paper` | 发现并核验题源，分析已见的题面与可比样本。 |
| `kaoyan-material-study-assistant` | 将授权材料整理为卡片、笔记或练习。 |
| `kaoyan-official-info-researcher` | 核对报名、考试安排及单项官方事实。 |
| `kaoyan-admissions-researcher` | 按年份、专业及统计口径比较院校信息。 |
| `kaoyan-syllabus-diff` | 对照同科同卷型、同发布层级的两版原文，标明差异和缺证位置。 |

原有 17 种用法及退出默认清单的 8 个名称均列在[旧入口迁移表](docs/skill-migration.md)。

## 408 知识点依据

本预发布版的[新知识条目](plugins/kaoyan-408/references/study-materials/entries.json)、[原创练习题面](plugins/kaoyan-408/references/study-materials/questions.json)和[来源册](plugins/kaoyan-408/references/study-materials/sources.json)可单独浏览。[材料导航和审阅范围](docs/public-materials.md)按科目列出 24 条新知识和 24 道原创题。原有 60 个 408 索引 ID 与新增条目分别维护。完整讲评时可以查阅证据；提示和独立作答时保留解析。

`v2.9.0-dev.1` 提供四科各 15 张原创公共知识卡，包含概念、适用条件、易混点、例题和自测。它们围绕项目已有 60 个知识点组织，**不代表覆盖全部 408 考点**。

年度对照使用[第三方整理的 2027 年大纲正文](https://www.csgraduates.com/study_methods/outline/2027/)：9 条为直接主题对应，51 条为上位或部分主题对应。年度归属、具体规则的外部来源和项目推导分别记录；第三方正文不是官方原始大纲，主题对应也不证明解题公式或答案正确。未获得支持的细节保持待核。

完整讲评按匹配的知识点给出依据；仅提示、独立作答或模考未交卷时，精确依据可能泄题，留到允许讲评后再给。无法匹配时标为未收录或待核。

[知识点依据契约](plugins/kaoyan-408/references/knowledge-point-basis-contract.md) · [2027 年对照复核](eval/v2.9-acceptance/review-2027-mapping-independent.md) · [知识卡内容复核](eval/v2.9-acceptance/final-60-review-binding.md) · [内容许可与来源](THIRD_PARTY_CONTENT.md)

## 平台、权限与验证范围

| 宿主 | 本版已经核对的范围 | 证据和限制 |
| --- | --- | --- |
| Codex CLI 0.146.0（Windows） | 隔离安装，模型可见目录列出 15 个入口；可恢复到稳定版的 17 个入口 | [实际安装和恢复](docs/candidate-results.md)。首次自然请求在登录环节返回 HTTP 401。 |
| Codex CLI 0.146.0（Ubuntu） | 独立安装，三组原生文件系统隔离探针通过 | [原生运行记录](eval/vNext-acceptance/final/REPORT.md)。三个配置均需登录，教学表现尚无可比回答。 |
| 本地 Codex App 普通聊天 | 登记 15 个自然请求用例，14 个取得完整答复；其中 13 个首轮读取预期入口 | 单项招生事实核验读到了相邻的院校调研技能。评分侧文件在权限探针中可读，未建立严格隔离。[发布说明](docs/release-3.0.0-rc.1.md) |
| Codex 桌面子代理 | 直接指定技能，使用隔离网关读取候选并复核计算 | [单轮与连续教学记录](eval/vNext-acceptance/final/REPORT.md)。 |
| Claude Code、Cursor | 主插件保留对应清单，另有各自的独立三 Skill 包 | 本轮只核对包与装配。原生会话行为待测。 |
| ZCode、WorkBuddy | 保留仓库现有导入入口 | 本轮原生安装和会话行为待测，旧版记录见[平台支持表](docs/platform-support.md)。 |

插件的搜索、脚本和文件操作取决于宿主实际能力。学习记录为可选功能：只有在用户授权范围内写入，并且写入、读回和校验成功后，才报告已保存。记录 Schema 1.2 保持 1.0／1.1 读取兼容；回退版本前应备份记录，旧版对新字段的处理以旧版契约为准。

当前预发布版的包摘要与平台结果见[发布说明](docs/release-3.0.0-rc.1.md)和[构建验收记录](docs/candidate-results.md)，先前 `v2.9.0-dev.1` 的结果见[历史交付记录](eval/v2.9-acceptance/candidate-delivery.md)。

## 更多资料

[安装与恢复指南](docs/installation.md) · [便携学习记录与检查点](plugins/kaoyan-408/references/portable-learning-records.md) · [Obsidian 配置](plugins/kaoyan-408/references/obsidian-brain-contract.md) · [Notion 契约](plugins/kaoyan-408/references/notion-brain-contract.md)

[独立三技能导出](docs/v3-release.md) · [技能维护边界](docs/skill-maintenance-boundaries.md) · [变更记录](CHANGELOG.md) · [历史 README](docs/readme-history-20261028.md)

项目没有后台题库或账号服务。[隐私](PRIVACY.md) · [使用条款](TERMS.md) · [安全](SECURITY.md) · [内容版权](THIRD_PARTY_CONTENT.md)
