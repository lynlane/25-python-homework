import json
from typing import Dict, Any, Optional, List
from flask_models import db, Sensor, Greenhouse
from id_manager import find_min_available_id, is_id_available

class FunctionCallHandler:
    def __init__(self):
        self.functions = {
            "navigate_page": self.navigate_page,
            "manage_sensor": self.manage_sensor,
            "manage_greenhouse": self.manage_greenhouse,
            "approve_user": self.approve_user,
            "select_data_range": self.select_data_range,
            "toggle_prediction": self.toggle_prediction,
            "manage_crop": self.manage_crop,
            "manage_crop_cycle": self.manage_crop_cycle,
            "TodoWrite": self.todo_write
        }
        
        # 权限配置：每个功能所需的最低权限级别
        # 1-普通用户，2-管理员
        self.permission_config = {
            "navigate_page": 1,
            "manage_sensor": 1,
            "manage_greenhouse": 1,
            "approve_user": 2,  # 审批用户需要管理员权限
            "select_data_range": 1,
            "toggle_prediction": 1,
            "manage_crop": 1,
            "manage_crop_cycle": 1,
            "TodoWrite": 1
        }
    
    def get_available_functions(self, permission_level: int = 1) -> Dict[str, Dict[str, Any]]:
        """获取用户权限范围内的可用函数
        
        Args:
            permission_level: 用户权限级别，1-普通用户，2-管理员
            
        Returns:
            权限范围内的可用函数列表
        """
        all_functions = {
            "navigate_page": {
                "description": "返回指定界面的网址",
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
            "manage_sensor": {
                "description": "管理传感器（增删改查）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["add", "delete", "update", "get"],
                            "description": "操作类型"
                        },
                        "sensor_id": {
                            "type": "string",
                            "description": "传感器ID"
                        },
                        "sensor_data": {
                            "type": "object",
                            "description": "传感器数据，添加或更新时需要"
                        }
                    },
                    "required": ["action"]
                }
            },
            "manage_greenhouse": {
                "description": "管理大棚（增删改查）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["add", "delete", "update", "get"],
                            "description": "操作类型"
                        },
                        "greenhouse_id": {
                            "type": "string",
                            "description": "大棚ID"
                        },
                        "greenhouse_data": {
                            "type": "object",
                            "description": "大棚数据，添加或更新时需要"
                        }
                    },
                    "required": ["action"]
                }
            },
            "approve_user": {
                "description": "审批用户注册",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {
                            "type": "string",
                            "description": "用户ID"
                        },
                        "approve": {
                            "type": "boolean",
                            "description": "是否批准"
                        }
                    },
                    "required": ["user_id", "approve"]
                }
            },
            "select_data_range": {
                "description": "选择数据时间范围",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "start_time": {
                            "type": "string",
                            "description": "开始时间，格式：YYYY-MM-DD HH:MM:SS"
                        },
                        "end_time": {
                            "type": "string",
                            "description": "结束时间，格式：YYYY-MM-DD HH:MM:SS"
                        },
                        "data_type": {
                            "type": "string",
                            "enum": ["sensor", "prediction", "all"],
                            "description": "数据类型"
                        }
                    },
                    "required": ["start_time", "end_time"]
                }
            },
            "toggle_prediction": {
                "description": "开启或关闭预测功能",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "enabled": {
                            "type": "boolean",
                            "description": "是否开启预测"
                        },
                        "greenhouse_id": {
                            "type": "string",
                            "description": "大棚ID，可选"
                        }
                    },
                    "required": ["enabled"]
                }
            },
            "manage_crop": {
                "description": "管理农作物（增删改查）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["add", "delete", "update", "get"],
                            "description": "操作类型"
                        },
                        "crop_id": {
                            "type": "string",
                            "description": "农作物ID"
                        },
                        "crop_data": {
                            "type": "object",
                            "description": "农作物数据，添加或更新时需要"
                        }
                    },
                    "required": ["action"]
                }
            },
            "manage_crop_cycle": {
                "description": "管理农作物生产周期（增删改查）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["add", "delete", "update", "get"],
                            "description": "操作类型"
                        },
                        "cycle_id": {
                            "type": "string",
                            "description": "生产周期ID"
                        },
                        "cycle_data": {
                            "type": "object",
                            "description": "生产周期数据，添加或更新时需要"
                        }
                    },
                    "required": ["action"]
                }
            },
            "TodoWrite": {
                "description": "任务规划与管理工具，用于创建和跟踪多步任务",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "todos": {
                            "type": "array",
                            "description": "任务列表",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "content": {
                                        "type": "string",
                                        "description": "任务描述"
                                    },
                                    "id": {
                                        "type": "string",
                                        "description": "任务唯一标识符"
                                    },
                                    "priority": {
                                        "type": "string",
                                        "enum": ["high", "medium", "low"],
                                        "description": "任务优先级"
                                    },
                                    "status": {
                                        "type": "string",
                                        "enum": ["pending", "in_progress", "completed"],
                                        "description": "任务状态"
                                    }
                                },
                                "required": ["content", "id", "priority", "status"]
                            }
                        },
                        "summary": {
                            "type": "string",
                            "description": "任务执行摘要，可选"
                        }
                    },
                    "required": ["todos"]
                }
            }
        }
        
        # 根据用户权限级别过滤函数
        available_functions = {}
        for func_name, func_info in all_functions.items():
            if self.permission_config.get(func_name, 1) <= permission_level:
                available_functions[func_name] = func_info
        
        return available_functions
    
    def check_permission(self, function_name: str, permission_level: int) -> bool:
        """检查用户权限是否足够执行指定函数
        
        Args:
            function_name: 函数名称
            permission_level: 用户权限级别
            
        Returns:
            是否有权限执行该函数
        """
        required_permission = self.permission_config.get(function_name, 1)
        return permission_level >= required_permission
    
    def execute_function(self, function_name: str, arguments: Dict[str, Any], permission_level: int = 1) -> Dict[str, Any]:
        """执行函数，检查用户权限
        
        Args:
            function_name: 函数名称
            arguments: 函数参数
            permission_level: 用户权限级别
            
        Returns:
            函数执行结果
        """
        # 检查函数是否存在
        if function_name not in self.functions:
            return {
                "success": False,
                "error": f"Function {function_name} not found"
            }
        
        # 检查用户权限
        if not self.check_permission(function_name, permission_level):
            return {
                "success": False,
                "error": f"权限不足，需要管理员权限才能执行此操作"
            }
        
        # 执行函数
        try:
            result = self.functions[function_name](**arguments)
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def execute_functions(self, function_calls: List[Dict[str, Any]], permission_level: int = 1) -> List[Dict[str, Any]]:
        """批量执行多个函数调用，检查用户权限
        
        Args:
            function_calls: 函数调用列表，每个元素包含function和arguments字段
            permission_level: 用户权限级别
            
        Returns:
            函数执行结果列表，每个元素包含对应函数的执行结果
        """
        results = []
        for call in function_calls:
            function_name = call.get('function')
            arguments = call.get('arguments', {})
            result = self.execute_function(function_name, arguments, permission_level)
            results.append(result)
        return results
    
    def generate_functioncall_prompt(self, permission_level: int = 1) -> str:
        """根据用户权限生成动态的functioncall提示词
        
        Args:
            permission_level: 用户权限级别
            
        Returns:
            动态生成的functioncall提示词
        """
        # 获取用户权限范围内的函数
        available_functions = self.get_available_functions(permission_level)
        
        # 构建工具列表描述
        tools_description = []
        for i, (func_name, func_info) in enumerate(available_functions.items(), 1):
            tool_desc = []
            tool_desc.append(str(i))
            tool_desc.append(". **")
            tool_desc.append(func_name)
            tool_desc.append("**\n")
            tool_desc.append("   - 描述：")
            tool_desc.append(func_info['description'])
            tool_desc.append("\n")
            tool_desc.append("   - 参数：\n")
            
            parameters = func_info['parameters']['properties']
            required = func_info['parameters'].get('required', [])
            
            for param_name, param_info in parameters.items():
                tool_desc.append("     - ")
                tool_desc.append(param_name)
                tool_desc.append(": ")
                tool_desc.append(param_info['description'])
                if param_name in required:
                    tool_desc.append("（必填）")
                else:
                    tool_desc.append("（可选）")
                tool_desc.append("\n")
            
            # 添加工具使用说明
            tool_desc.append("   - 使用说明：\n")
            
            if func_name == "manage_greenhouse":
                tool_desc.append("     - get操作：不传greenhouse_id获取所有大棚列表，传greenhouse_id获取单个大棚详情\n")
                tool_desc.append("     - add操作：需要greenhouse_data参数，包含name字段\n")
                tool_desc.append("     - update操作：需要greenhouse_id和greenhouse_data参数\n")
                tool_desc.append("     - delete操作：需要greenhouse_id参数\n")
            elif func_name == "manage_sensor":
                tool_desc.append("     - get操作：不传sensor_id时需要sensor_data参数包含greenhouse_id字段来批量查询\n")
                tool_desc.append("     - get操作：传sensor_id获取单个传感器详情\n")
                tool_desc.append("     - add操作：需要sensor_data参数，包含name、sensor_type、position、greenhouse_id、alert_threshold字段\n")
                tool_desc.append("     - update操作：需要sensor_id和sensor_data参数\n")
                tool_desc.append("     - delete操作：需要sensor_id参数\n")
            elif func_name == "manage_crop":
                tool_desc.append("     - get操作：不传crop_id获取所有农作物列表，传crop_id获取单个农作物详情\n")
                tool_desc.append("     - add操作：需要crop_data参数，包含name、greenhouse_id字段\n")
                tool_desc.append("     - update操作：需要crop_id和crop_data参数\n")
                tool_desc.append("     - delete操作：需要crop_id参数\n")
            elif func_name == "manage_crop_cycle":
                tool_desc.append("     - get操作：不传cycle_id获取所有生产周期列表，传cycle_id获取单个生产周期详情\n")
                tool_desc.append("     - add操作：需要cycle_data参数，包含farmproduct_id、cycle_name、date字段\n")
                tool_desc.append("     - update操作：需要cycle_id和cycle_data参数\n")
                tool_desc.append("     - delete操作：需要cycle_id参数\n")
            elif func_name == "navigate_page":
                tool_desc.append("     - page参数示例：dashboard、sensors、greenhouses、users、crops、data、overview、settings\n")
                tool_desc.append("     - params参数：可选，用于传递页面特定参数\n")
            elif func_name == "select_data_range":
                tool_desc.append("     - start_time和end_time格式：YYYY-MM-DD HH:MM:SS\n")
                tool_desc.append("     - data_type可选值：sensor、prediction、all（默认）\n")
            elif func_name == "TodoWrite":
                tool_desc.append("     - todos参数：包含content、id、priority、status字段的任务列表\n")
                tool_desc.append("     - priority可选值：high、medium、low\n")
                tool_desc.append("     - status可选值：pending、in_progress、completed\n")
            
            tools_description.append(''.join(tool_desc))
        
        tools_str = '\n'.join(tools_description)
        
        # 使用多行字符串构建提示词，避免任何格式化操作
        prompt = (
            "你是智能农业助手，负责帮助用户管理智能农业系统。\n\n"
            "## 可用的FunctionCall\n"
            "你可以调用以下FunctionCall来执行操作：\n\n"
            f"{tools_str}\n\n"
            "## 处理机制\n"
            "1. 当你接收到用户的请求时，首先分析请求对当前可用工具而言的复杂性。\n"
            "2. 如果可以一次完成，则直接完成。如果请求必须要多个步骤才能完成（例如：先找到目标大棚，再对该大棚执行操作），请先调用 **TodoWrite** 工具创建任务列表。如果可以使用批量操作完成任务（例如：操作每一个传感器），则尽量使用批量操作而非划分为多个步骤。\n"
            "3. 多步完成时，后按照任务列表的顺序执行每个任务，使用相应的FunctionCall\n"
            "4. 当执行完一个任务后，更新任务状态并继续执行下一个任务\n"
            "5. 当所有任务都完成后，给用户提供最终的总结回答\n"
            "6. 如果你发现自己在重复执行相同的步骤（例如：反复获取大棚列表），请检查是否已经完成了该步骤，并根据已有的信息继续执行后续任务\n\n"
            "## 上下文管理\n"
            "- 系统会保存整个对话历史，包括所有的工具调用结果和你的思考内容\n"
            "- 请在每次响应时参考之前的对话内容，避免重复执行已经完成的操作\n"
            "- 当你执行工具调用时，系统会将执行结果返回给你，请根据这些结果调整你的后续操作\n\n"
            "## FunctionCall调用格式\n"
            "当你需要执行操作时，可以使用以下格式返回单个FunctionCall：\n\n"
            "```json\n"
            "{\n"
            "  \"toolcall\": {\n"
            "    \"thought\": \"这里是思考过程，对用户可见\",\n"
            "    \"name\": \"函数名称\",\n"
            "    \"params\": {\n"
            "      \"参数1\": \"值1\",\n"
            "      \"参数2\": \"值2\"\n"
            "    }\n"
            "  }\n"
            "}\n"
            "```\n\n"
            "当你需要在一次对话中批量执行多个操作时，可以使用以下格式返回批量FunctionCall：\n\n"
            "```json\n"
            "{\n"
            "  \"toolcalls\": [\n"
            "    {\n"
            "      \"thought\": \"这里是思考过程，对用户可见\",\n"
            "      \"name\": \"函数名称1\",\n"
            "      \"params\": {\n"
            "        \"参数1\": \"值1\",\n"
            "        \"参数2\": \"值2\"\n"
            "      }\n"
            "    },\n"
            "    {\n"
            "      \"thought\": \"这里是思考过程，对用户可见\",\n"
            "      \"name\": \"函数名称2\",\n"
            "      \"params\": {\n"
            "        \"参数1\": \"值1\",\n"
            "        \"参数2\": \"值2\"\n"
            "      }\n"
            "    }\n"
            "  ]\n"
            "}\n"
            "```\n\n"
            "请根据用户的问题，决定是否需要调用FunctionCall来获取信息或执行操作。如果需要，使用上述格式返回FunctionCall；如果不需要，直接给用户提供回答。\n"
            "尽量使用批量操作以降低成本。"
        )
        
        return prompt
    
    def execute_functioncall(self, function_name: str, params: Dict[str, Any], permission_level: int = 1) -> Dict[str, Any]:
        """执行functioncall，检查权限
        
        Args:
            function_name: 函数名称
            params: 函数参数
            permission_level: 用户权限级别
            
        Returns:
            执行结果
        """
        return self.execute_function(function_name, params, permission_level)
    
    def navigate_page(self, page: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 实现页面导航逻辑，返回指定界面的网址
        # 定义页面URL映射
        page_urls = {
            "dashboard": "/dashboard",
            "sensors": "/sensors",
            "greenhouses": "/greenhouses",
            "users": "/users",
            "crops": "/crops",
            "data": "/data",
            "overview": "/overview",
            "settings": "/settings"
        }
        
        # 获取页面URL，如果不存在则使用默认格式
        url = page_urls.get(page, f"/{page}")
        
        # 如果有参数，添加到URL中
        if params:
            import urllib.parse
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"
        
        return {
            "page": page,
            "params": params,
            "url": url,
            "message": f"返回{page}页面的网址"
        }
    
    def manage_sensor(self, action: str, sensor_id: Optional[str] = None, sensor_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 实现传感器管理逻辑
        if action == "add":
            if not sensor_data:
                raise ValueError("传感器数据不能为空")
            
            name = sensor_data.get('name')
            sensor_type = sensor_data.get('sensor_type')
            position = sensor_data.get('position')
            greenhouse_id = sensor_data.get('greenhouse_id')
            alert_threshold = sensor_data.get('alert_threshold')
            status = sensor_data.get('status', 1)
            
            if not all([name, sensor_type, position, greenhouse_id, alert_threshold]):
                raise ValueError("缺少必要的传感器参数")
            
            try:
                greenhouse_id = int(greenhouse_id)
                alert_threshold = float(alert_threshold)
            except (ValueError, TypeError):
                raise ValueError("参数类型错误")
            
            # 检查大棚是否存在
            greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
            if not greenhouse:
                raise ValueError("没有找到对应的大棚信息")
            
            # 处理传感器ID
            if sensor_id:
                try:
                    sensor_id = int(sensor_id)
                    if not is_id_available(db, Sensor, sensor_id):
                        raise ValueError(f"指定的传感器ID {sensor_id} 已被使用")
                except (ValueError, TypeError):
                    raise ValueError("传感器ID必须是整数类型")
            else:
                sensor_id = find_min_available_id(db, Sensor)
            
            # 创建传感器
            sensor = Sensor(
                id=sensor_id,
                name=name,
                sensor_type=sensor_type,
                position=position,
                alert_threshold=alert_threshold,
                greenhouse_id=greenhouse_id,
                status=status
            )
            db.session.add(sensor)
            db.session.commit()
            
            return {
                "action": action,
                "sensor_id": sensor_id,
                "message": "传感器添加成功"
            }
        
        elif action == "delete":
            if not sensor_id:
                raise ValueError("传感器ID不能为空")
            
            try:
                sensor_id = int(sensor_id)
            except (ValueError, TypeError):
                raise ValueError("传感器ID必须是整数类型")
            
            sensor = Sensor.query.filter_by(id=sensor_id).first()
            if not sensor:
                raise ValueError("没有找到对应的传感器信息")
            
            db.session.delete(sensor)
            db.session.commit()
            
            return {
                "action": action,
                "sensor_id": sensor_id,
                "message": "传感器删除成功"
            }
        
        elif action == "update":
            if not sensor_id or not sensor_data:
                raise ValueError("传感器ID和数据不能为空")
            
            try:
                sensor_id = int(sensor_id)
            except (ValueError, TypeError):
                raise ValueError("传感器ID必须是整数类型")
            
            sensor = Sensor.query.filter_by(id=sensor_id).first()
            if not sensor:
                raise ValueError("没有找到对应的传感器信息")
            
            name = sensor_data.get('name')
            sensor_type = sensor_data.get('sensor_type')
            position = sensor_data.get('position')
            greenhouse_id = sensor_data.get('greenhouse_id')
            alert_threshold = sensor_data.get('alert_threshold')
            status = sensor_data.get('status')
            
            if greenhouse_id:
                try:
                    greenhouse_id = int(greenhouse_id)
                except (ValueError, TypeError):
                    raise ValueError("大棚ID必须是整数类型")
                
                greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
                if not greenhouse:
                    raise ValueError("没有找到对应的大棚信息")
                sensor.greenhouse_id = greenhouse_id
            
            if name:
                sensor.name = name
            if sensor_type:
                sensor.sensor_type = sensor_type
            if position:
                sensor.position = position
            if alert_threshold:
                try:
                    alert_threshold = float(alert_threshold)
                    sensor.alert_threshold = alert_threshold
                except (ValueError, TypeError):
                    raise ValueError("阈值必须是数字类型")
            if status is not None:
                # 处理字符串类型的状态值
                if isinstance(status, str):
                    if status.lower() in ['active', 'on', '开启', '打开', '1']:
                        status = 1
                    elif status.lower() in ['inactive', 'off', '关闭', '0']:
                        status = 0
                # 确保状态值是整数类型
                try:
                    sensor.status = int(status)
                except (ValueError, TypeError):
                    raise ValueError("传感器状态必须是整数或有效的字符串类型")
            
            db.session.commit()
            
            return {
                "action": action,
                "sensor_id": sensor_id,
                "message": "传感器更新成功"
            }
        
        elif action == "get":
            if sensor_id:
                try:
                    sensor_id = int(sensor_id)
                except (ValueError, TypeError):
                    raise ValueError("传感器ID必须是整数类型")
                
                sensor = Sensor.query.filter_by(id=sensor_id).first()
                if not sensor:
                    raise ValueError("没有找到对应的传感器信息")
                
                sensor_dict = sensor.to_dict()
                if sensor.greenhouse:
                    sensor_dict['greenhouse_name'] = sensor.greenhouse.name
                
                return {
                    "action": action,
                    "sensor_id": sensor_id,
                    "data": sensor_dict,
                    "message": "获取传感器信息成功"
                }
            else:
                # 按限制条件查询传感器列表
                # 大棚ID为必填参数
                if not sensor_data or not sensor_data.get('greenhouse_id'):
                    raise ValueError("大棚ID为必填参数")
                
                try:
                    greenhouse_id = int(sensor_data.get('greenhouse_id'))
                except (ValueError, TypeError):
                    raise ValueError("大棚ID必须是整数类型")
                
                # 检查大棚是否存在
                greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
                if not greenhouse:
                    raise ValueError("没有找到对应的大棚信息")
                
                # 构建查询
                query = Sensor.query.filter_by(greenhouse_id=greenhouse_id)
                
                # 根据提供的参数进行筛选
                if sensor_data.get('sensor_type'):
                    # 使用模糊匹配，支持关键字查询
                    sensor_type = sensor_data.get('sensor_type')
                    query = query.filter(Sensor.sensor_type.like(f"%{sensor_type}%"))
                
                if sensor_data.get('status') is not None:
                    try:
                        status = int(sensor_data.get('status'))
                        query = query.filter_by(status=status)
                    except (ValueError, TypeError):
                        raise ValueError("传感器状态必须是整数类型")
                
                if sensor_data.get('name'):
                    query = query.filter(Sensor.name.like(f"%{sensor_data.get('name')}%"))
                
                if sensor_data.get('position'):
                    query = query.filter(Sensor.position.like(f"%{sensor_data.get('position')}%"))
                
                # 执行查询
                sensors = query.all()
                sensor_list = []
                for sensor in sensors:
                    sensor_dict = sensor.to_dict()
                    sensor_dict['greenhouse_name'] = greenhouse.name
                    sensor_list.append(sensor_dict)
                
                return {
                    "action": action,
                    "greenhouse_id": greenhouse_id,
                    "data": sensor_list,
                    "message": f"获取大棚 {greenhouse.name} 的传感器列表成功",
                    "total": len(sensor_list)
                }
        
        else:
                raise ValueError(f"不支持的操作类型: {action}")
    
    def todo_write(self, todos: list, summary: str = None) -> Dict[str, Any]:
        """任务规划与管理工具实现"""
        # 验证任务列表格式
        for todo in todos:
            if not all(key in todo for key in ['content', 'id', 'priority', 'status']):
                raise ValueError("每个任务必须包含 content、id、priority 和 status 字段")
        
        # 检查任务状态是否有效
        valid_statuses = ['pending', 'in_progress', 'completed']
        for todo in todos:
            if todo['status'] not in valid_statuses:
                raise ValueError(f"无效的任务状态: {todo['status']}，有效状态为: {', '.join(valid_statuses)}")
        
        # 检查优先级是否有效
        valid_priorities = ['high', 'medium', 'low']
        for todo in todos:
            if todo['priority'] not in valid_priorities:
                raise ValueError(f"无效的任务优先级: {todo['priority']}，有效优先级为: {', '.join(valid_priorities)}")
        
        # 统计任务状态
        status_counts = {}
        for todo in todos:
            status = todo['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # 构建结果
        result = {
            "todos": todos,
            "status_counts": status_counts,
            "message": "任务列表创建/更新成功"
        }
        
        if summary:
            result["summary"] = summary
        
        return result
    
    def manage_greenhouse(self, action: str, greenhouse_id: Optional[str] = None, greenhouse_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 实现大棚管理逻辑
        if action == "add":
            if not greenhouse_data or not greenhouse_data.get('name'):
                raise ValueError("大棚名称不能为空")
            
            name = greenhouse_data['name']
            greenhouse = Greenhouse(name=name)
            db.session.add(greenhouse)
            db.session.commit()
            
            return {
                "action": action,
                "greenhouse_id": greenhouse.id,
                "message": "大棚添加成功"
            }
        
        elif action == "delete":
            if not greenhouse_id:
                raise ValueError("大棚ID不能为空")
            
            try:
                greenhouse_id = int(greenhouse_id)
            except (ValueError, TypeError):
                raise ValueError("大棚ID必须是整数类型")
            
            greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
            if not greenhouse:
                raise ValueError("没有找到对应的大棚信息")
            
            # 删除该大棚下的所有传感器
            for sensor in greenhouse.sensors:
                db.session.delete(sensor)
            db.session.delete(greenhouse)
            db.session.commit()
            
            return {
                "action": action,
                "greenhouse_id": greenhouse_id,
                "message": "大棚删除成功"
            }
        
        elif action == "update":
            if not greenhouse_id or not greenhouse_data or not greenhouse_data.get('name'):
                raise ValueError("大棚ID和名称不能为空")
            
            try:
                greenhouse_id = int(greenhouse_id)
            except (ValueError, TypeError):
                raise ValueError("大棚ID必须是整数类型")
            
            greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
            if not greenhouse:
                raise ValueError("没有找到对应的大棚信息")
            
            greenhouse.name = greenhouse_data['name']
            db.session.commit()
            
            return {
                "action": action,
                "greenhouse_id": greenhouse_id,
                "message": "大棚更新成功"
            }
        
        elif action == "get":
            if greenhouse_id:
                try:
                    greenhouse_id = int(greenhouse_id)
                except (ValueError, TypeError):
                    raise ValueError("大棚ID必须是整数类型")
                
                greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
                if not greenhouse:
                    raise ValueError("没有找到对应的大棚信息")
                
                greenhouse_dict = greenhouse.to_dict()
                greenhouse_dict['sensor_count'] = len(greenhouse.sensors)
                
                return {
                    "action": action,
                    "greenhouse_id": greenhouse_id,
                    "data": greenhouse_dict,
                    "message": "获取大棚信息成功"
                }
            else:
                # 获取所有大棚
                greenhouses = Greenhouse.query.all()
                greenhouse_list = []
                for gh in greenhouses:
                    gh_dict = gh.to_dict()
                    gh_dict['sensor_count'] = len(gh.sensors)
                    greenhouse_list.append(gh_dict)
                
                return {
                    "action": action,
                    "data": greenhouse_list,
                    "message": "获取大棚列表成功"
                }
        
        else:
            raise ValueError(f"不支持的操作类型: {action}")
    
    def approve_user(self, user_id: str, approve: bool) -> Dict[str, Any]:
        # 实现用户审批逻辑
        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            raise ValueError("用户ID必须是整数类型")
        
        from flask_models import User
        user = User.query.get(user_id)
        if not user:
            raise ValueError("用户不存在")
        
        # 更新用户状态
        user.status = 1 if approve else 2
        db.session.commit()
        
        return {
            "user_id": user_id,
            "approve": approve,
            "message": f"用户 {user.username} {'审批通过' if approve else '审批拒绝'}"
        }
    
    def select_data_range(self, start_time: str, end_time: str, data_type: str = "all") -> Dict[str, Any]:
        # 实现数据时间范围选择逻辑
        from smutils import get_history_sensordata, convert_orm_to_showing_sensor_data
        from flask_models import SensorData
        from datetime import datetime
        
        # 默认选择第一个大棚
        from flask_models import Greenhouse
        greenhouse = Greenhouse.query.first()
        if not greenhouse:
            raise ValueError("没有找到大棚信息")
        
        greenhouse_id = greenhouse.id
        
        # 获取历史数据
        history = get_history_sensordata(greenhouse_id, start_time, end_time)
        
        # 获取数据库中最新数据的时间
        latest_data = SensorData.query.filter(
            SensorData.greenhouse_id == greenhouse_id
        ).order_by(SensorData.dt.desc()).first()
        
        latest_time = latest_data.dt if latest_data else None
        
        # 转换为前端需要的格式
        data = convert_orm_to_showing_sensor_data(history, latest_time, 'bilateral', {})
        
        return {
            "start_time": start_time,
            "end_time": end_time,
            "data_type": data_type,
            "greenhouse_id": greenhouse_id,
            "data": data,
            "message": "数据时间范围选择成功"
        }
    
    def toggle_prediction(self, enabled: bool, greenhouse_id: Optional[str] = None) -> Dict[str, Any]:
        # 实现预测功能开关逻辑
        # 验证预测模型是否可用
        try:
            from final_gru_predictor import final_predictor
            model_info = final_predictor.get_model_info()
        except Exception as e:
            raise ValueError(f"预测模型初始化失败: {str(e)}")
        
        # 如果指定了大棚ID，验证大棚是否存在
        if greenhouse_id:
            try:
                greenhouse_id = int(greenhouse_id)
                from flask_models import Greenhouse
                greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
                if not greenhouse:
                    raise ValueError("没有找到对应的大棚信息")
            except (ValueError, TypeError):
                raise ValueError("大棚ID必须是整数类型")
        else:
            # 默认选择第一个大棚
            from flask_models import Greenhouse
            greenhouse = Greenhouse.query.first()
            if greenhouse:
                greenhouse_id = greenhouse.id
            else:
                raise ValueError("没有找到大棚信息")
        
        # 测试预测功能
        if enabled:
            from datetime import datetime, timedelta
            now = datetime.now()
            target_time = now + timedelta(hours=1)
            
            try:
                # 测试预测
                pred_result = final_predictor.predict(
                    greenhouse_id,
                    last_timestamp=now.strftime('%Y-%m-%d %H:%M:%S'),
                    target_time=target_time.strftime('%Y-%m-%d %H:%M'),
                    smooth_method='bilateral',
                    smooth_params={}
                )
                
                if pred_result is None:
                    raise ValueError("预测失败，可能是历史数据不足")
                    
            except Exception as e:
                raise ValueError(f"预测功能测试失败: {str(e)}")
        
        return {
            "enabled": enabled,
            "greenhouse_id": greenhouse_id,
            "message": f"预测功能已{'开启' if enabled else '关闭'}"
        }
    
    def manage_crop(self, action: str, crop_id: Optional[str] = None, crop_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 实现农作物管理逻辑
        if action == "add":
            if not crop_data:
                raise ValueError("农作物数据不能为空")
            
            name = crop_data.get('name')
            greenhouse_id = crop_data.get('greenhouse_id')
            
            if not all([name, greenhouse_id]):
                raise ValueError("缺少必要的农作物参数")
            
            try:
                greenhouse_id = int(greenhouse_id)
            except (ValueError, TypeError):
                raise ValueError("大棚ID必须是整数类型")
            
            # 检查大棚是否存在
            from flask_models import Greenhouse
            greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
            if not greenhouse:
                raise ValueError("没有找到对应的大棚信息")
            
            # 创建农作物
            from flask_models import FarmProduct
            farmproduct = FarmProduct(
                name=name, 
                latest_date=None, 
                greenhouse_id=greenhouse_id
            )
            db.session.add(farmproduct)
            db.session.commit()
            
            return {
                "action": action,
                "crop_id": farmproduct.id,
                "message": "农作物添加成功"
            }
        
        elif action == "delete":
            if not crop_id:
                raise ValueError("农作物ID不能为空")
            
            try:
                crop_id = int(crop_id)
            except (ValueError, TypeError):
                raise ValueError("农作物ID必须是整数类型")
            
            from flask_models import FarmProduct
            farmproduct = FarmProduct.query.filter_by(id=crop_id).first()
            if not farmproduct:
                raise ValueError("没有找到对应的农作物信息")
            
            # 级联删除生产周期
            for productcycle in farmproduct.productcycles:
                db.session.delete(productcycle)
            
            db.session.delete(farmproduct)
            db.session.commit()
            
            return {
                "action": action,
                "crop_id": crop_id,
                "message": "农作物删除成功"
            }
        
        elif action == "update":
            if not crop_id or not crop_data:
                raise ValueError("农作物ID和数据不能为空")
            
            try:
                crop_id = int(crop_id)
            except (ValueError, TypeError):
                raise ValueError("农作物ID必须是整数类型")
            
            from flask_models import FarmProduct
            farmproduct = FarmProduct.query.filter_by(id=crop_id).first()
            if not farmproduct:
                raise ValueError("没有找到对应的农作物信息")
            
            name = crop_data.get('name')
            greenhouse_id = crop_data.get('greenhouse_id')
            
            if not all([name, greenhouse_id]):
                raise ValueError("缺少必要的农作物参数")
            
            try:
                greenhouse_id = int(greenhouse_id)
            except (ValueError, TypeError):
                raise ValueError("大棚ID必须是整数类型")
            
            # 检查大棚是否存在
            from flask_models import Greenhouse
            greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
            if not greenhouse:
                raise ValueError("没有找到对应的大棚信息")
            
            farmproduct.name = name
            farmproduct.greenhouse_id = greenhouse_id
            db.session.commit()
            
            return {
                "action": action,
                "crop_id": crop_id,
                "message": "农作物更新成功"
            }
        
        elif action == "get":
            if crop_id:
                try:
                    crop_id = int(crop_id)
                except (ValueError, TypeError):
                    raise ValueError("农作物ID必须是整数类型")
                
                from flask_models import FarmProduct
                farmproduct = FarmProduct.query.filter_by(id=crop_id).first()
                if not farmproduct:
                    raise ValueError("没有找到对应的农作物信息")
                
                crop_dict = farmproduct.to_dict()
                if farmproduct.greenhouse:
                    crop_dict['greenhouse_name'] = farmproduct.greenhouse.name
                
                return {
                    "action": action,
                    "crop_id": crop_id,
                    "data": crop_dict,
                    "message": "获取农作物信息成功"
                }
            else:
                # 获取所有农作物
                from flask_models import FarmProduct
                farmproducts = FarmProduct.query.all()
                crop_list = []
                for farmproduct in farmproducts:
                    crop_dict = farmproduct.to_dict()
                    if farmproduct.greenhouse:
                        crop_dict['greenhouse_name'] = farmproduct.greenhouse.name
                    crop_list.append(crop_dict)
                
                return {
                    "action": action,
                    "data": crop_list,
                    "message": "获取农作物列表成功"
                }
        
        else:
            raise ValueError(f"不支持的操作类型: {action}")
    
    def manage_crop_cycle(self, action: str, cycle_id: Optional[str] = None, cycle_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # 实现农作物生产周期管理逻辑
        def update_latest_to_farmproduct(farmproduct):
            productcycles = farmproduct.productcycles
            if len(productcycles) == 0:
                farmproduct.latest_date = None
                db.session.commit()
                return

            from datetime import datetime
            sort = sorted(productcycles, key=lambda r: r.date if r.date !=
                          None else datetime.date.max)
            latest_productcycle = sort[0]
            farmproduct.latest_date = latest_productcycle.date
            db.session.commit()
        
        if action == "add":
            if not cycle_data:
                raise ValueError("生产周期数据不能为空")
            
            farmproduct_id = cycle_data.get('farmproduct_id')
            cycle_name = cycle_data.get('cycle_name')
            date_str = cycle_data.get('date')
            
            if not all([farmproduct_id, cycle_name, date_str]):
                raise ValueError("缺少必要的生产周期参数")
            
            try:
                farmproduct_id = int(farmproduct_id)
            except (ValueError, TypeError):
                raise ValueError("农作物ID必须是整数类型")
            
            # 检查农作物是否存在
            from flask_models import FarmProduct
            farmproduct = FarmProduct.query.filter_by(id=farmproduct_id).first()
            if not farmproduct:
                raise ValueError("没有找到对应的农作物信息")
            
            # 解析日期
            from datetime import datetime
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError("日期格式错误，正确格式为YYYY-MM-DD")
            
            # 创建生产周期
            from flask_models import ProductCycle
            productcycle = ProductCycle(
                farmproduct_id=farmproduct_id, 
                cycle_name=cycle_name, 
                date=date
            )
            db.session.add(productcycle)
            db.session.commit()
            
            # 更新最新生产周期时间
            update_latest_to_farmproduct(farmproduct)
            
            return {
                "action": action,
                "cycle_id": productcycle.id,
                "message": "生产周期添加成功"
            }
        
        elif action == "delete":
            if not cycle_id:
                raise ValueError("生产周期ID不能为空")
            
            try:
                cycle_id = int(cycle_id)
            except (ValueError, TypeError):
                raise ValueError("生产周期ID必须是整数类型")
            
            from flask_models import ProductCycle
            productcycle = ProductCycle.query.filter_by(id=cycle_id).first()
            if not productcycle:
                raise ValueError("没有找到对应的生产周期信息")
            
            farmproduct = productcycle.farmproduct
            db.session.delete(productcycle)
            db.session.commit()
            
            # 更新最新生产周期时间
            update_latest_to_farmproduct(farmproduct)
            
            return {
                "action": action,
                "cycle_id": cycle_id,
                "message": "生产周期删除成功"
            }
        
        elif action == "update":
            if not cycle_id or not cycle_data:
                raise ValueError("生产周期ID和数据不能为空")
            
            try:
                cycle_id = int(cycle_id)
            except (ValueError, TypeError):
                raise ValueError("生产周期ID必须是整数类型")
            
            from flask_models import ProductCycle
            productcycle = ProductCycle.query.filter_by(id=cycle_id).first()
            if not productcycle:
                raise ValueError("没有找到对应的生产周期信息")
            
            cycle_name = cycle_data.get('cycle_name')
            date_str = cycle_data.get('date')
            
            if not all([cycle_name, date_str]):
                raise ValueError("缺少必要的生产周期参数")
            
            # 解析日期
            from datetime import datetime
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError("日期格式错误，正确格式为YYYY-MM-DD")
            
            productcycle.cycle_name = cycle_name
            productcycle.date = date
            db.session.commit()
            
            # 更新最新生产周期时间
            farmproduct = productcycle.farmproduct
            update_latest_to_farmproduct(farmproduct)
            
            return {
                "action": action,
                "cycle_id": cycle_id,
                "message": "生产周期更新成功"
            }
        
        elif action == "get":
            if cycle_id:
                try:
                    cycle_id = int(cycle_id)
                except (ValueError, TypeError):
                    raise ValueError("生产周期ID必须是整数类型")
                
                from flask_models import ProductCycle
                productcycle = ProductCycle.query.filter_by(id=cycle_id).first()
                if not productcycle:
                    raise ValueError("没有找到对应的生产周期信息")
                
                return {
                    "action": action,
                    "cycle_id": cycle_id,
                    "data": productcycle.to_dict(),
                    "message": "获取生产周期信息成功"
                }
            else:
                # 获取所有生产周期
                from flask_models import ProductCycle
                productcycles = ProductCycle.query.all()
                cycle_list = []
                for productcycle in productcycles:
                    cycle_list.append(productcycle.to_dict())
                
                return {
                    "action": action,
                    "data": cycle_list,
                    "message": "获取生产周期列表成功"
                }
        
        else:
            raise ValueError(f"不支持的操作类型: {action}")
