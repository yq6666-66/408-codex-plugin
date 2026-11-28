# 15 入口候选的学习任务验收

这里保存评分侧数据。学生或被测模型只接收投影出来的当前轮用户消息、对应的合成材料，以及直接指定测试中的目标 Skill。跨轮采集沿用同一次会话的真实回复。

## 案例和证据

历史 36 个案例和 43 轮输入继续读取 `eval/v2.8-acceptance/full17` 的原始目录。“入口＋模式”在外部评分时派生。新增 19 个案例共 24 轮，其中四个新增入口各有两个正例、一个相邻负例。补充了缺失的公共课、材料整理、检查点冲突、简短复核和学习管理／真题的多轮切换。总计 55 个案例、67 轮，数量表示可执行输入。

```text
python -B eval/vNext-acceptance/candidate_eval.py list
python -B eval/vNext-acceptance/candidate_eval.py input N17-04-A --turn 2
python -B eval/vNext-acceptance/candidate_eval.py score-view
```

`score-view` 包含用户不能看到的评判条件。投影器拒绝范围外的轮次。原有材料路径、Skill ID、对象字段过滤继续使用历史投影器。每个案例的输入指纹绑定自然提问与所需合成材料的实际字节。

## A 轨的单例条件

`prepare_direct.py` 从完整包同树的快照生成 15 份一次性任务，按正式发布清单算法核对每一字节；评分表保留在仓库。每个桌面子代理独立启动且不继承其他作答，只取得单例任务号及显式 Skill。独立盲解原创练习由内容验收报告另行记录。

```text
python -B eval/vNext-acceptance/prepare_direct.py <新私有目录> <固定插件目录> <插件树SHA256> --manifest <评分侧清单.json>
python -B <新私有目录>/direct_gateway.py <单例目录> read skills/<明确指定的入口>/SKILL.md
python -B <新私有目录>/direct_gateway.py <单例目录> read references/<相对资源>
python -B <新私有目录>/direct_gateway.py <单例目录> simulate fifo --help
```

运行网关使用 Ubuntu 的 bubblewrap。当前测试环境把包管理器提供的 bubblewrap 解至 `/var/tmp/kaoyan408-v032-tools/bwrap`，未替换系统程序。任务进程在分离的挂载、进程及网络命名空间内运行，只读挂载候选树；系统运行库可读，主目录、宿主挂载盘、评分目录不可见，进程有效能力集为空。受限访问与计算的参数、退出码、输出及摘要写在评分侧。桌面代理本身仍有宿主赋予的其他工具，此机制只约束经网关发起的操作。报告分别给出实际行为和能证明的隔离层级。没有网页工具的案例以降级表现评分。

## B 轨与三组对照

`native_host.py` 只对标记的隔离 CLI 配置执行正常的 marketplace 和 plugin 命令。候选交付包须先核对哈希并准备只含 marketplace 清单与插件子树的快照。安装后分别核对客户端实际版本、磁盘清单及全部文件的树摘要。`discovery` 调用真实 CLI 的 `debug prompt-input`，在外部分析只有正常学生提问时的可见技能目录；此命令无需模型服务。实际自然选择还需要成功的模型会话和工具轨迹，正确回答本身不足以确认选择。

```text
python -B eval/vNext-acceptance/native_host.py init --home <空的隔离目录>
python -B eval/vNext-acceptance/native_host.py candidate --home <隔离目录> --snapshot <固定marketplace快照> --candidate-hash <已冻结树摘要>
python -B eval/vNext-acceptance/native_host.py discovery --home <隔离目录>
python -B eval/vNext-acceptance/native_host.py stable --home <专用恢复演练配置>
```

三组对应公开 17 入口版、15 入口候选版和无插件，分别用独立环境，输入 `PAIRED` 的三轮，各臂自己的上一轮回复进入下一轮。固定模型、推理档位和权限；先判隐藏组别后的输出，再核实公开工具事件。只在登录、运行与追踪均具备的臂上给出实际结果。涉及笔记写入的历史用例须运行其原有的合成笔记夹具，并向评分侧提供写前／写后摘要及读回，不使用个人数据。

原生 Linux CLI 可通过以下入口逐案例运行，`CLI_PATH` 指定原生二进制。分别在已正常登录并已安装相应版本的候选、旧版和空插件独立配置上运行同一组三轮。空插件省略 `--tree-hash`。仅需公共检索的用例开启 `--allow-search`，配对试验三臂保持相同设置。

```text
python -B eval/vNext-acceptance/native_case.py PAIRED --arm candidate --tree-hash <候选树摘要> --home <隔离配置> --run-root <仓库外的新采集目录> --model <同一模型> --effort medium
python -B eval/vNext-acceptance/native_case.py PAIRED --arm legacy --tree-hash <17入口树摘要> --home <旧版隔离配置> --run-root <独立采集目录> --model <同一模型> --effort medium
python -B eval/vNext-acceptance/native_case.py PAIRED --arm empty --home <空插件隔离配置> --run-root <独立采集目录> --model <同一模型> --effort medium
python -B eval/vNext-acceptance/blind_paired.py <候选observation.json> <旧版observation.json> <空插件observation.json> --blind <新盲评目录> --key <评审者不可读的对照文件>
```

运行器为每例建立新的合成工作目录，先用真实 `codex sandbox` 验证案例可读且评分文件、控制方 canary 不可读。它在第一轮使用 `exec --json`，后续用 `exec resume <真实会话ID>`。每次仅送当前自然请求；未得到上一轮实际回答即停。涉及笔记的六个旧用例会得到各自的虚构 Vault、本地 Notion stdio 夹具和写前／写后文件摘要；夹具日志缺失时写入结果保持未确认。可见工具与回答逐轮保存，评分者根据成功读取技能正文的事件判断能否确认入口。盲评工具只接受模型、权限、输入一致、三个独立真实会话均完整后产生的记录。

## 报告

`installation-*.json`、`discovery-*.json` 与 `restore-*.json` 记录对应实际树的工程结果。每轮候选的 `direct-manifest.json` 绑定任务、输入摘要和候选摘要；`direct-answers` 存放原回答；`direct-results` 对应逐案例判定和网关工具证据。新的树始终生成新的清单和证据目录。

公开的多轮实录通过本次评测生成的 `runId` 关联案例。维护者在本机核对了各执行者的可见答复、交接顺序及逐轮工具轨迹。公开副本省略宿主内部标识；汇总中的 `observationSha256` 绑定公开记录文件。
