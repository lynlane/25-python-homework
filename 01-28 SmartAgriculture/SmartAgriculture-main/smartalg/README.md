# SmartAgriculture SmartAlg 模块

## 目录结构

```
smartalg/
├── server.py            # 主后端服务器，提供API接口
├── flask_models.py      # 数据库模型定义
├── sensor.py            # 传感器管理模块
├── sensor_data.py       # 传感器数据管理模块
├── greenhouse.py        # 温室管理模块
├── farm_product.py      # 农产品管理模块
├── product_cycle.py     # 产品周期管理模块
├── sensor_reader.py     # 传感器数据读取模块
├── smutils.py           # 工具函数模块
├── final_gru_predictor.py # 最终GRU预测模型
├── functioncall/        # FunctionCall功能目录
│   ├── functioncall_handler.py # FunctionCall处理器
│   └── __init__.py
├── dbfile/              # 数据库文件目录
├── uploads/             # 上传文件目录
├── test_images/         # 测试图片目录
├── results/             # 结果目录
├── instance/            # 实例目录
└── *.pth                # 训练好的模型文件
```

## 核心文件说明

### 1. server.py

**功能描述**：主后端服务器，提供完整的API接口

**主要功能**：
- 用户认证系统（注册、登录、权限管理）
- 对话接口（与大模型交互）
- FunctionCall API接口
- WebSocket支持（实时数据传输）
- 传感器数据管理API

**使用方法**：
```bash
python server.py
```

**运行端口**：54311

**关键API端点**：
- `/admin/register` - 用户注册
- `/admin/login` - 用户登录
- `/admin/logout` - 用户登出
- `/chat` - 对话接口
- `/api/functioncall/functions` - 获取可用FunctionCall列表
- `/api/functioncall/execute` - 执行FunctionCall
- `/api/sensordata/history` - 获取历史传感器数据
- `/api/sensordata/realtime` - 获取实时传感器数据

### 2. flask_models.py

**功能描述**：数据库模型定义

**主要模型**：
- `Sensor` - 传感器模型
- `SensorData` - 传感器数据模型
- `Greenhouse` - 温室模型
- `FarmProduct` - 农产品模型
- `ProductCycle` - 产品周期模型
- `User` - 用户模型
- `PestInspection` - 病虫害检测模型

**数据库配置**：
- 默认使用SQLite数据库
- 支持MySQL数据库配置（可在文件中切换）

### 3. sensor.py

**功能描述**：传感器管理模块

**主要功能**：
- 传感器列表获取
- 传感器类型管理
- 传感器创建、更新、删除
- 传感器状态切换

**API端点**：
- `/sensor/listtype` - 获取传感器类型列表
- `/sensor/list` - 获取传感器列表
- `/sensor/insert` - 创建传感器
- `/sensor/update` - 更新传感器
- `/sensor/delete` - 删除传感器
- `/sensor/toggle-status` - 切换传感器状态

### 4. sensor_data.py

**功能描述**：传感器数据管理模块

**主要功能**：
- 历史数据查询
- 实时数据生成
- 数据预测
- 数据平滑处理
- 数据管理（清除、平移）

**API端点**：
- `/api/sensordata/history` - 获取历史数据
- `/api/sensordata/realtime` - 开始实时数据传输
- `/api/sensordata/stop` - 停止实时数据传输
- `/api/sensordata/predict` - 预测传感器数据
- `/api/sensordata/clear` - 清除传感器数据
- `/api/sensordata/move/preview` - 预览数据平移
- `/api/sensordata/move/execute` - 执行数据平移

### 5. greenhouse.py

**功能描述**：温室管理模块

**主要功能**：
- 温室列表获取
- 温室创建、更新、删除

**API端点**：
- `/greenhouse/list` - 获取温室列表
- `/greenhouse/insert` - 创建温室
- `/greenhouse/update` - 更新温室
- `/greenhouse/delete` - 删除温室

### 6. farm_product.py

**功能描述**：农产品管理模块

**主要功能**：
- 农产品列表获取
- 农产品创建、更新、删除

**API端点**：
- `/farmproduct/list` - 获取农产品列表
- `/farmproduct/insert` - 创建农产品
- `/farmproduct/update` - 更新农产品
- `/farmproduct/delete` - 删除农产品

### 7. product_cycle.py

**功能描述**：产品周期管理模块

**主要功能**：
- 产品周期列表获取
- 产品周期创建、更新、删除
- 最新周期时间更新

**API端点**：
- `/productcycle/list` - 获取产品周期列表
- `/productcycle/insert` - 创建产品周期
- `/productcycle/update` - 更新产品周期
- `/productcycle/delete` - 删除产品周期

### 8. sensor_reader.py

**功能描述**：传感器数据读取模块

**主要功能**：
- 模拟传感器数据生成
- 基于物理规律的真实数据生成
- 支持昼夜和季节变化

**核心函数**：
- `random_generate_data()` - 生成随机传感器数据
- `SensorReader` - 传感器数据读取器类

### 9. smutils.py

**功能描述**：工具函数模块

**主要功能**：
- 数据平滑算法（多种滤波方法）
- 数据转换工具
- 历史数据查询
- 常量定义

**支持的平滑算法**：
- 中位滤波
- 移动平均滤波
- 指数平滑
- 高斯滤波
- 低通滤波
- 卡尔曼滤波
- 双边滤波
- 小波去噪
- 加权移动平均

### 10. final_gru_predictor.py

**功能描述**：最终GRU预测模型

**主要功能**：
- 基于GRU的时间序列预测
- 滑动窗口稀疏注意力机制
- 多参数预测
- 模型训练和加载

