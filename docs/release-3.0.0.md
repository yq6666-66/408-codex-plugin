# kaoyan-408 3.0.0 正式版说明

## 这次更新

在 RC 的 15 个入口基础上新增 `kaoyan-time-sensitive`，共 16 个默认入口。34 个离线演示覆盖 408、数学、英语和政治。既有变式入口新增「差一个条件」模式：32 对原创题及 32 道独立迁移（共 96 题面），数学共用 12 对、数一专属概率 4 对、408 四科各 4 对，数学二不包含概率。支持逐题独立作答、方法与条件分别评分、揭示后迁移复测；不增加默认入口。

[条件辨析说明与验证记录](rule-switch/README.md)。

[安装与回退](installation.md) · [入口迁移](skill-migration.md) · [公开材料](public-materials.md)

## 本地构建与校验

正式版通过 GitHub Release 提供 ZIP、SHA-256 与许可证。使用仓库根目录的 [MIT 许可证](../LICENSE)，在该目录运行以下命令。

```powershell
python scripts/build_release.py
$zipPath = "dist/kaoyan-408-3.0.0.zip"
$expected = ((Get-Content -Raw "$zipPath.sha256").Trim() -split '\s+')[0]
python scripts/install_local.py verify-release --zip $zipPath --version 3.0.0 --sha256 $expected
```

独立三 Skill 附加包不随本次完整插件升级。回退到 v2.8.0 前备份学习记录。

## 验证范围

当前包包含 170 个文件。此前 15 个入口版本的隔离安装与回退记录只适用于当时的 129 文件包。

分支代码通过两条 GitHub CI、96 题独立盲审及协议模拟。尚未验收当前包的真实宿主多轮对话（包括工具返回内容的隔离）、自动选取技能和笔记写入。若宿主无法仅取当前题面，模式应停止而非泄题；此停止不等于可用性通过。历史 RC 曾把单项招生事实核验分到综合招生调研技能，详见 [RC 记录](release-3.0.0-rc.1.md)。
