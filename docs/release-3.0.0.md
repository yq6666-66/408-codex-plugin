# kaoyan-408 3.0.0 功能分支候选说明

## 这次更新

在 RC 的 15 个入口基础上新增 `kaoyan-time-sensitive`，共 16 个默认入口。34 个离线演示覆盖 408、数学、英语和政治。

[安装与回退](installation.md) · [入口迁移](skill-migration.md) · [公开材料](public-materials.md)

## 本地构建与校验

候选包尚未发布。使用仓库根目录的 [MIT 许可证](../LICENSE)，在该目录运行以下命令。

```powershell
python scripts/build_release.py
$zipPath = "dist/kaoyan-408-3.0.0.zip"
$expected = ((Get-Content -Raw "$zipPath.sha256").Trim() -split '\s+')[0]
python scripts/install_local.py verify-release --zip $zipPath --version 3.0.0 --sha256 $expected
```

独立三 Skill 附加包不随本次完整插件升级。回退到 v2.8.0 前备份学习记录。

## 验证范围

当前包包含 167 个文件。此前 15 个入口版本的隔离安装与回退记录只适用于当时的 129 文件包。

尚未验收当前包的真实会话自动选取技能和笔记写入。历史 RC 曾把单项招生事实核验分到综合招生调研技能，详见 [RC 记录](release-3.0.0-rc.1.md)。
