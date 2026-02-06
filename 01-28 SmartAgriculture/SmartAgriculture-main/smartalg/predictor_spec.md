# 预测模型规范文档

## 1. 概述

本文档定义了智能农业系统中预测模型的接口规范，旨在确保系统与预测模型之间的解耦和灵活性，使得预测模型可以方便地更换和扩展。

## 2. 模型接口规范

所有预测模型必须实现以下接口方法，以便系统能够正确识别和使用模型。

### 2.1 模型信息获取

#### `get_model_info()`

**功能**：获取模型的基本信息

**返回值**：
```python
dict: {
    "name": str,          # 模型名称
    "description": str,   # 模型描述
    "version": str,       # 模型版本
    "author": str,        # 作者信息
    "type": str           # 模型类型（如time_series_prediction）
}
```

### 2.2 特征支持信息

#### `get_supported_features()`

**功能**：获取模型支持的输入和输出特征

**返回值**：
```python
dict: {
    "input_features": list[str],   # 支持的输入特征列表
    "output_features": list[str]   # 支持的输出特征列表
}
```

#### `get_required_features()`

**功能**：获取模型运行所必需的输入特征

**返回值**：
```python
list[str]: # 必需的输入特征列表
```

### 2.3 模型加载

#### `load_pretrained_model(path)`

**功能**：加载预训练模型

**参数**：
- `path`: str - 模型文件路径

**返回值**：
- `bool`: 加载成功返回True，失败返回False

### 2.4 预测功能

#### `predict(greenhouse_id, last_timestamp=None, target_time=None, smooth_method=None, smooth_params=None)`

**功能**：使用模型进行预测

**参数**：
- `greenhouse_id`: int - 温室ID
- `last_timestamp`: str - 最后一个历史时间戳（可选）
- `target_time`: str - 目标预测时间（可选）
- `smooth_method`: str - 平滑算法名称（可选）
- `smooth_params`: dict - 平滑算法参数（可选）

**返回值**：
- `list[dict]`: 预测结果列表，每个元素包含预测时间和预测值

## 3. 模型实现要求

### 3.1 类名要求

模型主类名称应为`Predictor`或包含`Predictor`后缀，如`FinalGRUPredictor`。

### 3.2 依赖管理

- 模型应尽量减少外部依赖，或在模型内部处理依赖问题
- 对于可选依赖，应提供优雅降级方案

### 3.3 错误处理

- 模型应包含完善的错误处理机制
- 当数据不足或其他原因导致无法预测时，应返回明确的错误信息

### 3.4 日志记录

- 模型应包含适当的日志记录，便于调试和监控
- 日志应包含模型加载、预测过程、错误信息等关键内容

## 4. 模型文件结构

预测模型文件应遵循以下结构：

```
smartalg/
├── <model_name>.py          # 模型实现文件
├── <model_name>_trainer.py  # 模型训练文件（可选）
├── best_<model_name>.pth    # 预训练模型文件（可选）
└── predictor_spec.md        # 模型规范文档
```

## 5. 系统与模型交互流程

1. 系统加载预测模型
2. 系统调用`get_model_info()`获取模型基本信息
3. 系统调用`get_supported_features()`和`get_required_features()`获取模型支持的特征
4. 系统根据模型需要的特征准备数据
5. 系统调用`predict()`方法进行预测
6. 系统根据模型返回的预测结果进行后续处理

## 6. 模型示例

以下是一个简单的模型实现示例：

```python
class SimplePredictor:
    def __init__(self):
        self.model = None
    
    def get_model_info(self):
        return {
            "name": "SimplePredictor",
            "description": "简单的传感器数据预测模型",
            "version": "1.0",
            "author": "SmartAgriculture Team",
            "type": "time_series_prediction"
        }
    
    def get_supported_features(self):
        return {
            "input_features": [
                "air_temperature",
                "air_moisture",
                "light_intensity"
            ],
            "output_features": [
                "air_temperature",
                "air_moisture",
                "light_intensity"
            ]
        }
    
    def get_required_features(self):
        return [
            "air_temperature",
            "air_moisture",
            "light_intensity"
        ]
    
    def load_pretrained_model(self, path):
        # 加载模型实现
        pass
    
    def predict(self, greenhouse_id, last_timestamp=None, target_time=None, smooth_method=None, smooth_params=None):
        # 预测实现
        pass
```

## 7. 模型替换步骤

1. 实现新的预测模型，遵循上述接口规范
2. 在系统中修改模型导入路径
3. 系统会自动识别新模型的接口和功能
4. 无需修改系统其他代码即可使用新模型

## 8. 注意事项

- 模型应保持高性能，避免长时间阻塞系统
- 模型应具有良好的可扩展性，便于后续功能扩展
- 模型应具有良好的可测试性，便于单元测试和集成测试

## 9. 版本更新

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 1.0 | 2026-01-24 | 初始版本 |
