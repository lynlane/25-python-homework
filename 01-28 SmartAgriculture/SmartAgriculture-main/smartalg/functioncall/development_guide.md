# FunctionCall 开发规范与说明文档

## 1. 概述

FunctionCall 是一个用于智能农业系统的函数调用框架，允许通过统一的接口执行各种系统操作，如页面跳转、传感器管理、大棚管理、用户审批等。

## 2. 目录结构

```
smartalg/
└── functioncall/
    ├── __init__.py              # 模块初始化文件
    ├── functioncall_handler.py   # FunctionCall 核心处理器
    └── development_guide.md      # 开发规范与说明文档
```

## 3. 核心组件

### 3.1 FunctionCallHandler 类

`FunctionCallHandler` 是 FunctionCall 系统的核心类，负责管理和执行所有的函数调用。

**主要功能：**
- 管理可用的 functioncall 列表
- 执行 functioncall 并返回结果
- 提供标准化的错误处理

**关键方法：**
- `get_available_functions()`: 获取所有可用的 functioncall 列表
- `execute_function(function_name, arguments)`: 执行指定的 functioncall

## 4. 支持的 FunctionCall

### 4.1 页面跳转

**功能：** 导航到指定页面

**参数：**
- `page`: 目标页面名称，如 `dashboard`、`sensors`、`greenhouses` 等
- `params`: 页面参数（可选）

**示例：**
```json
{
  "function": "navigate_page",
  "arguments": {
    "page": "dashboard",
    "params": {"tab": "overview"}
  }
}
```

### 4.2 传感器管理

**功能：** 管理传感器（增删改查）

**参数：**
- `action`: 操作类型，可选值：`add`、`delete`、`update`、`get`
- `sensor_id`: 传感器ID（删除、更新、获取单个传感器操作时需要）
- `sensor_data`: 传感器数据（添加、更新、批量查询操作时需要）
  - **批量查询时必填参数**：
    - `greenhouse_id`: 大棚ID
  - **批量查询时可选参数**：
    - `sensor_type`: 传感器类型
    - `status`: 传感器状态（0=关闭，1=开启）
    - `name`: 传感器名称（支持模糊搜索）
    - `position`: 传感器位置（支持模糊搜索）

**示例：**

1. **添加传感器：**
```json
{
  "function": "manage_sensor",
  "arguments": {
    "action": "add",
    "sensor_data": {
      "name": "空气温度传感器",
      "sensor_type": "空气温度传感器",
      "position": "大棚中央",
      "greenhouse_id": 1,
      "alert_threshold": 35.0
    }
  }
}
```

2. **获取单个传感器：**
```json
{
  "function": "manage_sensor",
  "arguments": {
    "action": "get",
    "sensor_id": 1
  }
}
```

3. **批量查询传感器（按大棚筛选）：**
```json
{
  "function": "manage_sensor",
  "arguments": {
    "action": "get",
    "sensor_data": {
      "greenhouse_id": 1
    }
  }
}
```

4. **批量查询传感器（带多个筛选条件）：**
```json
{
  "function": "manage_sensor",
  "arguments": {
    "action": "get",
    "sensor_data": {
      "greenhouse_id": 1,
      "sensor_type": "空气温度传感器",
      "status": 1,
      "name": "温度"
    }
  }
}
```

### 4.3 大棚管理

**功能：** 管理大棚（增删改查）

**参数：**
- `action`: 操作类型，可选值：`add`、`delete`、`update`、`get`
- `greenhouse_id`: 大棚ID（删除、更新、获取操作时需要）
- `greenhouse_data`: 大棚数据（添加、更新操作时需要）

**示例：**
```json
{
  "function": "manage_greenhouse",
  "arguments": {
    "action": "add",
    "greenhouse_data": {
      "name": "西部三号温室"
    }
  }
}
```

### 4.4 用户审批

**功能：** 审批用户注册

**参数：**
- `user_id`: 用户ID
- `approve`: 是否批准

**示例：**
```json
{
  "function": "approve_user",
  "arguments": {
    "user_id": 1,
    "approve": true
  }
}
```

### 4.5 数据时间范围选择

**功能：** 选择数据时间范围

**参数：**
- `start_time`: 开始时间，格式：`YYYY-MM-DD HH:MM:SS`
- `end_time`: 结束时间，格式：`YYYY-MM-DD HH:MM:SS`
- `data_type`: 数据类型，可选值：`sensor`、`prediction`、`all`（默认）

**示例：**
```json
{
  "function": "select_data_range",
  "arguments": {
    "start_time": "2023-01-01 00:00:00",
    "end_time": "2023-01-02 00:00:00",
    "data_type": "all"
  }
}
```

### 4.6 预测功能开关

**功能：** 开启或关闭预测功能

**参数：**
- `enabled`: 是否开启预测
- `greenhouse_id`: 大棚ID（可选）

**示例：**
```json
{
  "function": "toggle_prediction",
  "arguments": {
    "enabled": true,
    "greenhouse_id": 1
  }
}
```

### 4.7 农作物管理

**功能：** 管理农作物（增删改查）

**参数：**
- `action`: 操作类型，可选值：`add`、`delete`、`update`、`get`
- `crop_id`: 农作物ID（删除、更新、获取操作时需要）
- `crop_data`: 农作物数据（添加、更新操作时需要）

**示例：**
```json
{
  "function": "manage_crop",
  "arguments": {
    "action": "add",
    "crop_data": {
      "name": "胡萝卜",
      "greenhouse_id": 1
    }
  }
}
```

