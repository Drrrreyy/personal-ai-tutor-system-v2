# SPEC: 赛博 1 对 1 私教 Agent 系统 v2

## Objective

构建一个本地文件记忆 + agent 对话课堂的个人私教系统。系统必须支持老师主导、高压过关、资料可信、上下文经济，并最终扩展到任意科目。

## MVP Scope

第一阶段只做单科 MVP：

- 一个科目。
- 一份主教材。
- 一个当前小节 lesson card。
- 一个课堂协议。
- 一个学生掌握状态切片。
- 一个最小上下文包。
- 一次课后写回。

## Core Concepts

- `Teacher Protocol`：规定 agent 如何上课、追问、纠错、过关。
- `Material Registry`：登记科目资料、主教材、题集和可信度。
- `Unit Index`：把主教材拆成章、节、小节。
- `Lesson Card`：当前课堂真正读取的最小教学资料单元。
- `Student Model`：记录掌握等级、证据、误区和下一步。
- `Context Pack`：每次 agent 启动读取的最小上下文集合。

## Teaching Loop

```text
确认当前任务
→ 读取 context pack
→ 确认 lesson card 可信度
→ 短讲一个知识点
→ 立即追问或出题
→ 判断回答
→ 过关则推进
→ 不过关则纠偏
→ 写回关键状态
```

## Mastery Levels

- `not_started`：未学。
- `exposed`：听过或接触过，但没有过关证据。
- `basic_understanding`：能在提示下解释或完成基础判断。
- `passed`：能独立解释并完成标准检查。
- `fluent`：能完成变式、迁移或复盘常见陷阱。

## Boundaries

Always:

- 课堂优先，文件后台化。
- 主教材决定教学主线。
- 每次过关必须有证据。
- 每次启动控制上下文读取范围。
- 资料引用标注可信度。

Ask first:

- 更换主教材。
- 修改长期学习目标。
- 批量迁移 v1 历史。
- 接入会上传资料的外部服务。
- 删除或覆盖历史记录。

Never:

- 不凭 AI 记忆编造教材内容。
- 不把“懂了”当作掌握。
- 不为了赶进度放水。
- 不默认读取整个系统。
- 不把题集当成主教材主线。

## Open Questions

- 第一阶段样板科目是否确定为数学一。
- 第一份主教材具体使用哪一本。
- 是否需要沿用 v1 已解析的数学一资料作为参考，而不是直接迁移。
