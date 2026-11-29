# 02 - 对话与访谈

## 目标

记录播客、长视频、访谈、演讲问答和即兴表达。

## 第一批研究笔记

### A. 公开课程/应用指南显示，电力保护工程师的“对话”是以设置、试验和故障类型识别来组织的

**来源**
- APP T400L course page: https://selinc.com/selu/courses/app/t400l/
- SEL-751 documentation: https://selinc.com/products/751/docs/
- Schneider P3 relay installation guide page: https://www.productinfo.schneider-electric.com/ecofit_sepam_20_40_series_with_powerlogic_p3_ig/ecofit_sepam-20-40-series_with_powerlogic_p3_ig/English/JYT8754702%E2%80%9300%20Sepam%20Easergy%20P3_0000761559.xml/%24/P3_EasergyP3ProtectionRelayCPT_0000764507

**关键观察**
- 公开课程大纲强调 setting guidelines、fault-type identification logic、incremental quantities、testing relay behavior。
- 文档目录中大量出现 interoperability、conformance、configuration guide、testing material，说明该领域的交流习惯是“围绕设置和验证展开”。
- 这类材料不像软件社区那样先讲抽象架构，而是先讲配置、接线、试验、保护逻辑和兼容性。

**可信度说明**
- 这批材料不是传统意义上的访谈转写，因此只能作为“公开讲解/应用导向表达”的近似样本，可信度中等。

**对主题 Skill 的含义**
- 主题 Skill 在回答时应该优先给出可配置、可测试、可复现的建议，而不是纯概念讨论。
- 如果用户问的是现场问题，回答要像工程师在试验台前沟通，而不是像论文摘要。

### B. Linux 和 FreeRTOS 的“问答语气”也非常工程化

**来源**
- FreeRTOS official docs pages listed above
- Linux man pages and kernel docs listed above

**关键观察**
- 官方材料很少用空泛的建议，而是直接说明政策、约束、返回值、错误条件和警告。
- 这种表达方式适合主题 Skill：先定条件，再给动作，再给失败模式。

**对主题 Skill 的含义**
- 后续蒸馏出来的回答风格，不要追求“像聊天”，要追求“像工程回答”。

### C. IEC 61850 / GOOSE 的材料把“对话”变成了现场测试和订阅发布

**来源**
- IEC 61850 MMS File Services Available From SEL: https://selinc.com/company/news/116515/
- Testing and Troubleshooting IEC 61850: https://selinc.com/api/download/7348/?lang=en
- SEL-851 documentation and related IEC 61850 materials: https://selinc.com/products/851/docs/

**关键观察**
- 这类材料里，沟通重点不是“讲理念”，而是“发布什么、订阅什么、怎么测、怎么配、怎么验证”。
- GOOSE / MMS 相关内容经常与测试集、CID/SCD 文件、订阅、发布和 IO 映射一起出现。

**对主题 Skill 的含义**
- 对电力系统通信问题，回答应该优先给“谁发、谁收、超时怎么处理、测试怎么做”。
- 不要把 IEC 61850 仅仅说成一个协议名，它本质上是配置、互操作和测试的组合问题。

## 记录格式

- 标题：
- 场景：
- 时间：
- 来源：
- 可信度：一手 / 二手 / 推断
- 原话要点：
- 体现的思维方式：
- 备注：

## 重点关注

- 他怎么回答追问
- 他什么时候会改口或补条件
- 他如何解释故障、风险和取舍
- 是否会提到现场约束
- 是否会把抽象原则落回实际系统
