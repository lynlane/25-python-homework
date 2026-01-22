# 通用规则

- 必须确保使用conda环境`smartagri`运行代码，不得在该环境外运行。启动服务时，确保处于`smartagri`环境中。
- 调试时，先遍历找到项目架构中所有可能影响该效果的代码位置，并添加调试信息来定位问题，最后再根据调试信息来解决问题。

# 常用文件

主前端
- 文件位置： SmartAgriculture-main\frontend
- 启动命令： npm run dev （frontend 目录下）
- 运行端口：8090

主后端  
- 文件位置： SmartAgriculture-main\smartalg\server.py
- 启动命令： python server.py （smartalg 目录下）
- 运行端口：54311


调试页及数据库调试api
- 启动命令： python -m http.server 8000 ; python db_api_server.py （frontend-test 目录下）
- 运行端口：8000，8001

预测模型训练、传感器数据生成等
- 位于 SmartAgriculture-main\smartalg 目录下