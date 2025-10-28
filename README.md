# Content & Abstract
此仓库用于堆放作业



### 作业1 基于Turtle的音画同步轮廓动画播放器（Turtle_Player） [09-29 Turtle ](https://gitee.com/Lynlane/25-python-homework/tree/master/09-29%20Turtle)

 **主要功能** ：播放轮廓动画，同步音声，在内容复杂时进行特殊优化

 **主要技术** ：线程优化，图像处理，坐标转换

 **有趣之处** ：
- 超级Turtle的奇妙发挥。应该还没有学生用视频播放器交Turtle作业吧。
- 与画面同步的音频。
- 性能优化让极复杂画面也难以崩溃。

![运行截图](09-29%20Turtle/res/%E5%9B%BE%E7%89%871.png)


### 作业2 在奇怪地方雕了花的日历 [10-01 Calendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-01%20Calendar)

 **主要功能** ：GUI界面，日历，节假日，天气获取，闰年计算，待办事项

 **主要技术** ：PYQT，API调用，神经网络训练

 **有趣之处** ：
- 用随机梯度下降获得理论上能满足要求的最低精度神经网络`x1 - x2 + 2*x3 >= 1`，完美拟合 `(x1 AND NOT x2) OR x3`逻辑用于闰年判断。理论分析见该作业的 [README.md](10-01%20Calendar/README.md#61-训练目标与网络结构) 。训练代码见 [train.py](10-01%20Calendar/train.py) 。
- 试了下PYQT，python确实方便

![运行截图_主界面.png](10-01%20Calendar/res/%E8%BF%90%E8%A1%8C%E6%88%AA%E5%9B%BE_%E4%B8%BB%E7%95%8C%E9%9D%A2.png)


### 作业3 天文日历 [10-29 AstroCalendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在作业2的基础上集成了天文星象图。

**主要技术**：工厂模式的窗口布局管理。

有趣之处：

- 论时间怎么能缺了天文星象呢？ 于是 2023 年写的星盘代码有了用武之地。
- 现在可以通过 “布局” 修改各种界面组件是否显示。

![img.png](10-29%20AstroCalendar/res/主界面.png)


（暂无更多作业）
