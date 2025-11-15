# Content & Abstract
此仓库用于堆放作业



### 作业1 基于Turtle的音画同步轮廓动画播放器（Turtle_Player） [09-29 Turtle ](https://gitee.com/Lynlane/25-python-homework/tree/master/09-29%20Turtle)

 **主要功能** ：播放轮廓动画，同步音声，在内容复杂时进行特殊优化

 **主要技术** ：线程优化，图像处理，坐标转换

 **描述** ：
- 超级Turtle的奇妙发挥。
- 与画面同步的音频！第一次做多线程，很有成就感。
- 性能优化让极复杂画面也难以崩溃。

![运行截图](09-29%20Turtle/res/%E5%9B%BE%E7%89%871.png)


### 作业2 在奇怪地方雕了花的日历 [10-01 Calendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-01%20Calendar)

 **主要功能** ：GUI界面，日历，节假日，天气获取，闰年计算，待办事项

 **主要技术** ：PYQT，API调用，神经网络训练

 **描述** ：
- 雕花在于，用随机梯度下降获得理论上能满足要求的最低精度神经网络`x1 - x2 + 2*x3 >= 1`，完美拟合 `(x1 AND NOT x2) OR x3`逻辑用于闰年判断。理论分析见该作业的 [README.md](10-01%20Calendar/README.md#61-训练目标与网络结构) 。训练代码见 [train.py](10-01%20Calendar/train.py) 。
- 上手了PYQT，虽然还是更熟悉C#的WPF


### 作业3 天文日历 [10-29 AstroCalendar](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在作业2的基础上集成了天文星象图。

**主要技术**：工厂模式的窗口布局管理。

描述：

- 论时间怎么能缺了天文星象呢？ 于是 2023 年写的星盘计算代码有了用武之地。那时刚开始尝试C++以外的语言。
- 本项目提供了**高度模块化的天文计算前后端代码**（`AstroChart.py`、`AstroCalculate.py`）。可轻易集成到其他项目中。
- 节假日与农历日期混合的显示模式参考了Windows11的日历。
- 可以通过 “布局” 修改各种界面组件是否显示，这里用了工厂模式。于是之前看的设计模式也用上了。

![img.png](10-29%20AstroCalendar/res/主界面.png)



### 作业4 简单的 Web 应用 [11-15 Flask_and_Cloud](https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar)

**主要功能**：在pythonanywhere上部署flask框架的账号登入登出与简单数据库

**主要技术**：新技术速通，云服务器部署，flask，网页版本管理，数据库

描述：

- 思考了下，没有上自己的域名。
- 2026年2月15日前可以在 https://lynlane.pythonanywhere.com/ 在线体验。

![登录成功.png](11-15%20Flask_and_Cloud/res/%E7%99%BB%E5%BD%95%E6%88%90%E5%8A%9F.png)





（暂无更多作业）
