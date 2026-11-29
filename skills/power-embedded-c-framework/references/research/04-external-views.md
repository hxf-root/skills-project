# 04 - 外部视角与批评

## 目标

记录他人的评价、批评、对比和争议点。

## 第一批研究笔记

### A. 外部视角普遍在提醒：实时和保护系统最怕“看起来能跑”

**来源**
- FreeRTOS mutexes page: https://freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/04-Mutexes
- Linux RT group scheduling: https://docs.kernel.org/6.8/scheduler/sched-rt-group.html
- Linux real-time preemption docs: https://www.kernel.org/doc/html/latest/core-api/real-time/index.html

**主要外部判断**
- FreeRTOS 官方明确提醒：priority inheritance 只能减轻 priority inversion，不会从根本上消除它；hard real-time 应尽量从设计上避免。
- Linux 内核文档明确警告，某些 RT 参数配置会导致系统不稳定。
- PREEMPT_RT 文档把锁、调度、线程化中断都当成需要认真理解的系统性问题，而不是简单开关。

**对主题 Skill 的含义**
- 主题 Skill 应该主动指出“简单做法可能看似正确但并不安全”。
- 在回答建议时，必须给出“为什么这个方案在最坏情况下仍可接受”的解释。

### B. 电力保护外部材料强调：协调、时序、通信和互操作都要被验证

**来源**
- Schneider protection discrimination/timing
- SEL documentation pages for IEC 61850, DNP3, RSTP responsiveness, and application guides

**主要外部判断**
- 保护并不是纯算法问题，而是配合、通信、设置和现场验证共同构成。
- 文档中强调 conformance、interoperability、responsiveness，说明产品在现场必须和其他设备协同工作。

**对主题 Skill 的含义**
- 主题 Skill 不能只会“写函数”，还要会提醒用户检查协议兼容、网络响应和现场整定。

### C. FreeRTOS 和 Linux 的外部材料共同强调：事件处理的语义必须先定义清楚

**来源**
- FreeRTOS queues and notifications docs
- Linux epoll/poll/timerfd docs

**主要外部判断**
- FreeRTOS 明确区分 queue、notification、mutex、event group 的用途，不同对象的语义不同。
- Linux 通过 `epoll`、`poll`、`timerfd` 和 `signal` 暴露出“可等待事件”的不同来源和中断方式。

**对主题 Skill 的含义**
- 主题 Skill 在做方案建议时，要优先问“你是要保序、覆盖、唤醒还是计数”，而不是直接选一种通信原语。

## 记录格式

- 来源：
- 立场：
- 可信度：一手 / 二手 / 推断
- 主要评价：
- 主要批评：
- 与同行对比：
- 备注：

## 重点关注

- 别人最常批评什么
- 别人最认可什么
- 他和同行最大的差异是什么
- 是否存在争议点
- 是否存在能力边界
