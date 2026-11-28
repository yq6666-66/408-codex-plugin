---
name: kaoyan-study-cycle
description: 安排跨周学习计划、把当次目标拆成时间盒、从检查点续学，或根据实际记录诊断进度偏差。适合“这周怎么排”“今晚九十分钟”“继续上次”“最近为什么落后”。个人考点证据覆盖和到期错题复测交相应入口。
---

# 考研计划与学习执行

以学生当前想得到的产物选一个模式。先用已给条件开始，缺少影响分配、恢复或诊断的事实时才追问。仅在复合请求时按[能力路由契约](../../references/capability-routing-contract.md)串联相邻任务。

| 模式 | 最小输入 | 交付 |
| --- | --- | --- |
| `plan` 阶段或周计划 | 科目、周期及可用时间；缺目标日期只作阶段建议 | 按[计划模式](../../references/modes/study-plan.md)写跨时段配额、产出和调整触发条件，核对各项合计和已给每日/周末限制。 |
| `session` 单次执行 | 当次目标或已有计划，加可用时长 | 按[单次执行](../../references/modes/study-session.md)给第一步、时间盒和中断处理；休息及收尾都计入预算。 |
| `resume` 检查点续学 | 可读的 `SessionCheckpoint` 或学生明确提供的位置与材料版本 | 读[恢复规则](../../references/modes/study-session.md)核对记录、版本、已完成及剩余范围；旧记录与题面版本冲突时停在待确认。 |
| `diagnose` 进度诊断 | `ProgressSnapshot` 或等价的计划量、实际量与时间范围 | 按[偏差诊断](../../references/modes/study-diagnose.md)分列偏差、证据、原因假设及调整信号。没有实际记录就请学生提供最小字段。 |

同轮既问偏差又要求调整时先诊断，再按同一事实修改相应计划。一次安排多个科目仍属当次执行。主题覆盖交 `kaoyan-mastery-map`；多题错因、到期与复测交 `kaoyan-error-loop-coach`。政策会改变计划时先核官方事实。用户材料和外部来源按[材料与证据](../../references/evidence-copyright-contract.md)标出。计划只记录计划量；实际完成、正确率和已掌握只依据真实作答。读取、写入、读回或导出按[便携记录](../../references/portable-learning-records.md)的权限和兼容口径处理。