### 4.8 农作物生产周期管理

**功能：** 管理农作物生产周期（增删改查）

**参数：**
- `action`: 操作类型，可选值：`add`、`delete`、`update`、`get`
- `cycle_id`: 生产周期ID（删除、更新、获取操作时需要）
- `cycle_data`: 生产周期数据（添加、更新操作时需要）

**示例：**
```json
{
  "function": "manage_crop_cycle",
  "arguments": {
    "action": "add",
    "cycle_data": {
      "farmproduct_id": 1,
      "cycle_name": "播种",
      "date": "2023-03-01"
    }
  }
}
```

## 5. API 接口

### 5.1 获取可用的 FunctionCall 列表

**URL:** `/api/functioncall/functions`
**方法:** GET
**返回:** 所有可用的 functioncall 列表

**响应示例：**
```json
{
  "code": 200,
  "message": "获取functioncall列表成功",
  "data": {
    "navigate_page": {
      "description": "导航到指定页面",
      "parameters": {
        "type": "object",
        "properties": {
          "page": {
            "type": "string",
            "description": "目标页面名称，如dashboard、sensors、greenhouses等"
          },
          "params": {
            "type": "object",
            "description": "页面参数，可选"
          }
        },
        "required": ["page"]
      }
    },
    // 其他 functioncall...
  }
}
```

### 5.2 执行 FunctionCall

**URL:** `/api/functioncall/execute`
**方法:** POST
**参数:**
- `function`: 函数名称
- `arguments`: 函数参数

**请求示例：**
```json
{
  "function": "navigate_page",
  "arguments": {
    "page": "dashboard"
  }
}
```

**响应示例：**
```json
{
  "code": 200,
  "message": "执行成功",
  "data": {
    "success": true,
    "result": {
      "page": "dashboard",
      "params": null,
      "url": "/dashboard"
    }
  }
}
```

## 6. 开发规范

### 6.1 新增 FunctionCall 规范

1. **命名规范：**
   - 函数名使用小写字母和下划线组合
   - 函数名应清晰表达功能，如 `navigate_page`、`manage_sensor`

2. **参数规范：**
   - 参数名使用小写字母和下划线组合
   - 必须提供参数类型和描述
   - 明确必填参数和可选参数

3. **实现规范：**
   - 在 `functioncall_handler.py` 中添加新函数
   - 在 `FunctionCallHandler.__init__` 中注册新函数
   - 在 `get_available_functions` 中添加函数描述和参数定义
   - 实现函数逻辑，确保错误处理

4. **错误处理：**
   - 使用 `ValueError` 抛出参数错误
   - 使用 `try-except` 捕获并处理异常
   - 返回标准化的错误信息

### 6.2 代码风格

- 遵循 PEP 8 代码风格
- 使用 4 个空格缩进
- 函数文档字符串使用三引号
- 变量和函数命名清晰明了

## 7. 测试方法

### 7.1 使用测试页面

系统提供了专门的测试页面 `frontend-test/functioncall_test.html`，可以通过以下步骤测试：

1. 启动后端服务：`python server.py`（在 smartalg 目录下）
2. 启动前端测试服务器：`python -m http.server 8000`（在 frontend-test 目录下）
3. 在浏览器中访问：`http://localhost:8000/functioncall_test.html`
4. 填写测试参数并点击测试按钮

### 7.2 使用 API 测试工具

可以使用 Postman、curl 等工具直接测试 API 接口：

**示例：**
```bash
# 测试页面跳转
curl -X POST http://localhost:54311/api/functioncall/execute \
  -H "Content-Type: application/json" \
  -d '{"function": "navigate_page", "arguments": {"page": "dashboard"}}'
```

## 8. 注意事项

1. **权限管理：** 目前暂时不考虑权限问题，所有 functioncall 调用都当作拥有最高权限

2. **参数验证：** 所有输入参数必须进行严格验证，确保系统安全

3. **错误处理：** 必须对所有可能的错误情况进行处理，返回清晰的错误信息

4. **性能优化：** 对于数据密集型操作，如数据时间范围选择，应考虑性能优化

5. **可扩展性：** 设计时应考虑未来可能的功能扩展，保持接口的一致性

## 9. 示例代码

### 9.1 新增 FunctionCall 示例

```python
def new_function(self, param1, param2=None):
    """新函数示例"""
    if not param1:
        raise ValueError("参数1不能为空")
    
    # 实现函数逻辑
    result = {
        "param1": param1,
        "param2": param2,
        "message": "新函数执行成功"
    }
    
    return result
```

### 9.2 注册新 FunctionCall

在 `FunctionCallHandler.__init__` 中添加：

```python
def __init__(self):
    self.functions = {
        # 现有函数...
        "new_function": self.new_function
    }
```

在 `get_available_functions` 中添加：

```python
def get_available_functions(self) -> Dict[str, Dict[str, Any]]:
    return {
        # 现有函数...
        "new_function": {
            "description": "新函数示例",
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "参数1"
                    },
                    "param2": {
                        "type": "string",
                        "description": "参数2，可选"
                    }
                },
                "required": ["param1"]
            }
        }
    }
```

## 10. 版本历史

| 版本 | 日期 | 描述 |
|------|------|------|
| 1.0 | 2026-02-01 | 初始版本，实现基础 FunctionCall 功能 |

## 11. 联系方式

如有问题或建议，请联系系统管理员。
