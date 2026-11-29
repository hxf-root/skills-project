# 09 - 代码审查示例

## 目标

把代码审查清单落到一段具体的伪代码上，演示如何发现问题、如何给出结论。

## 示例：FreeRTOS 采集 + 通信任务

```c
void AcqTask(void *arg)
{
    for (;;)
    {
        Sample s = read_adc();
        xQueueSend(sampleQueue, &s, portMAX_DELAY);
    }
}

void UartIsr(void)
{
    Packet p = read_uart_hw();
    xQueueSendToBack(uartQueue, &p, 0);
}

void NetTask(void *arg)
{
    for (;;)
    {
        Sample s;
        Packet p;

        xQueueReceive(sampleQueue, &s, portMAX_DELAY);
        xQueueReceive(uartQueue, &p, portMAX_DELAY);
        process_and_send(s, p);
    }
}
```

## 审查结论

这段代码的主要问题不是语法，而是**事件语义、阻塞模型和实时边界不清楚**。

### 1. FreeRTOS 检查结果

- [x] 任务优先级是否有明确理由
  - 代码里没有体现优先级分层，无法判断采集与通信谁更关键。
- [ ] 任何可能阻塞的调用是否都设置了超时
  - `xQueueSend(sampleQueue, ..., portMAX_DELAY)` 和 `xQueueReceive(..., portMAX_DELAY)` 都是无限等待。
- [ ] ISR 是否只使用 `FromISR` 族 API
  - `UartIsr()` 里调用了 `xQueueSendToBack()`，这不是 ISR-safe API。
- [ ] ISR 唤醒任务后是否检查了是否需要切换到更高优先级任务
  - 没有。
- [ ] 队列是否会因为生产快于消费而长期堆积
  - `sampleQueue` 没有可见 back-pressure 策略。
- [ ] 是否明确区分单消费者通知和通用排队语义
  - 没有，`sampleQueue` 更像单消费者事件，却被当成 queue 用。
- [ ] 任务栈高水位线是否有监控
  - 未见。
- [ ] 是否启用了栈溢出检查
  - 未见。

### 2. Linux 视角补充

这段代码虽然是 FreeRTOS 风格，但如果把 `NetTask()` 想成 Linux 服务里的事件循环，也会暴露同样的问题：

- 两个输入源都在 `portMAX_DELAY` 上阻塞，状态推进逻辑不明确。
- 没有超时，没有周期推进，没有“超时后怎么恢复”的分支。
- `process_and_send()` 一旦变慢，系统就会开始积压而不是明确降级。

### 3. 电力系统视角补充

- 如果 `Sample` 是保护相关数据，这里没有动作时间预算。
- 如果 `Packet` 是联锁或远方命令，事件没有明确保序和优先级。
- 如果 `sampleQueue` 堆积，现场会看到“动作慢了”，但代码层面没有直接提示这已经是风险。

## 修复建议

### 方案 A：单消费者通知 + 显式状态

如果 `sampleQueue` 只有一个消费者，优先改成 direct-to-task notification 或轻量事件结构。

### 方案 B：统一事件源

把采样事件和 UART 事件都收敛到一个事件模型里：

- 采样事件：覆盖型
- 通信事件：排队型
- 定时事件：周期型

然后由一个任务统一处理，不再用两个无限阻塞的 queue receive 串联状态。

### 方案 C：加超时和降级

如果必须保留两个 queue：

- 给 `xQueueReceive()` 设置有限超时
- 超时后做状态推进或日志记录
- 在积压时丢弃旧采样或进入降级模式

## 这个例子教什么

- `FromISR` 不是细节，是正确性边界
- `portMAX_DELAY` 不是免费午餐，是一个必须解释的设计决定
- 事件语义要先于 API 选择
- 现场问题通常不是“没写对”，而是“没定义清楚”

