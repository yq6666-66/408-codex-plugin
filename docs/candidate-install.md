# 安装本地候选和恢复稳定版

在单独 PowerShell 窗口从候选仓库根目录按 README 的本地安装命令操作。通过 `codex plugin list --json` 检查 kaoyan-408 版本、来源及 enabled，再开新会话。使用个人稳定配置的原终端可继续使用原版本。

同一隔离配置需要切换时，先用 `codex plugin marketplace list` 核对市场名和来源，备份曾经明确保存的学习记录。用 `codex plugin remove kaoyan-408@kaoyan-408` 停用并卸载该插件，再用 `codex plugin marketplace remove kaoyan-408` 移除旧来源。之后按 README 的稳定版两条命令添加固定标签、安装并核对版本。避免在个人配置中运行本地候选的切换步骤。

ZIP 校验使用 `python scripts/install_local.py verify-release --zip <实际文件路径> --version <清单版本> --sha256 <交付摘要>`。摘要不一致时停止安装并重新核对下载来源、版本和文件。GitHub 源码 ZIP、完整插件 ZIP 与独立技能平台包分别校验。候选包和验收记录以[本次交付](candidate-results.md)为准。
