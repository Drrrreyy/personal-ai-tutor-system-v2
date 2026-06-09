# 赛博 1 对 1 私教系统 v2 设计蓝图

## 1. 设计目标

构建一个运行在 agent 对话里的个人 AI 私教系统。系统第一阶段不做网页应用、不做多人系统、不做完整后端，而是先跑通单科、单教材、单小节的一次真实课堂闭环。

核心目标：

- AI 是主老师，不是资料库、笔记助手或陪聊机器人。
- 课堂必须按主教材推进，资料引用必须标注可信度。
- 每个知识点必须有掌握证据，没有证据不得标记过关。
- 每次启动只读取最小上下文，避免 agent 扫描整套资料。
- 状态必须能长期接续，并为未来 App 或网页入口预留结构化接口。

## 2. 已确认决策

| 决策 | 结论 | 理由 |
|---|---|---|
| 服务对象 | 先服务个人，未来可复用给别人 | 保持 MVP 效率，同时不堵死产品化路径 |
| MVP 科目 | 以数学一为样板，多科可扩展 | 用真实科目验证课堂闭环 |
| 入口形态 | 半自动入口：agent 对话为主，脚本辅助 | 课堂体验保留在对话里，机械流程交给脚本校验 |
| 技术栈 | Python + SQLite + Markdown/YAML/JSON + pytest | 本地、轻量、可验证、未来可迁移 |
| 资料来源 | MinerU 解析结果 | 用户可提供 PDF 教材解析后的 Markdown/JSON 等内容 |
| 资料策略 | 整本解析保留在 `parsed/`，课堂只抽当前小节 | 保留资料资产，同时控制上下文大小 |
| 状态核心 | SQLite 保存机器权威状态 | 节省 token，支持长期接续和未来 UI/API |
| Obsidian | 第一阶段只做课后单向导出 | 用于人工回看和双链整理，不与 SQLite 抢权威 |

## 3. 权威分层

```text
MinerU parsed 负责资料溯源
lesson card 负责课堂上下文
SQLite 负责机器状态
Obsidian 负责人工回看
docs 负责系统设计和规则
```

具体分层：

1. 资料内容权威：MinerU 解析文件 + 用户确认的小节范围。
2. 课堂运行权威：当前 `lesson card`。
3. 学生状态权威：SQLite。
4. 人工回看权威：Obsidian 导出笔记。
5. 系统设计权威：`docs/` 下的设计、规格和路线文档。

Obsidian 不反向覆盖 SQLite。若未来需要双向编辑，必须新增冲突检测和权威合并规则，不纳入第一阶段。

## 4. 总体架构

系统分为 5 层：

### 4.1 资料层

保存 MinerU 解析后的教材内容。资料层保留完整资产，但默认不直接进入 agent 上下文。

典型内容：

- MinerU Markdown。
- MinerU JSON / blocks。
- 图片、公式图、扫描页资源路径。
- 资料 manifest。

### 4.2 教学卡层

从当前小节解析内容生成 `lesson card`。`lesson card` 是 agent 正式上课时读取的最小教材单元。

`lesson card` 必须包含：

- 科目。
- 主教材。
- 教学单元。
- 小节。
- 资料来源。
- 可信度。
- 教材范围。
- 本节核心概念。
- 教材例题或练习。
- AI 可用自编检查题。
- 常见误区。
- 过关标准。
- 不确定项。

### 4.3 课堂运行层

agent 根据 `teacher_protocol.md` 和当前 `lesson card` 上课。

默认每轮只做一个小步：

```text
判断当前位置
→ 短讲一个点
→ 问一个检查问题
→ 等用户回答
→ 判断过关证据
→ 写回关键状态
```

课堂运行层禁止把“已讲”当成“已掌握”。用户说“懂了”不能作为过关证据。

### 4.4 状态核心层

SQLite 保存机器权威状态，包括当前进度、课堂事件、掌握证据、误区、下一步和复习队列。

SQLite 不存教材全文，避免把资料库和状态库混在一起。

