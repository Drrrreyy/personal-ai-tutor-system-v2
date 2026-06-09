# ROADMAP

## 当前阶段

项目处于 v2 MVP 构建初期。目标是先跑通单科、单教材、单小节的一次真实课堂闭环，而不是构建完整学习平台。

## M0：蓝图冻结

目标：形成稳定执行基础。

交付物：

- `docs/ARCHITECTURE.md`
- `docs/ROADMAP.md`
- `docs/SCHEMA.md`
- `docs/superpowers/specs/2026-06-09-v2-tutor-system-design.md`
- `docs/superpowers/plans/2026-06-09-v2-tutor-system-mvp.md`

通过条件：

- 架构、路线、schema 职责清楚。
- Open Questions 被显式保留。
- 不把未确认主教材写成事实。

## M1：资料到 lesson card

目标：把 MinerU 解析内容变成当前小节 lesson card。

交付物：

- 资料登记脚本。
- 当前小节抽取脚本。
- lesson card 校验器。
- fixture 级测试。

通过条件：

- fixture 教材内容可登记。
- 指定 heading 可抽取为小节内容。
- lesson card 必填字段和可信度可校验。
- 未确认范围时不能正式授课。

## M2：课堂到状态

目标：把课堂事件和掌握证据写入 SQLite。

交付物：

- SQLite schema 初始化。
- context pack 生成器。
- 课堂事件记录脚本。
- 掌握证据写入规则。

通过条件：

- context pack 不包含整本 parsed 内容。
- `passed` / `fluent` 必须有 evidence。
- 下一次启动能读取当前进度和未过关点。

## M3：复盘到 Obsidian

目标：课后生成可读复盘笔记。

交付物：

- Obsidian Markdown 导出脚本。
- 课堂摘要、掌握证据、误区、下一步的导出模板。

通过条件：

- 导出是单向的。
- 导出路径由调用者提供。
- Obsidian 不反向修改 SQLite。

## HITL Gates

以下事项需要用户确认后才能进入真实课堂使用：

- 第一本数学一主教材。
- 第一节课范围。
- MinerU 实际输出格式。
- Obsidian vault 实际路径或导出目录。

在这些事项确认前，系统只能使用 fixture 和样例内容验证流程。
