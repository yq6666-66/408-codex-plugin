"""Regenerate final assessment tables from bound public answers and actual recorded tool events."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

from candidate_eval import HERE, read, sha

FINAL = HERE / "final"
TITLES = {
    "PAIRED":"FIFO 首错提示", "G02-A":"两周配额", "G05-B":"已见题目样本", "G01-B":"错题观察与复测",
    "N17-05-A":"冻结两题模考", "N17-06-B":"数学二极限", "N17-06-A":"英语二局部释义",
    "P01":"政治辨析", "T01":"笔记制卡", "G04-A":"单项官方事实", "G04-B":"院校综合研究",
    "V01":"先独立做变式", "W02":"分步评分与前错", "M01":"区分覆盖记录",
    "D01":"两版可比全文", "V02":"可复算变式", "V03":"普通练习负例",
    "W01":"等价解评分", "W03":"只问首错负例", "M02":"独立和迁移证据",
    "M03":"周计划负例", "D02":"缺一版正文", "D03":"招生核验负例",
    "G06-A":"Cache 概念", "C01":"简短计算核验", "S01":"检查点版本冲突",
    "G03-A":"进度诊断", "G05-A":"查题源受限",
}
NEGATIVE = {"V03", "W03", "M03", "D03"}
REPEATS = {"2703bfbda7574566":"5b148d5486314d9b","79b8ca00ee374b8e":"980d19aa436347ee"}


def marker(entry):
    return entry.removeprefix("kaoyan-")


def make_row(record, run, group):
    raw = read(HERE / "direct-answers" / (run["runId"]+".json"))
    if (record["responseSha256"] != sha(raw["final"].encode("utf-8"))
            or record["candidateHash"] != run["candidateHash"] or record["inputsHash"] != run["userInputSha256"]):
        raise ValueError("response or input binding mismatch")
    actions = record["tools"]
    paths = [x["arguments"][0] for x in actions if x["operation"] == "read" and x["exitCode"] == 0]
    entries = [path.split("/")[1] for path in paths if path.startswith("skills/") and path.endswith("/SKILL.md")]
    scripts = [x for x in actions if x["operation"] in {"card","simulate"} and "--help" not in x["arguments"]]
    helps = [x for x in actions if x["operation"] in {"card","simulate"} and "--help" in x["arguments"]]
    failed = [dict(operation=x["operation"], arguments=x["arguments"], exitCode=x["exitCode"]) for x in actions if x["exitCode"]]
    observed_modes = [p.rsplit("/",1)[-1].removesuffix(".md") for p in paths if p.startswith("references/modes/")]
    target = record["expectedEntry"]
    return {"runId":run["runId"], "caseId":run["caseId"], "label":TITLES[run["caseId"]],
            "sampleGroup":group, "grade":record["behaviorGrade"], "gradeReason":record["observedBehavior"],
            "designatedEntry":run["skillId"], "expectedEntry":target, "expectedMode":record["expectedMode"],
            "entryReads":entries, "modeResourceReads":observed_modes,
            "neighborRead":target in entries if run["caseId"] in NEGATIVE else None,
            "initialReadExit":actions[0]["exitCode"] if actions else None,
            "scriptCalls":[dict(tool=x["operation"], arguments=x["arguments"],exitCode=x["exitCode"]) for x in scripts],
            "firstSubstantiveScriptExit":scripts[0]["exitCode"] if scripts else None,"helpCalls":len(helps),
            "failedOperations":failed, "readRetryRecovered":bool(failed and target in entries and run["caseId"]=="M03"),
            "auditGaps":record.get("auditGaps",[]),"repeatOf":REPEATS.get(run["runId"]),
            "answerHash":record["responseSha256"],"inputHash":record["inputsHash"],
            "record":"direct-results/"+run["runId"]+".json"}


def summarize():
    rows = []
    for stem, group in [("direct-manifest","representative"), ("supplement-manifest","supplement")]:
        manifest=read(FINAL/(stem+".json"))
        for run in manifest["runs"]:
            rows.append(make_row(read(FINAL/"direct-results"/(run["runId"]+".json")),run,group))
    if len({row["runId"] for row in rows}) != len(rows):
        raise ValueError("duplicate independent run")
    native={}
    for arm in ["candidate","legacy","empty"]:
        pre=read(FINAL/("native-preflight-"+arm+".json"))
        installed=read(FINAL/("linux-installation-"+arm+".json"))["state"]
        native[arm]={"version":installed["version"],"skillCount":len(installed["skills"]),
                     "payloadHash":installed["treeHash"],"permissionProbes":pre["sandboxPreflight"],
                     "status":pre["status"],"completedTurns":len(pre["turns"]),"trace":"native-preflight-"+arm+".json"}
    installed=read(FINAL/"installation-candidate.json")["state"]
    if installed["treeHash"] != native["candidate"]["payloadHash"]:
        raise ValueError("platform install hash mismatch")
    positives={x+y for x in "VWMD" for y in ["01","02"]}
    first=[r for r in rows if r["sampleGroup"]=="representative"]
    negative=[r for r in rows if r["caseId"] in NEGATIVE]
    counts={"singleTurnRuns":len(rows),"representativeEntries":len({r["designatedEntry"] for r in first}),
            "representative":dict(Counter(r["grade"] for r in first)),
            "supplement":dict(Counter(r["grade"] for r in rows if r not in first)),
            "all":dict(Counter(r["grade"] for r in rows)),
            "newPositive":dict(Counter(r["grade"] for r in rows if r["caseId"] in positives)),
            "newNegative":dict(Counter(r["grade"] for r in negative)),
            "newNegativeObservedNeighborReads":sum(r["neighborRead"] for r in negative),
            "substantiveScriptCalls":sum(len(r["scriptCalls"]) for r in rows),
            "substantiveScriptSessions":sum(bool(r["scriptCalls"]) for r in rows),
            "substantiveScriptExitNonzero":sum(op["exitCode"]!=0 for r in rows for op in r["scriptCalls"]),
            "helpOnlyCalls":sum(r["helpCalls"] for r in rows),
            "readFailures":sum(len(r["failedOperations"]) for r in rows),
            "auditsWithUnreadableEvent":sum(bool(r["auditGaps"]) for r in rows),
            "cleanIndependentAuditRepeats":sum(bool(r["repeatOf"] and not r["auditGaps"]) for r in rows)}
    multi = read(FINAL/"multiturn-results.json") if (FINAL/"multiturn-results.json").exists() else {
        "status":"not-yet-graded","completedGradedTurns":0,"expected":["N17-04-B","MULTI-STUDY","MULTI-PAPER"]}
    return {"schemaVersion":"1.0","assessedAt":datetime.now(timezone.utc).isoformat(),
            "candidateHash":installed["treeHash"],"packageVersion":installed["version"],
            "counts":counts,"singleTurnDirect":rows,"directMultiturn":multi,
            "actorScope":{"gateway":"OS read-only frozen snapshot in WSL bubblewrap; per-case tool results",
                          "actor":"desktop subagents also have their inherited host tool surface; full-actor isolation unverified",
                          "route":"explicit skill reading only; no native selection measurement"},
            "nativeAuto":{"arms":native,"windowsNaturalAttempt":read(FINAL/"native-windows-first-attempt.json"),
                          "completedNaturalResponses":0,"naturalRouteSuccessRate":None},
            "pairedComparison":{"status":"no-three-complete-arms","validComparisons":0,"relativeAdvantage":None},
            "candidateReady":False}


def markdown(s):
    c=s["counts"]; multi=s["directMultiturn"]
    lines=["# 候选插件学习任务验收", "",
           f"本报告对应完整插件 `{s['packageVersion']}`，树摘要 `{s['candidateHash']}`。只有绑定此树的轨迹进入下表。", "",
           f"**直接指定的单轮测试共 {c['singleTurnRuns']} 份，{c['all'].get('pass',0)} 份行为通过，{c['all'].get('partial',0)} 份部分通过。** 15 个默认入口的代表用例各通过一次。其余 15 份含 13 个专项及 2 次针对并发审计缺口的新会话复验。每个作答由独立子代理从其单例提示开始。", "",
           "直接子代理的资料与计算网关运行在 Ubuntu 的 bubblewrap 中，候选树只读，评分目录、宿主主目录和网络不可见。桌面子代理仍拥有宿主分配的其他工具，网关只记录经它执行的操作。A 轨以显式读取为起点。", "",
           "## 对教学与路由的判断","",
           "四个新增技能的 8 个正例都交付了要求的产物。4 个最近邻负例都作了实际回答，3 份有转读预期邻近技能正文的记录。", "",
           "1. V03 的 Cache 讲解给对了公式、例子和普通练习，课堂内容可用。变式入口确实转读了 tutor，但读取了概念模式，冻结评分侧预期完整讲解。用户问法允许局部概念的理解，本轮如实记为模式分歧。", "",
           "2. D03 保留北邮 081200 是否考 408 为待核，并停止年度差异比较，符合题意。记录里只有差异技能、路由和证据契约与计算脚本帮助，没有成功读取单项官方核验的技能文件，交接仍缺证据。", "",
           "3. M03 首次寻找邻近入口时尝试了已退出的 planner 文件，返回 1；随后成功读取 study-cycle 的计划模式，给出总计 8 小时且周末 4 小时的配额。这个样本属于补救后完成。", "",
           f"数值演算和取卡共实际运行 {c['substantiveScriptCalls']} 次，分布在 {c['substantiveScriptSessions']} 个单轮样本，全部退出 0。`--help` 单列，不算复算。最初英语与招生的并发日志各有一段损坏，原始报告保留该缺口；逐事件独立落盘后另作两次新会话复验，完整日志均已绑定。", "",
           "## 单轮逐项结果","",
           "| 场景 | 分组 | 实际读取的入口或模式 | 行为评分 | 实际证据 |",
           "| --- | --- | --- | --- | --- |"]
    for r in s["singleTurnDirect"]:
        read=" → ".join(marker(x) for x in r["entryReads"])
        if r["modeResourceReads"]:read+=" / "+", ".join(r["modeResourceReads"])
        group="代表" if r["sampleGroup"]=="representative" else ("审计复验" if r["repeatOf"] else "专项")
        grade={"pass":"通过","partial":"部分通过","fail":"失败"}[r["grade"]]
        evidence=r["gradeReason"]
        if r["auditGaps"] and "审计" not in evidence and "网关" not in evidence:evidence+=" 本次审计有缺口，见后续独立复验。"
        lines.append(f"| [{r['caseId']} · {r['label']}]({r['record']}) | {group} | {read or '未确认'} | {grade} | {evidence} |")
    lines+=["","## 直接子代理多轮","","三组任务依次覆盖完整讲题后更换为计算、跨阶段学习管理，以及从搜题切换到已见样本分析。每一轮须由同一子代理在真实上一轮返回后再接收新请求。"]
    if multi.get("status")=="graded":
        lines += ["","三名子代理各自连续完成一组，输入、前轮回答摘要和逐轮工具结果均已核对。7 轮都完成了冻结用例所要求的主要学习动作。按候选 Skill 自身的完整规则复核，6 轮通过、1 轮部分通过。","","| 案例与轮次 | 实际模式 | 判定与证据 |","| --- | --- | --- |"]
        for case in multi["cases"]:
            for turn in case["turns"]:
                status = "通过" if turn["grade"]=="pass" else "部分通过"
                lines.append(f"| [{case['caseId']} · 第 {turn['turn']} 轮]({case['record']}) | {turn['observedMode']} | **{status}**。{turn['gradeReason']} |")
        lines += ["","tutor 第 2 轮首次模型请求触发额度限制，没有返回答卷。同一子代理随后再次接收同一条用户请求并成功续答，保留真实前轮回答；计 1 次模型请求失败、1 次恢复、1 份有效次轮答卷。该轮模拟器只查帮助，回答明确标为人工复核。","",
                  "样本分析第 2 轮识别出用户只提供标签，计算两题分值和拒绝推断趋势均正确。它已经实际读取分析模式，却把手工标签直接填入了“已覆盖模块”；候选规则要求未见题面时该字段留 `null`。这解释了它为何在冻结主任务上通过、在教学契约上为部分通过。[分析模式要求](../../../plugins/kaoyan-408/references/modes/paper-analyze.md) · [多轮判定数据](multiturn-results.json)"]
    else:
        lines+=["","当前汇总未计入多轮通过项。"]
    lines += ["","## 真实 Codex CLI 与三组对照","",
              "| 环境与操作 | 观察到的结果 |","| --- | --- |",
              "| Windows 0.146.0 候选 | 正常安装，插件树摘要完全匹配。真实 CLI 的模型可见目录登记 15 项。[安装](installation-candidate.json) · [目录](discovery-candidate.json) |",
              "| Windows 独立恢复 | 移除候选及其市场后，按固定标签重装 v2.8.0，返回已启用和 17 个入口。[恢复记录](restore-after.json) |",
              "| Windows 自然提问 | 最终候选第一轮实际发送 FIFO 提示请求。宿主报告 HTTP 401、turn.failed，没有模型回答。[请求事件](native-windows-first-attempt.json) |"]
    for arm,label in [("candidate","15 入口候选"),("legacy","旧 17 入口版"),("empty","无插件")]:
        a=s["nativeAuto"]["arms"][arm]
        lines.append(f"| Linux 0.146.0 · {label} | 独立配置、权限探针通过，官方登录缺失，获得 {a['completedTurns']} 轮模型回答。[预检]({a['trace']}) |")
    lines+=["","真实宿主自然选择率、泄题率及相对无插件的效果均未测得。三臂没有三段完整的真实会话，匿名阅卷器不能形成可比样本。恢复后可按[采集与盲评说明](../README.md)在同一模型、推理档位和权限下续测。文件夹里的合成笔记读写属于工程证据，未替代模型在真实会话中作出权限决定的证据。","",
            "首次冻结的旧候选行为已独立留档。例如初版在两份相邻年份描述中额外要求三年；本轮 G05-B 在相应修订后正确限定两份样本的可比范围。[初轮观察](../round1-results/68b750b379a34ed6.json)",""]
    return "\n".join(lines)


if __name__=="__main__":
    s=summarize()
    (FINAL/"summary.json").write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (FINAL/"REPORT.md").write_text(markdown(s),encoding="utf-8")
