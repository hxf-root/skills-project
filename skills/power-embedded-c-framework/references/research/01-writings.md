# 01 - 著作与系统性长文

## 目标

记录书籍、长文、论文、博客和其他系统性材料。

## 第一批研究笔记

### A. FreeRTOS 的调度、互斥和栈是“硬约束”而不是建议

**来源**
- FreeRTOS task priorities: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/01-Tasks-and-co-routines/03-Task-priorities
- FreeRTOS mutexes: https://freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/04-Mutexes
- FreeRTOS stack usage and stack overflow checking: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/09-Memory-management/02-Stack-usage-and-stack-overflow-checking

**关键观察**
- 任务优先级是明确离散的区间，低数字代表低优先级，idle 任务优先级为 0。
- 同优先级任务可以时间片轮转，但这依赖配置，不应被当成默认确定性保障。
- mutex 具备优先级继承，但官方明确指出这不能从根本上消除优先级反转，硬实时系统应尽量避免让它发生。
- 栈溢出是常见的不稳定来源，FreeRTOS 专门提供了栈检测和高水位线 API。

**对主题 Skill 的含义**
- FreeRTOS 代码审查第一眼要看优先级、阻塞点、栈和资源占用，而不是先看算法细节。
- 主题 Skill 里应该把“任务/队列/互斥/栈”当成安全边界来描述。

### B. Linux 实时调度的核心不是“更快”，而是“固定预算”和“可预期”

**来源**
- sched_setscheduler(2): https://man7.org/linux/man-pages/man2/sched_setscheduler.2.html
- sched_setscheduler(3p): https://man7.org/linux/man-pages/man3/sched_setscheduler.3p.html
- sched(7): https://man7.org/linux/man-pages/man7/sched.7.html
- Real-Time group scheduling: https://docs.kernel.org/6.8/scheduler/sched-rt-group.html
- Real-time preemption: https://www.kernel.org/doc/html/latest/core-api/real-time/index.html

**关键观察**
- Linux 把 `SCHED_FIFO` 和 `SCHED_RR` 作为实时调度策略，优先级范围受系统接口控制。
- 实时调度不仅是线程优先级，还涉及组级 CPU 预算分配；内核文档明确强调 fixed portion of CPU time。
- 内核实时文档和 RT group scheduling 文档都在强调：错误配置会让系统不稳定。
- PREEMPT_RT 相关文档把调度、线程化中断、锁和优先级继承都放进实时语境里。

**对主题 Skill 的含义**
- Linux 侧不能只写“线程优先级更高”，要把 CPU 预算、阻塞、实时锁和系统稳定性一起描述。
- 主题 Skill 需要把“实时 = 资源预算 + 时间确定性”写成默认认知。

### C. 电力系统保护逻辑的核心是“协调”和“动作时间”

**来源**
- Schneider Electric protection discrimination/timing: https://www.productinfo.schneider-electric.com/advc-operationsmanual/pkr39809_advc_operations-manual/English/BM_ADVC3%20Operations%20Manual_0000999204.xml/%24/TPC_ADVC3_OM_ProtectionDiscrimination_TimingCPT_0001012708
- SEL feeder protection documentation: https://selinc.com/products/751/docs/
- SEL deterministic communications for protection applications: https://selinc.com/api/download/bltc7129fcc3de524db/?lang=fr

**关键观察**
- 保护配合明确依赖 pickup 到 trip 的时间延迟，且时间协调是保护系统设计的一部分。
- 保护函数的准确性会受到电流互感器等测量链路影响，资料明确区分 relay function 与 CT accuracy。
- SEL 文档生态把 IEC 61850、DNP3、RSTP responsiveness、vector shift、arc-flash 等都放在保护应用语境中，说明“通信 + 保护 + 响应性”是联动问题。

**对主题 Skill 的含义**
- 主题 Skill 不能只谈软件结构，还必须把故障清除时间、测量链路误差、网络响应性纳入设计视角。
- 对电力系统场景，`C` 代码的正确性只是底线，真正关键的是保护动作的时序正确性。

### D. FreeRTOS 的事件传递有“单消费者低开销”与“通用排队”两种典型模式

**来源**
- FreeRTOS direct-to-task notifications: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/03-Direct-to-task-notifications/01-Task-notifications
- FreeRTOS queues: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/01-Queues
- xQueueSendToFrontFromISR: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/08-xQueueSendToFrontFromISR

**关键观察**
- 直达任务通知是直接发给某个任务的事件，适合 ISR 唤醒单个处理任务。
- 官方明确指出通知机制比中间对象更轻量，内存占用更低，唤醒更快，但前提是只有一个接收者。
- 队列是 FreeRTOS 的主要任务间通信方式，也支持任务和中断之间通信。
- 从 ISR 往队列发送时必须使用 `FromISR` 族 API，并检查是否唤醒更高优先级任务。

**对主题 Skill 的含义**
- 主题 Skill 里应该把“一个事件由谁消费”放在接口设计前面，而不是默认都用 queue。
- 对采集/中断类路径，单消费者事件优先考虑 notification，多消费者或消息保序再考虑 queue。

### E. Linux 的事件循环和超时机制明确暴露了信号中断与时间精度边界

**来源**
- epoll_wait(2): https://www.man7.org/linux/man-pages/man2/epoll_wait.2.html
- poll(2): https://man7.org/linux/man-pages/man2/poll.2.html
- timerfd_create(2): https://man7.org/linux/man-pages/man2/timerfd_create.2.html
- signal(7): https://man7.org/linux/man-pages/man7/signal.7.html

**关键观察**
- `poll()` 和 `epoll_wait()` 都明确说明：超时会受系统时钟粒度和调度延迟影响，可能有轻微超出。
- `poll()` / `epoll_wait()` 都会被信号打断，返回路径必须考虑 `EINTR`。
- `timerfd` 可以被 `select/poll/epoll` 统一监控，适合把周期任务纳入事件循环。
- `signal(7)` 明确区分标准信号和实时信号，说明 Linux 侧事件处理不能忽略 signal 语义。

**对主题 Skill 的含义**
- Linux 下的通信和采集服务，不能只写“等事件”，要把超时、信号、延迟和时间源精度写入设计。
- 主题 Skill 需要提醒用户：事件驱动不是免维护的，边界条件必须显式处理。

## 记录格式

- 标题：
- 作者：
- 日期：
- 来源：
- 可信度：一手 / 二手 / 推断
- 核心观点：
- 可用于主题 Skill 的结论：
- 备注：

## 重点关注

- 书名或文章标题
- 解决了什么工程问题
- 重复出现的判断标准
- 明确反对的做法
- 与 FreeRTOS / Linux / 电力系统直接相关的例子
