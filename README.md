

此仓库用于堆放 Python 课的作业。
- 会将当时感兴趣的技术顺便用在项目中。
- 纯粹 AI coding，不亲手写一行代码。

# 目录

按时间顺序排列。


### #1 基于Turtle的音画同步轮廓动画播放器 [09-29 Turtle ](https://gitee.com/Lynlane/25-python-homework/tree/master/09-29%20Turtle)

 **主要功能** ：播放有声轮廓动画，并支持在内容复杂时进行特殊优化

 **主要技术** ：音频解析，图像处理，坐标转换

 **描述** ：
- 提取输入视频的边缘，变换为Turtle绘制步骤。
- 音画分不同线程但音画同步。
- 没有参考最新或更专业的实现，可能重复造轮子。

![alt text](<09-29 Turtle/res/图示1.png>)


### #2 在奇怪地方雕了花的日历 [10-01 Calendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-01%20Calendar)

 **主要功能** ：GUI界面，日历，节假日，天气获取，闰年计算，待办事项

 **主要技术** ：PYQT，API调用，神经网络训练

 **描述** ：
- 尝试了下最近学的AI，用随机梯度下降获得表达式`x1 - x2 + 2*x3 >= 1`，等效于 `(x1 AND NOT x2) OR x3`，用于闰年判断，详见 [README.md](10-01%20Calendar/README.md#61-训练目标与网络结构) 和 [train.py](10-01%20Calendar/train.py) 。
- 上面的尝试反而增加了计算成本。

### #3 天文星象图 [10-29 AstroCalendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在作业2的基础上集成了天文星象图。

**主要技术**：设计模式思想，计算库。

描述：

- 以“天文星象是最初的时间标志”为故事，把 2023 年写的天文计算代码加入了日历。
- 本项目提供了**高度模块化的天文计算前后端代码**（`AstroChart.py`、`AstroCalculate.py`）。可轻易集成到其他项目中。
- 可以通过 “布局” 修改各种界面组件是否显示，这里用了工厂模式。
- 没怎么注意UI所以看起来不好看。

![alt text](<10-29 AstroCalendar/res/架构图.png>)


### #4 云服务器上的 Web 应用 [11-15 Flask_and_Cloud](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在pythonanywhere上部署flask框架的账号登入登出与简单数据库。

**主要技术**：云服务器部署，flask，git用于网站开发，数据库

描述：

- 简单的登录界面与用户管理系统。
- 2026年2月15日前可以在 https://lynlane.pythonanywhere.com/ 在线体验。

![登录成功.png](11-15%20Flask_and_Cloud/res/%E7%99%BB%E5%BD%95%E6%88%90%E5%8A%9F.png)


### #5 RWKV 的 state 微调与推理 [01-17 RWKV](https://gitee.com/Lynlane/25-python-homework/tree/master/01-17%20RWKV/neko-chat-rwkv-chat)

**主要功能**：实现了RWKV模型的state微调，并搭建推理后端和交互前端。

**主要技术**：RWKV，微调，推理

描述：

- 通过state微调改变RWKV语言风格，体验了类似于梯度下降用于提示词微调的清新感。
- 搭建了对该模型来说定制的推理后端，弥补小模型的缺陷。
- 简易的对话历史管理。
- 为尝试新技术而开发的简易聊天应用原型，细节完成度较低，且实用性不足。

![alt text](<01-17 RWKV/260210python课设.drawio.svg>)

### #6 多步批量 Function Call 智能体与智慧果园系统 [01-28 SmartAgriculture](https://gitee.com/Lynlane/25-python-homework/tree/master/01-28%20SmartAgriculture)

**主要功能**：智能助手，智慧果园系统。

**主要技术**：智能体及其工具实现

描述：

- 实现了**智能体及其工具**，与用户权限系统、传感器数据系统、设备控制系统等进行稳定交互。支持**多步**和**批量**调用工具。详细介绍见[实验报告.md](<01-28 SmartAgriculture/SmartAgriculture-main/doc/实验报告.md>)。
- 实现了智慧果园系统，包含用户界面、传感器数据显示、基于深度学习和传统统计学的未来数据预测、设备控制界面等。
- 本项目的理想状态应该是全自动化运作，因此还有很大改进空间。

- 系统时序：

![系统时序图](<01-28 SmartAgriculture/SmartAgriculture-main/doc/260205python课设2.drawio.svg>)

- 智能助手核心逻辑（不包含工具实现）：

![智能助手流程](<01-28 SmartAgriculture/SmartAgriculture-main/doc/260205python课设3.drawio.svg>)



---

# 总结

主要使用的 IDE：Trae CN。主要原因是提供了一些还算能用的免费模型，允许随意探索AI工具使用想法，并且对于这些作业项目暂时够用。

心得：
- 重视各种用得上的文档，以文档为开发中心。例如需求文档、测试文档、架构文档、参考文档。
- 用清晰的实现思路与表达能力来支撑目标。如果没有就变异、筛选、遗传。
- 学习的中心从组织个人技能转向组织AI技能。
- 敏捷地搭建原型，高效地对抗熵增。


















