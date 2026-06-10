# 赛博 1 对 1 私教 Agent 系统 v2 Draft

这是一个从 0 重构的个人 AI 私教系统草案。v2 的核心目标不是做笔记库、资料库或学习管理后台，而是让 agent 在对话里成为老师主导、高压过关、长期负责的 1 对 1 私教。

## 产品定位

- 上课现场在 agent 对话中完成。
- 本地文件只承担长期记忆、资料证据、进度记录和跨 agent 接续。
- AI 默认老师主导，负责安排、讲解、追问、纠错、过关判断和复盘。
- 对知识掌握严格验收；没有证据，不算过关。
- 系统从单科 MVP 开始，但架构必须能扩展到任意科目。

## 当前阶段

v2 目前只初始化干净骨架，不迁移 v1 历史文件。第一阶段目标是跑通单科单教材的最小闭环：

```text
开始上课
→ 读取最小上下文包
→ 确认当前教材小节
→ 老师短讲一个知识点
→ 追问或出小题
→ 严格判断过关证据
→ 不过关则降难度或换讲法
→ 过关才推进
→ 课后写入掌握证据、误区和下一步
```

## 入口

- `AGENTS.md`：任何 agent 的最小进入规则。
- `docs/VISION.md`：系统愿景与非目标。
- `docs/SPEC.md`：v2 规格草案。
- `docs/MATERIALS.md`：资料模块设计。
- `prompts/teacher_protocol.md`：课堂老师协议。
- `context_packs/`：按任务生成的最小上下文包。

## Quick Start

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest -v
```

当前实现是本地 CLI 工具链，不包含网页或 App。真实课堂使用前仍需确认主教材、第一节课范围、MinerU 实际输出格式和 Obsidian 导出路径。

## Commands

| Command | Description |
|---|---|
| `.venv/bin/python -m pytest -v` | 运行当前全部测试 |
| `.venv/bin/python scripts/material/register_material.py --subject 数学一 --title fixture --content tests/fixtures/mineru_content.md --out /tmp/tutor-material-manifest.json` | 登记一份 MinerU Markdown 解析资料，输出 manifest |
| `.venv/bin/python scripts/material/extract_unit.py --content tests/fixtures/mineru_content.md --heading 函数极限 --out /tmp/tutor-unit.md` | 按 Markdown heading 抽取当前小节 |
| `.venv/bin/python scripts/lesson/validate_lesson_card.py tests/fixtures/lesson_card_valid.md` | 校验 lesson card 必填字段和可信度 |
| `.venv/bin/python scripts/state/get_context_pack.py --lesson-card tests/fixtures/lesson_card_valid.md` | 生成最小课堂 context pack JSON |
| `.venv/bin/python scripts/state/record_event.py --db <db> --session-id <id> --subject-id <id> --event-type question_asked --payload-json '{}'` | 写入课堂事件 |
| `.venv/bin/python scripts/state/record_event.py --db <db> --session-id <id> --subject-id <id> --event-type mastery_updated --concept <概念> --level basic_understanding --evidence <证据>` | 写入掌握记录；`passed` / `fluent` 必须有证据 |
| `.venv/bin/python scripts/state/export_obsidian.py --db <db> --session-id <id> --out <note.md>` | 单向导出 Obsidian Markdown 课后复盘 |

## 当前工具链能力

已跑通 fixture 级闭环：

```text
MinerU Markdown fixture
→ material manifest
→ heading 小节抽取
→ lesson card 校验
→ context pack 生成
→ SQLite 事件与掌握证据
→ Obsidian Markdown 导出
```

设计和实施计划见：

- `docs/superpowers/specs/2026-06-09-v2-tutor-system-design.md`
- `docs/superpowers/plans/2026-06-09-v2-tutor-system-mvp.md`

## 设计底线

- 不让文件治理压过课堂体验。
- 不让 AI 脱离主教材自嗨式讲课。
- 不把“已讲”当成“已掌握”。
- 不让每次启动读取整个系统。
- 不因赶进度放水。
