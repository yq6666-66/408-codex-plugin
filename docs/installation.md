# 安装与恢复

## 选择并安装固定版本

默认安装 [v2.8.0 稳定版](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v2.8.0)。体验 15 个入口、原创练习与新版知识资源时，选择 [v3.0.0-rc.1 公开预发布版](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v3.0.0-rc.1)。原有 17 个入口及公共知识卡继续保存在 [v2.9.0-dev.1 历史预发布版](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v2.9.0-dev.1)。

在本地 Codex App 使用时，先准备所需的固定版本仓库。支持仓库本地市场的客户端可以在插件目录中选取该市场、安装并启用插件。重新加载客户端和开启新对话后，检查当前版本；RC 的默认入口数为 15。按所选版本执行其中一条：

```powershell
git clone --branch v2.8.0 --depth 1 https://github.com/yq6666-66/408-codex-plugin.git kaoyan-408-stable
git clone --branch v3.0.0-rc.1 --depth 1 https://github.com/yq6666-66/408-codex-plugin.git kaoyan-408-rc
```

使用支持插件命令的 Codex CLI 时，先从以下两条命令中选择一个版本添加市场，再安装插件。已有同名市场时先确认来源，并按下文的恢复步骤处理。

```powershell
codex plugin marketplace add yq6666-66/408-codex-plugin --ref v2.8.0
```

```powershell
codex plugin marketplace add yq6666-66/408-codex-plugin --ref v3.0.0-rc.1
```

```powershell
codex plugin add kaoyan-408@kaoyan-408
codex plugin list --json
```

## 其他宿主

1. **Claude Code**：仓库根包含市场清单，插件目录 `plugins/kaoyan-408` 包含原生清单。可在已克隆仓库的根目录，用 `claude --plugin-dir "<此仓库的 plugins/kaoyan-408 绝对路径>"` 启动会话级插件；将占位符替换为实际绝对路径。历史版本曾在隔离配置中安装；当前版本的会话发现和对话尚未验收。
2. **Cursor**：使用 Customize 的仓库导入入口，历史报告使用 `github.com/yq6666-66/408-codex-plugin`；该报告未绑定本机版本。固定版本需先检出对应标签并按客户端支持的本地入口安装。
3. **ZCode**：历史实测入口为设置 → Plugin Management → Discover → `+` → Local directory，选择固定检出的仓库根目录。旧版普通请求未触发技能，显式选择插件曾调用 planner；当前版本需自行确认。
4. **WorkBuddy**：仓库根与插件内均有原生清单。市场仓库地址为 `https://github.com/yq6666-66/408-codex-plugin`，插件名为 `kaoyan-408`；历史实测使用客户端内置 CLI 将固定提交的本地目录添加为市场并安装，配置目录指向 WorkBuddy 而非 CodeBuddy。UI 导入、新会话技能注册和使用未验证；按客户端实际提供的市场入口安装并检查来源、版本与启用状态。

安装后重新加载并新建对话；若宿主没有自动选择技能，使用它提供的插件选择入口。不要把旧版安装结果或基础模型答对题目当成当前插件行为验收。

## 校验与回退

在检出 `v2.8.0` 的仓库根目录，使用实际下载的 ZIP 路径：

```powershell
$zipPath = "C:\Downloads\kaoyan-408-2.8.0.zip"
python scripts/install_local.py verify-release --zip $zipPath --version 2.8.0 --sha256 bb0dd4439a621d5842e10b23f289cd1f0e7ca33d9c6df328a9891dc1c3b9a407
```

请将 `$zipPath` 替换为实际下载路径。当前 RC 的校验命令、ZIP 摘要、MIT 许可证和独立技能包的分发范围见[发布说明](release-3.0.0-rc.1.md)。

回退前备份学习记录，通过宿主正常入口移除当前插件与其市场，再使用所需稳定版标签重新安装。记录格式兼容范围以目标版本的契约为准；不要假设旧版能完整处理新版字段。Obsidian 和 Notion 的授权与写入规则见[便携记录契约](../plugins/kaoyan-408/references/portable-learning-records.md)和各自的 brain 契约。
