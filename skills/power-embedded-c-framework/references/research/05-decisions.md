# 05 - 决策与转折

## 目标

记录重要决策、架构选择、事故处理和关键转折点。

## 第一批研究笔记

### A. FreeRTOS 选择“简单优先级继承”，是在资源与复杂度之间的工程决策

**来源**
- FreeRTOS mutexes: https://freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/04-Mutexes

**决策内容**
- FreeRTOS 使用简化版 priority inheritance，而不是全量复杂的继承/反继承追踪。

**隐含取舍**
- 好处：实现更轻，运行开销更小，更适合资源受限系统。
- 代价：复杂场景下不会自动替你解决所有优先级反转问题。

**可提炼的判断规则**
- 在嵌入式实时系统里，内核机制通常只是“最后保险”，不能替代良好的资源分层设计。

### B. Linux 的实时调度把“确定性”落实成预算和策略

**来源**
- sched_setscheduler(2): https://man7.org/linux/man-pages/man2/sched_setscheduler.2.html
- real-time group scheduling: https://docs.kernel.org/6.8/scheduler/sched-rt-group.html

**决策内容**
- Linux 将实时策略、线程优先级和组级 CPU 份额都显式暴露给用户态和系统设计者。

**隐含取舍**
- 好处：能明确表达 determinism 诉求。
- 代价：系统设计者必须承担配置正确性的责任，配置错了就会不稳定。

**可提炼的判断规则**
- 对 Linux 服务来说，实时性不是“开个高优先级”就结束了，而是要配合预算、阻塞控制和系统级验证。

### C. 电力保护以“动作时间”和“协调性”作为关键决策目标

**来源**
- Schneider protection discrimination/timing
- SEL feeder protection documentation

**决策内容**
- 保护装置采用 time-based discrimination、current-based discrimination 等策略来协调上下游设备动作。

**隐含取舍**
- 好处：能把故障隔离得更精准，兼顾 backup protection。
- 代价：保护定值、误差和时延都必须被认真考虑。

**可提炼的判断规则**
- 电力系统嵌入式程序的设计决策必须把“动作时间”和“误动/拒动”同时纳入，不能只考虑功能是否实现。

### D. ISR 到任务的单消费者事件，优先用轻量通知；复杂分发再上队列

**来源**
- FreeRTOS direct-to-task notifications
- FreeRTOS queues
- xQueueSendToFrontFromISR

**决策内容**
- 官方材料明确区分了直达任务通知和队列：前者轻量、适合单消费者，后者更通用、适合消息排队。

**隐含取舍**
- 好处：单消费者路径可以更快、更省 RAM。
- 代价：一旦需要多个消费者或复杂队列语义，就必须回退到 queue 或其他对象。

**可提炼的判断规则**
- 采集链路和中断唤醒路径，不要默认都用 queue；先看是否只有一个真正的处理任务。

### E. Linux 事件循环要把超时和中断纳入设计，不要把阻塞当成黑箱

**来源**
- poll(2)
- epoll_wait(2)
- timerfd_create(2)
- signal(7)

**决策内容**
- poll/epoll 的超时并非绝对精确，且会受 signal 中断；timerfd 可以把周期纳入统一事件循环。

**隐含取舍**
- 好处：模型统一，代码容易收敛。
- 代价：设计者必须明确处理 EINTR、超时漂移和时钟粒度。

**可提炼的判断规则**
- Linux 后台服务若依赖超时做状态推进，就要把时间边界和打断边界写成显式状态。

## 记录格式

- 事件：
- 时间：
- 背景：
- 决策：
- 结果：
- 可信度：一手 / 二手 / 推断
- 可提炼的判断规则：
- 备注：

## 重点关注

- 这次决策的触发条件
- 当时的约束是什么
- 他选了什么、没选什么
- 事后有没有修正
- 这件事能抽象成什么规则
