# 07 - 故障案例与排障笔记

## 目标

记录更贴近代码和现场的故障模式、排障顺序和修复判断。

## 第一批研究笔记

### A. FreeRTOS：队列满、阻塞和 ISR 唤醒经常是“看起来没坏，其实卡住了”的根因

**来源**
- FreeRTOS queues: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/01-Queues
- xQueueSendToFrontFromISR: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/08-xQueueSendToFrontFromISR
- FreeRTOS stack usage and stack overflow checking: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/09-Memory-management/02-Stack-usage-and-stack-overflow-checking

**故障模式**
- 生产者任务持续写入队列，消费者任务处理速度不足，队列写满后生产者进入 Blocked。
- 从 ISR 往队列写消息时没有使用 `FromISR` API，或者没有正确处理 `pxHigherPriorityTaskWoken`。
- 栈接近耗尽时，系统可能不是立刻崩溃，而是表现为随机异常、奇怪卡顿或不稳定。

**排障顺序**
1. 看队列长度、满队列次数和阻塞时长
2. 看消费者任务优先级是否足够高
3. 看 ISR 中是否使用了正确的 API 族
4. 看任务栈高水位线是否接近危险区
5. 看是否存在多任务共用一个队列而语义不清

**修复倾向**
- 单消费者唤醒优先考虑 direct-to-task notification
- 需要排队语义再用 queue
- 关键任务优先做 back-pressure 和优先级分层

**对主题 Skill 的含义**
- 代码评审时要先问“事件积压会不会把系统拖死”，而不是只看队列代码是否能编译通过。

### B. FreeRTOS：多对象阻塞通常是集成遗留信号，而不是优雅设计

**来源**
- Blocking on Multiple RTOS Objects: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/10-Blocking-on-multiple-RTOS-objects

**故障模式**
- 一个任务同时要等多个队列/信号量，导致逻辑复杂、响应时间不可控、调试困难。

**排障顺序**
1. 确认是不是必须同时等待多个对象
2. 判断是否能改成单队列或统一事件结构
3. 检查 queue set 是否只是把问题包装得更复杂

**修复倾向**
- 如果不是遗留集成需求，优先重构成单消费者、单事件源或统一调度源

**对主题 Skill 的含义**
- 看到多对象阻塞，默认先怀疑架构，而不是先怀疑 API。

### C. Linux：`epoll` / `poll` 的“超时”不是精确的时间承诺，`EINTR` 也不是异常分支

**来源**
- epoll_wait(2): https://www.man7.org/linux/man-pages/man2/epoll_wait.2.html
- poll(2): https://man7.org/linux/man-pages/man2/poll.2.html
- timerfd_create(2): https://man7.org/linux/man-pages/man2/timerfd_create.2.html
- signal(7): https://man7.org/linux/man-pages/man7/signal.7.html

**故障模式**
- 服务看起来“偶尔卡住”或“偶尔超时”，实际上是 `EINTR`、调度延迟或超时粒度导致的。
- 周期任务写成 `poll/epoll` 超时轮询后，实际周期会漂移。

**排障顺序**
1. 区分超时返回、EINTR 返回和真实 I/O 就绪
2. 看时间源是否统一，是否混用了多个 clock
3. 看 signal 是否在打断事件循环
4. 看是否应该把周期推进交给 `timerfd`

**修复倾向**
- 把“等待事件”和“推进周期”拆开
- 对超时和 EINTR 都写明确的状态迁移

**对主题 Skill 的含义**
- Linux 服务的排障，不能只看是不是阻塞，而要看“阻塞、打断、超时”三者的语义边界。

### D. Linux：互斥锁和死锁不是抽象风险，返回值和 robust 行为必须被设计进去

**来源**
- pthread_mutex_lock(3p): https://www.man7.org/linux/man-pages/man3/pthread_mutex_lock.3p.html
- futex(2): https://man7.org/linux/man-pages/man2/futex.2.html

**故障模式**
- 线程互相等待造成死锁。
- robust mutex 场景下，锁的前任持有者异常退出后，新的持有者必须接手不一致状态。

**排障顺序**
1. 看是否存在锁顺序不一致
2. 看是否存在长临界区
3. 看是否存在锁内调用阻塞 I/O
4. 看返回值是否被完整检查

**修复倾向**
- 尽量缩短持锁时间
- 统一锁顺序
- 关键路径避免锁内阻塞

**对主题 Skill 的含义**
- Linux 侧“加锁”不是动作完成，而是“获得了一个需要额外处理的状态”。

### E. IEC 61850：GOOSE 排障最怕把发布/订阅/诊断混成一团

**来源**
- Testing and Troubleshooting IEC 61850: https://selinc.com/api/download/7348/?lang=en
- IEC 61850 MMS File Services Available From SEL: https://selinc.com/company/news/116515/

**故障模式**
- GOOSE 发布到了，但订阅方没收到，或者 IO 映射不对。
- 文档/配置文件不一致，导致现场测试和预期逻辑错位。
- 现场看起来像“通信故障”，本质是配置、订阅、测试集不一致。

**排障顺序**
1. 确认发布方是否真的发出报文
2. 确认订阅方是否在正确 VLAN / 接口 / 映射上
3. 对照 CID/SCD 和现场配置
4. 看诊断报表里的 message label、IO 映射和对象名

**修复倾向**
- 发布、订阅、测试、诊断分离
- 任何 IEC 61850 问题都先做配置一致性校验

**对主题 Skill 的含义**
- 这类问题的排障不是“看一眼网络”，而是“验证配置、报文、订阅和现场对象的一致性”。

## 记录格式

- 现象：
- 环境：
- 触发条件：
- 初步判断：
- 排障步骤：
- 修复结果：
- 备注：

## 重点关注

- 哪个现象是表象，哪个才是根因
- 哪些信号可以作为“先验定位点”
- 哪些修复只是掩盖问题
- 哪些问题必须回到设计层面