### 4.5 人工回看层

Obsidian 通过单向导出接入。导出内容用于人工复盘、双链整理和长期查看，不参与课堂实时状态判定。

## 5. 推荐目录结构

```text
docs/
  VISION.md
  SPEC.md
  ROADMAP.md
  ARCHITECTURE.md

parsed/
  <subject>/
    <material_id>/
      manifest.json
      content.md
      blocks.json

subjects/
  <subject>/
    materials/
      registry.md
    syllabus/
      unit_index.md
    lesson_cards/
      <unit_id>.md
    student_model/
      state.md

data/
  tutor.sqlite

scripts/
  material/
    register_material.py
    extract_unit.py
  lesson/
    generate_lesson_card.py
    validate_lesson_card.py
  state/
    get_context_pack.py
    record_event.py
    export_obsidian.py

context_packs/
  <task>.md

obsidian_exports/
  <subject>/
    <date>-<lesson>.md
```

## 6. SQLite 最小状态模型

第一阶段 SQLite 只保存结构化状态和事件。

### 6.1 `subjects`

- `id`
- `name`
- `status`
- `created_at`

### 6.2 `materials`

- `id`
- `subject_id`
- `title`
- `role`: `primary_textbook` / `exercise_book` / `reference`
- `source_type`: `mineru_markdown` / `mineru_json` / `manual`
- `parsed_path`
- `trust_level`: `verified` / `parsed` / `ai-located` / `needs-check` / `unusable`
- `created_at`

### 6.3 `units`

- `id`
- `subject_id`
- `material_id`
- `parent_id`
- `title`
- `order_index`
- `source_range`
- `trust_level`

### 6.4 `lesson_cards`

- `id`
- `subject_id`
- `unit_id`
- `path`
- `status`: `draft` / `verified` / `taught` / `archived`
- `trust_level`
- `created_at`
- `updated_at`

### 6.5 `classroom_events`

- `id`
- `session_id`
- `subject_id`
- `unit_id`
- `event_type`: `lesson_started` / `question_asked` / `answer_judged` / `mastery_updated` / `lesson_paused` / `lesson_completed`
- `payload_json`
- `created_at`

### 6.6 `mastery_records`

- `id`
- `subject_id`
- `unit_id`
- `concept`
- `level`: `not_started` / `exposed` / `basic_understanding` / `passed` / `fluent`
- `evidence`
- `misconception`
- `next_action`
- `updated_at`

### 6.7 `review_queue`

- `id`
- `mastery_record_id`
- `reason`
- `due_at`
- `status`

## 7. 关键数据流

```text
MinerU 解析结果
→ parsed/ 保存完整资产
→ 脚本抽取当前小节
→ 生成 lesson card 草稿
→ 用户/agent 核对范围与可信度
→ agent 按 lesson card 上课
→ 每轮产生课堂事件
→ SQLite 写入掌握证据、误区、下一步
→ 导出 Obsidian 课后笔记
```

## 8. 脚本职责

第一阶段脚本只负责机械、可校验流程，不替代老师判断。

| 脚本 | 职责 |
|---|---|
| `register_material.py` | 登记 MinerU 解析资料，写入资料索引和 SQLite `materials` |
| `extract_unit.py` | 按标题、页码或 block id 抽取当前小节 |
| `generate_lesson_card.py` | 根据当前小节内容生成 lesson card 草稿 |
| `validate_lesson_card.py` | 校验 lesson card 必填字段、可信度和教材范围 |
| `get_context_pack.py` | 输出 agent 启动所需最小上下文 |
| `record_event.py` | 写入课堂事件、掌握证据、误区和下一步 |
| `export_obsidian.py` | 生成 Obsidian Markdown 课后笔记 |

## 9. 阶段路线

### M0：蓝图冻结

目标：写清架构、目录、状态模型、脚本职责和验收标准。

验收：

- 设计文档存在。
- 开放问题被明确标注。
- 不进入课堂实现。

### M1：资料到 lesson card

