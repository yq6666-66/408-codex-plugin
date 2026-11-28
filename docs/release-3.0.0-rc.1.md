# kaoyan-408 v3.0.0-rc.1 预发布说明

本版适合想试用新版讲题、错题复核、复习管理与资料对照功能的考生。默认稳定版继续使用 [v2.8.0](https://github.com/yq6666-66/408-codex-plugin/releases/tag/v2.8.0)。重新安装或切换前，请备份已保存的学习记录。

## 可以用它做什么

完整插件把 17 个旧入口承接到 11 个入口，新增 4 项学习任务，共 15 个默认入口。你可以让助教只定位第一处错误，再生成一组能独立复算的变式；也可以拿自己的评分表给主观题分步计分，对照复习记录查看已有的独立作答证据，或比较两份同科同卷型大纲。退出默认清单的 8 个旧 ID 均有可复制的替代问法。[入口迁移表](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0-rc.1/docs/skill-migration.md) · [三轮学习示例](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0-rc.1/docs/study-demo.md)

已有 60 张 408 知识卡完成盘点，其中 29 张经逐卡深审。新增 24 条知识条目、24 道原创练习和 36 条来源记录。补码卡现已明确减数编码取反加一、固定位宽和进位输入的约定。中文 Windows 下，标准输出采用 UTF-8，避免 GBK 管道因数学符号中断。[材料导航与核查范围](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0-rc.1/docs/public-materials.md)

## 下载和校验

| 文件 | 用途 |
| --- | --- |
| [kaoyan-408-3.0.0-rc.1.zip](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/kaoyan-408-3.0.0-rc.1.zip) | 完整的 15 入口考研学习插件，共 129 个文件、655,192 字节。 |
| [kaoyan-408-3.0.0-rc.1.zip.sha256](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/kaoyan-408-3.0.0-rc.1.zip.sha256) | 完整 ZIP 的 SHA-256。 |
| [LICENSE](https://github.com/yq6666-66/408-codex-plugin/releases/download/v3.0.0-rc.1/LICENSE) | 随完整插件分发的 MIT 许可证。再分发时请将本文件与插件一起提供。 |

Windows 与 Ubuntu 构建的完整 ZIP 逐字节一致。SHA-256 为 `49a0544ff7b0fbdb84cba68d584c1b53414d4c11c1e3d13978f195a5500df090`。在检出本标签的仓库根目录，可执行：

```powershell
python scripts/install_local.py verify-release --zip kaoyan-408-3.0.0-rc.1.zip --version 3.0.0-rc.1 --sha256 49a0544ff7b0fbdb84cba68d584c1b53414d4c11c1e3d13978f195a5500df090
```

Codex、Claude、Cursor 的独立三 Skill 附加包单独使用 `3.0.0-dev.7` 版本号。上述下载表列出本次完整插件 Release 的附件。GitHub 自动提供的 Source code 下载用于获取仓库源码。[安装与恢复](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0-rc.1/docs/installation.md)

## 验证到了哪里

在本地 Codex App 中，为候选登记了 15 个自然请求用例，14 个取得完整答复，其中 13 个首轮实际读取了预期入口。剩余一例只问单项招生事实，App 实际读取了相邻的院校调研技能。该答复在未读到指定专业条目时保留了“待核验”。工作区外的合成评分标记在文件权限探针中可读，因此这些结果仅代表本次桌面使用观察。三组严格隔离条件下的教学效果比较仍待验证。

完整插件及 15 个 Skill 通过已有验证器检查。直接指定技能的 30 个单轮样本中，28 个通过、2 个部分通过。在 3 段连续对话的 7 轮中，按完整教学规则计为 6 轮通过、1 轮部分通过。CLI 单独验证了安装、入口可见和恢复稳定版，真实笔记写入与其他客户端的新版自然行为仍待验收。[候选工程与教学记录](https://github.com/yq6666-66/408-codex-plugin/blob/v3.0.0-rc.1/docs/candidate-results.md)