**核心组件**：
- `FinalGRUPredictor` - GRU预测模型类
- `SparseAttention` - 稀疏注意力机制
- `FinalGRUTrainer` - 模型训练器
- `FinalPredictor` - 预测器接口

### 11. functioncall/functioncall_handler.py

**功能描述**：FunctionCall处理器

**主要功能**：
- 管理可用的FunctionCall
- 根据用户权限过滤FunctionCall
- 执行FunctionCall
- 生成FunctionCall提示词

**支持的FunctionCall**：
- 获取大棚列表
- 获取传感器列表
- 获取传感器数据
- 控制传感器状态
- 管理农产品

## 系统架构

### 数据流程

1. **数据采集**：通过`sensor_reader.py`生成或读取传感器数据
2. **数据存储**：通过`sensor_data.py`将数据存储到数据库
3. **数据处理**：通过`smutils.py`进行数据平滑和处理
4. **数据预测**：通过`final_gru_predictor.py`预测未来数据
5. **API接口**：通过`server.py`提供API接口
6. **用户交互**：通过前端与后端API交互

### 模型预测流程

1. **数据准备**：获取历史传感器数据
2. **数据平滑**：应用平滑算法处理数据
3. **模型预测**：使用GRU模型预测未来数据
4. **参数预测**：预测其他参数（土壤温度、湿度、CO2）
5. **结果返回**：返回预测结果

## 部署指南

### 环境要求

- Python 3.8+
- Flask
- Flask-SQLAlchemy
- PyTorch
- NumPy
- Pandas
- Scikit-learn
- Requests

### 依赖安装

```bash
pip install -r requirements.txt
```

### 启动服务

1. **启动主后端服务**：
```bash
python server.py
```

2. **启动数据库API服务**（可选）：
```bash
python db_api_server.py
```

3. **启动前端开发服务器**：
```bash
# 在frontend目录下
npm run dev
```

## 测试指南

### 数据初始化

```bash
# 生成测试数据
python generate_test_data.py

# 生成历史数据
python generate_historical_data.py

# 生成无噪声数据
python generate_noiseless_data.py
```

### 模型训练

```bash
# 训练GRU模型
python train_gru_model.py

# 训练改进的GRU模型
python train_improved_model.py

# 训练最终模型
python train_final_model.py
```

### API测试

```bash
# 测试所有API
python test_all_apis.py

# 测试传感器API
python test_sensor_api.py

# 测试FunctionCall
python test_functioncall.py
```

## 配置说明

### 数据库配置

在`flask_models.py`中可以切换数据库类型：

```python
# 使用SQLite数据库
app.config['SQLALCHEMY_DATABASE_URI'] = SQLITE_SQLALCHEMY_DATABASE_URI

# 使用MySQL数据库（需要先启动MySQL服务）
# app.config['SQLALCHEMY_DATABASE_URI'] = MYSQL_SQLALCHEMY_DATABASE_URI
```

### 模型配置

训练好的模型文件存储为`.pth`文件，系统会自动加载：
- `best_gru_model_noiseless.pth` - 无噪声数据训练的模型
- `best_gru_model_greenhouse_1.pth` - 大棚1的专用模型

### 传感器配置

传感器配置可以通过API进行管理，支持的传感器类型：
- 空气温度传感器
- 空气湿度传感器
- 土壤温度传感器
- 土壤湿度传感器
- 光照传感器
- 二氧化碳浓度传感器

## 故障排除

### 常见问题

1. **数据库连接失败**：
   - 检查数据库配置
   - 确保SQLite文件路径正确
   - 如需使用MySQL，确保MySQL服务已启动

2. **模型加载失败**：
   - 确保训练好的模型文件存在
   - 检查模型文件路径
   - 重新运行训练脚本生成模型

3. **传感器数据异常**：
   - 检查传感器状态
   - 重新生成测试数据
   - 检查数据生成逻辑

4. **API调用失败**：
   - 确保服务正在运行
   - 检查请求参数格式
   - 检查用户权限

### 日志查看

服务运行时会在控制台输出详细日志，包括：
- API请求日志
- 数据处理日志
- 模型预测日志
- 错误信息

## 扩展开发

### 添加新的API端点

1. 在对应模块文件中添加路由
2. 实现处理函数
3. 更新权限检查逻辑
4. 添加错误处理

### 添加新的预测模型

1. 创建新的预测器类
2. 实现模型训练和预测方法
3. 更新`final_gru_predictor.py`中的接口
4. 测试模型性能

### 添加新的FunctionCall

1. 在`functioncall_handler.py`中添加新的FunctionCall定义
2. 实现执行函数
3. 设置权限级别
4. 更新提示词生成

## 性能优化

1. **数据库优化**：
   - 使用索引加速查询
   - 批量操作减少数据库交互
   - 定期清理过期数据

2. **模型优化**：
   - 模型量化减少内存使用
   - 批处理加速预测
   - 缓存预测结果

3. **API优化**：
   - 使用异步处理
   - 合理的缓存策略
   - 限流保护

4. **代码优化**：
   - 减少冗余代码
   - 优化算法复杂度
   - 使用并行处理

## 安全措施

1. **用户认证**：
   - 密码哈希存储
   - 会话管理
   - 权限控制

2. **API安全**：
   - 请求参数验证
   - 防止SQL注入
   - 防止XSS攻击

3. **数据安全**：
   - 敏感数据加密
   - 访问控制
   - 数据备份

## 版本信息

- **版本**：1.0.0
- **开发团队**：SmartAgriculture Team
- **最后更新**：2026-02-05

## 联系我们

如有问题或建议，请联系开发团队。
