# SCHEMA

## 原则

SQLite 是机器权威状态源，不是教材全文库。教材解析全文保留在 `parsed/`，课堂最小上下文保留在 `lesson_cards/` 和 context pack 中。

数据库文件默认是本地状态，不进入版本控制。项目应提交 schema、脚本和测试 fixture，而不是提交真实学习数据库。

## 表职责

### `subjects`

记录科目，例如 `数学一`。用于未来多科扩展。

字段：

- `id`
- `name`
- `status`
- `created_at`

### `materials`

记录资料登记信息。主教材、题集和参考资料都在此登记，但只有 `primary_textbook` 决定教学主线。

字段：

- `id`
- `subject_id`
- `title`
- `role`
- `source_type`
- `parsed_path`
- `trust_level`
- `created_at`

### `units`

记录教材单元索引。单元可以是章、节、小节或例题。

字段：

- `id`
- `subject_id`
- `material_id`
- `parent_id`
- `title`
- `order_index`
- `source_range`
- `trust_level`

### `lesson_cards`

记录 lesson card 文件路径和状态。正文仍保存在 Markdown 文件中。

字段：

- `id`
- `subject_id`
- `unit_id`
- `path`
- `status`
- `trust_level`
- `created_at`
- `updated_at`

### `classroom_events`

记录课堂事件流。事件 payload 使用 JSON 保存结构化细节。

字段：

- `id`
- `session_id`
- `subject_id`
- `unit_id`
- `event_type`
- `payload_json`
- `created_at`

### `mastery_records`

记录知识点掌握状态。任何 `passed` 或 `fluent` 状态都必须有证据。

字段：

- `id`
- `subject_id`
- `unit_id`
- `concept`
- `level`
- `evidence`
- `misconception`
- `next_action`
- `updated_at`

### `review_queue`

记录后续复习队列。

字段：

- `id`
- `mastery_record_id`
- `reason`
- `due_at`
- `status`

## 枚举值

可信度：

- `verified`
- `parsed`
- `ai-located`
- `needs-check`
- `unusable`

掌握等级：

- `not_started`
- `exposed`
- `basic_understanding`
- `passed`
- `fluent`

课堂事件：

- `lesson_started`
- `question_asked`
- `answer_judged`
- `mastery_updated`
- `lesson_paused`
- `lesson_completed`

## 禁止存储

SQLite 第一阶段不存：

- 整本教材正文。
- 原始 PDF。
- 图片二进制。
- Obsidian 双链图谱。
- 未经用户确认的主教材事实。
