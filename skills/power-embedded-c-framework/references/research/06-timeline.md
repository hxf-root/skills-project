# 06 - 时间线与最近动态

## 目标

记录从早期到现在的关键里程碑，并保留最近动态。

## 第一批研究笔记

### A. FreeRTOS 与 Linux 的相关文档都在持续更新，说明“现状”必须定期刷新

**来源**
- FreeRTOS task priorities page: updated 2026, crawled last week
- FreeRTOS stack overflow page: updated Nov 2025
- Linux man-pages 6.18: 2026-02-08
- Linux kernel docs: real-time and timekeeping pages crawled 2026

**时间线观察**
- FreeRTOS 核心概念稳定，但官方文档在 2025-2026 仍有更新。
- Linux 调度、实时和 timekeeping 相关文档版本更新更频繁，说明用户态和内核态的实时语义需要跟着新版本确认。
- 对于现场系统，版本升级可能改变调度、时间源、锁和接口语义，不能只凭旧经验。

**对主题 Skill 的含义**
- 主题 Skill 应该默认带“更新时间意识”：Linux/工具链/实时配置相关结论必须标明时点。

### B. 电力保护与互操作文档强调当前生态仍在演进

**来源**
- SEL-751 documentation pages with IEC 61850, DNP3, RSTP, and application guides
- Schneider relay guides and protection timing docs

**时间线观察**
- 保护设备文档不断增加对 IEC 61850、DNP3、RSTP responsiveness、arc-flash、vector shift 等主题的材料。
- 这说明电力系统嵌入式软件不是静态领域，而是长期受协议、网络和应用场景演进影响。

**对主题 Skill 的含义**
- 主题 Skill 的“诚实边界”里需要强调：协议、工具链和设备文档要按时间版本更新。
- 对新项目，最好建立“更新时间戳”习惯，避免把过期结论当成事实。

### C. FreeRTOS 和 Linux 的事件原语近年仍持续被官方强化

**来源**
- FreeRTOS direct-to-task notifications and queues docs (2025-2026)
- Linux man-pages 6.18 and kernel docs (2026)

**时间线观察**
- FreeRTOS 文档持续强调 notifications、queues 和 ISR-safe API 族。
- Linux 文档持续强调 poll/epoll/timerfd/signal 和实时调度的边界。

**对主题 Skill 的含义**
- 说明这不是“古老细节”，而是当前仍在被官方反复强调的工程主干。

## 记录格式

- 时间：
- 事件：
- 来源：
- 可信度：一手 / 二手 / 推断
- 对思维方式的影响：
- 备注：

## 重点关注

- 关键转折点
- 最近 12 个月的变化
- 影响他思维方式的事件
- 是否出现新主题或新重点
- 是否有持续更新的方向