目标：接入 MinerU 解析内容，生成并校验当前小节 lesson card。

验收：

- 能登记一份数学一主教材。
- 能按当前小节范围抽取内容。
- 能生成包含必填字段的 lesson card。
- 未确认范围时，不能进入正式授课。

### M2：课堂到状态

目标：agent 使用 lesson card 上课，并把课堂判断写入 SQLite。

验收：

- agent 每轮只讲一个知识点。
- agent 能提出检查问题。
- 用户回答后，agent 能给出过关 / 部分过关 / 未过关判断。
- 判断必须引用用户回答作为证据。
- 掌握状态写入 `mastery_records`。

### M3：复盘到 Obsidian

目标：课后导出人工可读笔记。

验收：

- 能生成 Obsidian Markdown。
- 笔记包含课堂摘要、掌握证据、误区和下一步。
- Obsidian 导出不反向修改 SQLite。

### M4：未来 UI/API 预留

目标：不实现 App/网页，但稳定未来可读取的数据边界。

验收：

- SQLite schema 支持查询当前进度、薄弱点和复习队列。
- `get_context_pack.py` 能输出结构化 JSON。
- 设计文档标明未来可由 FastAPI / Web / App 接入。

## 10. 第一阶段验收标准

第一阶段成功必须能证明：

- 给定一份 MinerU 解析教材，系统能登记资料。
- 给定一个小节范围，系统能生成 lesson card。
- agent 正式上课时只读 lesson card 和最小 context pack。
- 用户回答后，agent 能给出严格判断和证据。
- 未过关时，系统记录误区和下一步，而不是放水推进。
- 过关时，系统写入 `mastery_records.evidence`。
- 课后能生成 Obsidian Markdown 复盘笔记。
- 下一次启动能接上当前进度、薄弱点和下一步。

## 11. 技术栈

第一阶段使用：

- Python：脚本和 CLI。
- SQLite：本地结构化状态。
- Markdown：lesson card、设计文档、Obsidian 导出。
- YAML frontmatter：lesson card 元数据。
- JSON：MinerU blocks、事件 payload、context pack 输出。
- pytest：脚本验证。

第一阶段暂不使用：

- PostgreSQL。
- FastAPI。
- Next.js / React。
- LangChain / LlamaIndex。
- 复杂 ORM。

这些技术可以在未来 App/网页阶段再引入。

## 12. 风险与修正

| 风险 | 影响 | 修正 |
|---|---|---|
| SQLite 过早复杂化 | 拖慢课堂闭环验证 | 只存状态和事件，不存教材全文 |
| agent 读取整本 parsed | token 失控、课堂漂移 | 课堂只读 lesson card 和最小 context pack |
| Obsidian 双向同步冲突 | 状态权威混乱 | 第一阶段只做单向导出 |
| MinerU 解析错误 | 教学内容可能不可靠 | 解析内容标 `parsed`，用户确认后才 `verified` |
| 过度追求未来 App | MVP 变成后端工程 | 只稳定 schema 和 JSON 输出，不做 UI |

## 13. Open Questions

- Open Question: 第一本数学一主教材具体是哪本。
- Open Question: 第一节课范围具体是哪一章、哪一节、哪几页或哪些 block。
- Open Question: MinerU 输出格式最终采用 Markdown、JSON，还是 Markdown + JSON 双轨。
- Open Question: Obsidian vault 的实际路径是否由配置文件指定。
- Open Question: `data/tutor.sqlite` 是否需要进入版本控制，还是只保留 schema 和 fixture。

## 14. 设计自评

Confidence: medium-high

当前设计足以进入实施计划阶段，但不能直接进入代码实现。原因是：系统边界、技术栈、核心数据流和阶段路线已经明确；但主教材、第一节课范围、MinerU 输出格式和 Obsidian 路径仍需在 M1 前确认。

Safe to proceed: conditional

条件：先基于本设计文档生成实施计划，再按 M0 → M1 → M2 → M3 的顺序实施。
