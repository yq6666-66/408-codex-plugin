# kaoyan-408 v3.0.0 正式发布说明

## 这次更新

完整插件把 17 个旧入口的能力整合到 11 个入口，新增可验算变式、主观题分步评分、考点覆盖图、大纲版本差异，合计 15 个默认入口。盘点原有 60 张知识卡、深审 29 张，并新增 24 条知识、24 道原创题和 36 条来源记录。技能、知识与练习内容与 v3.0.0-rc.1 相同。

[安装与回退](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0/docs/installation.md) · [入口迁移](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0/docs/skill-migration.md) · [公开材料](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0/docs/public-materials.md)

## 下载与校验

下载[完整插件 ZIP](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0/kaoyan-408-3.0.0.zip)、[SHA-256 文件](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0/kaoyan-408-3.0.0.zip.sha256)和 [MIT 许可证](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0/LICENSE)。在同版本仓库根目录运行：

```powershell
$zipPath = "kaoyan-408-3.0.0.zip"
$expected = ((Get-Content -Raw "$zipPath.sha256").Trim() -split '\s+')[0]
python scripts/install_local.py verify-release --zip $zipPath --version 3.0.0 --sha256 $expected
```

独立三 Skill 附加包不随本次完整插件升级。回退到 v2.8.0 前备份学习记录。

## 验证范围

本版本两次 Linux 构建的 129 个归档文件逐字节一致，消费者版本与 SHA-256 校验通过；所有 15 个 Skill 通过结构检查。Codex CLI 0.172.0-alpha.2 隔离安装、包内容核对与回退至 v2.8.0 通过。

[RC 历史观察](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v3.0.0-rc.1)不等于本版本实测。本次正式包未重新验证真实提问时的自动技能选择；RC 曾观察到一条单项官方招生事实问题被分到综合招生调研技能。其他宿主的新版真实会话和真实笔记写入也未验收。
