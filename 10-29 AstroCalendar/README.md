# AstroCalendar - 天文日历

## 项目简介

AstroCalendar是一个结合了天文计算和日历及笔记功能的Python桌面应用，基于PyQt5构建。该应用提供了日历功能、天体位置计算、星盘绘制、笔记管理等功能，支持单星盘和行运盘（transit chart）的展示。

此外，本项目提供了高度模块化的天文计算前后端代码（`AstroChart.py`、`AstroCalculate.py`）。可轻易集成到其他项目中。

本项目的 gitee 地址：https://gitee.com/Lynlane/25-python-homework/tree/master/10-29%20AstroCalendar

## 项目结构

```
10-29 AstroCalendar/
├── AstroCalculate.py    # 天文计算后端模块
├── AstroChart.py        # 星盘绘制组件
├── AstroCalendar.py     # 主应用程序和UI界面
├── requirements.txt     # 项目依赖
└── todo_list.txt        # 待办事项列表
```

## 核心模块介绍

API 文档见 [API文档.md](API%E6%96%87%E6%A1%A3.md)。

![架构图.png](res/%E6%9E%B6%E6%9E%84%E5%9B%BE.png)

### 1. AstroCalculate.py

天文计算后端模块，基于astropy和pyswisseph库实现星体位置和宫位计算功能。

**主要功能：**
- 计算行星位置和逆行状态
- 计算宫位、上升点和中天
- 支持多种宫位系统（Placidus、Koch、Equal等）
- 提供单星盘和行运盘计算

**核心类：** `AstroCalculator`

```python
from AstroCalculate import AstroCalculator

# 初始化计算器（纬度、经度、宫位系统）
calc = AstroCalculator(lat=34.6197, lon=112.454, house_system='Placidus')

# 计算单星盘
chart_data = calc.calculate_chart('2000-01-01 12:00')

# 计算行运盘（本命盘+行运盘）
radix_data, transit_data = calc.calculate_transit_chart('1990-01-01 12:00', '2024-01-01 12:00')
```

### 2. AstroChart.py

星盘绘制组件，基于PyQt5实现的可视化模块，支持绘制各种星盘图表。

**主要功能：**
- 绘制黄道十二宫和星座符号
- 绘制行星位置和逆行标记
- 绘制宫位和宫位分隔线
- 绘制相位连线（合相、六分相、四分相、三分相、对分相）
- 支持单星盘和行运盘（双星盘）模式

**核心类：** `AstroChart`

```python
from AstroChart import AstroChart

# 创建星盘图表组件
chart = AstroChart(radix_data, transit_data, parent_widget)

# 更新星盘数据
chart.set_data(new_radix_data, new_transit_data)

# 设置相位显示参数
chart.set_aspect_settings(enabled=True, orb=3.0)
```

### 3. AstroCalendar.py

主应用程序文件，实现了基于PyQt5的用户界面和应用逻辑。

**主要功能：**
- 日历视图和功能
- 农历信息显示
- 节假日管理
- 集成天文计算和星盘展示功能
- 用户配置和交互

**核心类和组件：**
- 主窗口和UI组件
- 日历视图实现
- 节假日管理类 `HolidayManager`
- 农历信息处理工具

## 技术栈

- **编程语言**: Python 3
- **GUI框架**: PyQt5
- **天文计算**: astropy, pyswisseph
- **数据处理**: numpy
- **网络请求**: requests
- **解析工具**: beautifulsoup4

## 安装与配置

### 环境要求

- Python 3.7+
- 依赖库（见requirements.txt）

### 安装步骤

1. 克隆或下载项目代码
2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 运行应用：

```bash
python AstroCalendar.py
```

## 使用指南

完整使用指南见[使用指南.md](%E4%BD%BF%E7%94%A8%E6%8C%87%E5%8D%97.md)。

### 基本操作

1. **运行应用**：启动AstroCalendar.py
2. **切换日期**：使用日历控件选择不同日期
3. **查看星盘**：选择日期后可以查看当天的天文星盘
4. **设置位置**：可以在设置中更新观测位置的经纬度
5. **选择宫位系统**：支持多种宫位计算系统

### 高级功能

1. **行运盘计算**：设置本命盘时间和行运时间，查看行运影响
2. **相位分析**：可以开启/关闭相位显示，调整相位容许度
3. **农历信息**：应用显示公历和农历日期
4. **节假日查询**：自动获取和显示节假日信息

### 运行截图
默认显示界面。

![主界面.png](res/%E4%B8%BB%E7%95%8C%E9%9D%A2.png)

待办/笔记组件，如果有内容将与日历显示联动。

![img.png](res/待办.png)

天文组件，同时支持双层与单层天象状态显示。

![天文.png](res/%E5%A4%A9%E6%96%87.png)

可通过菜单栏的 `布局` 修改界面组件显示状态。

![布局菜单.png](res/%E5%B8%83%E5%B1%80%E8%8F%9C%E5%8D%95.png)


##### 作业要求的其他功能

当前年份如果是闰年，将会显示为闰年。

![闰年.png](res/%E9%97%B0%E5%B9%B4.png)


另一些功能被置于菜单栏的 `其他功能` 中：

![其他功能菜单.png](res/%E5%85%B6%E4%BB%96%E5%8A%9F%E8%83%BD%E8%8F%9C%E5%8D%95.png)

日期差值计算。

![日期差值计算](res/日期差值计算.png)

实时天气，依据选择的城市。

![img.png](res/天气.png)

## 开发指南

### 模块间交互

![架构图.png](res/%E6%9E%B6%E6%9E%84%E5%9B%BE.png)

1. **数据流向**：
   - AstroCalendar → AstroCalculate: 请求天文计算
   - AstroCalculate → AstroChart: 提供计算结果数据
   - AstroChart: 绘制星盘并显示在UI中

2. **数据格式**：
   - 星盘数据字典格式：
     ```python
     {
         "planets": [
             {"name": "太阳", "longitude": 120.5, "retrograde": False},  # 更多行星...
         ],
         "houses": [
             {"number": 1, "longitude": 30.2},  # 更多宫位...
         ],
         "ascendant": 30.2,
         "midheaven": 120.5
     }
     ```

### 扩展建议
 
- 增加更多天文计算功能（如恒星位置、小行星等）
- 添加导出和分享功能
- 实现星盘解读助手功能
- 增加更多星盘类型支持（比较盘、组合盘等）
- 集成AI助手，降低操作成本


## 许可证

MIT 许可。

## 贡献指南

欢迎贡献代码、报告问题或提出建议！请遵循以下步骤：

1. Fork项目仓库
2. 创建您的特性分支
3. 提交您的更改
4. 推送到分支
5. 提交Pull Request
