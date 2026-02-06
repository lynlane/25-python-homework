# 前言

如果只按照作业要求来完成，有些无趣；如果总是追求最完善、先进、出色，又会花费很多时间精力，边缘收益很低。而这些项目是在两者之间平衡，最近看到什么技术就顺便用在项目中，并将作业要求改编成连贯的叙事。

实践下来，感觉主要的经验/教训是
- 重视需求分析
- 清晰的实现思路与表达能力
- 与AI工具的配合
- 权衡 Easy 与 Simple
- 多找参考，避免重复造轮子

这学期主要使用的 IDE 是 Trae CN + Doubao，主要原因就是免费……毕竟作为一个学生，没有充裕的资金购买最强力的那些AI工具。而且在良好的调教下，这个暂时也够用了的感觉……

在实现这些项目时，我主要注重于如何编写规则、Skills、工具脚本、知识文档等，以引导和约束AI以生成我想要的内容。经历前期的磨合后，几个小组级别的大作业我一个人几天就完成啦~！



# 内容
### #1 基于Turtle的音画同步轮廓动画播放器（Turtle_Player） [09-29 Turtle ](https://gitee.com/Lynlane/25-python-homework/tree/master/09-29%20Turtle)

 **主要功能** ：播放轮廓动画，同步音声，在内容复杂时进行特殊优化

 **主要技术** ：线程优化，图像处理，坐标转换

 **描述** ：
- 玩 Turtle 像在玩 Scratch，但自由度更高，配置也更繁琐。
- 使用了简单的阈值限制每一帧的绘制复杂度。
- 是与画面同步的音频！第一次做多线程，很有成就感。

![运行截图](09-29%20Turtle/res/%E5%9B%BE%E7%89%871.png)


### #2 在奇怪地方雕了花的日历 [10-01 Calendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-01%20Calendar)

 **主要功能** ：GUI界面，日历，节假日，天气获取，闰年计算，待办事项

 **主要技术** ：PYQT，API调用，神经网络训练

 **描述** ：
- 尝试了下最近学的AI，用随机梯度下降获得表达式`x1 - x2 + 2*x3 >= 1`，等效于 `(x1 AND NOT x2) OR x3`，用于闰年判断，详见 [README.md](10-01%20Calendar/README.md#61-训练目标与网络结构) 和 [train.py](10-01%20Calendar/train.py) 。


### #3 天文星象图 [10-29 AstroCalendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在作业2的基础上集成了天文星象图。

**主要技术**：设计模式思想，计算库。

描述：

- 天文星象是最初的时间标志，于是 把 2023 年写的星盘计算代码加入了日历。
- 本项目提供了**高度模块化的天文计算前后端代码**（`AstroChart.py`、`AstroCalculate.py`）。可轻易集成到其他项目中。
- 可以通过 “布局” 修改各种界面组件是否显示，这里用了工厂模式。

![img.png](10-29%20AstroCalendar/res/主界面.png)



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
- 搭建了对该模型来说定制的推理后端，以弥补小模型的缺陷。
- 简易的对话历史管理。

![前端运行截图](<01-17 RWKV/neko-chat-rwkv-chat/assets/前端_运行截图.png>)


### #6 多步批量 Function Call 智能体与智慧果园系统 [01-28 SmartAgriculture](https://gitee.com/Lynlane/25-python-homework/tree/master/01-28%20SmartAgriculture)

**主要功能**：智能助手，智慧果园系统。

**主要技术**：智能体及其工具实现，数据库系统

描述：

- 实现了**智能体及其工具**，与用户权限系统、传感器数据系统、设备控制系统等进行稳定交互。支持**多步**和**批量**调用工具。详细介绍见[实验报告.md](<01-28 SmartAgriculture/SmartAgriculture-main/doc/实验报告.md>)。
- 实现了智慧果园系统，包含用户界面、传感器数据显示、基于深度学习和传统统计学的未来数据预测、设备控制界面等。

- 系统时序：

![系统时序图](<01-28 SmartAgriculture/SmartAgriculture-main/doc/260205python课设2.drawio.svg>)

- 智能助手：

![智能助手流程](<01-28 SmartAgriculture/SmartAgriculture-main/doc/260205python课设3.drawio.svg>)



---


课程结束~ 项目归档。






















