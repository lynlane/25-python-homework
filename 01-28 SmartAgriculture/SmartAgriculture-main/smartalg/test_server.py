#!/usr/bin/env python3
"""
测试主后端服务器启动脚本
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 尝试导入并运行服务器
print("尝试导入服务器模块...")
try:
    # 先导入必要的模块
    from flask_models import app
    from server import activate_job
    
    print("模块导入成功！")
    print(f"Flask app: {app}")
    print(f"监听地址: 0.0.0.0")
    print(f"监听端口: 54311")
    
    # 尝试启动服务器
    print("尝试启动服务器...")
    activate_job()
    app.run(host="0.0.0.0", port=54311, debug=True)
except Exception as e:
    print(f"启动失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)