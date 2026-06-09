# ARCHITECTURE

## 目标定位

v2 是运行在 agent 对话里的个人 1 对 1 私教系统。系统的核心不是资料管理，而是稳定支持老师主导、按教材推进、严格过关、长期接续的课堂闭环。

第一阶段只服务个人数学一 MVP，但架构必须能迁移到其他科目，并为未来 App 或网页入口预留结构化状态边界。

## 五层架构

```text
MinerU parsed
→ lesson card
→ agent classroom
→ SQLite state core
→ Obsidian export
```

### 1. 资料层

资料层保存 MinerU 解析后的教材资产，例如 Markdown、JSON blocks、图片路径和 manifest。资料层保留整本内容，但默认不直接进入课堂上下文。

权威：教材解析资产 + 用户确认的小节范围。

### 2. 教学卡层

教学卡层保存当前小节的 `lesson card`。课堂正式开始前，agent 只能读取当前 `lesson card` 和最小 context pack，不读取整本教材解析结果。

权威：当前课堂上下文。

### 3. 课堂运行层

课堂运行层由 agent 对话承担。每轮课堂只推进一个小步：判断当前位置、短讲一个点、提出检查问题、等待用户回答、判断掌握证据、写回关键状态。

权威：`prompts/teacher_protocol.md` 和当前 `lesson card`。

### 4. 状态核心层

状态核心层使用 SQLite 保存机器权威状态，包括当前进度、课堂事件、掌握证据、误区、下一步和复习队列。

SQLite 不保存教材全文，避免状态库变成资料库。

### 5. 人工回看层

人工回看层通过 Obsidian Markdown 单向导出实现。Obsidian 用于复盘、浏览和双链整理，不反向覆盖 SQLite。

## 权威边界

| 内容 | 权威来源 | 不允许 |
|---|---|---|
| 教材内容 | MinerU parsed + 用户确认范围 | agent 凭记忆编造教材 |
| 课堂上下文 | 当前 `lesson card` | 课堂默认读取整本 parsed |
| 学生状态 | SQLite | 用散文笔记替代掌握证据 |
| 人工复盘 | Obsidian 导出 | Obsidian 第一阶段反向改状态 |
| 系统规则 | `docs/` 和 `AGENTS.md` | 实现绕过设计底线 |

## 未来扩展

未来 App 或网页入口应读取 SQLite 和脚本输出的 JSON，而不是直接解析整套 Markdown 笔记。第一阶段不实现 UI，但保持 schema、context pack 和导出格式稳定。
