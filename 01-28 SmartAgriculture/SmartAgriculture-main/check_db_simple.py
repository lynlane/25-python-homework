from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

# 创建一个简单的Flask应用来获取app上下文
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'smartalg', 'instance', 'agriculture.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
from smartalg.flask_models import db, User

with app.app_context():
    print('检查User模型列定义:')
    print('User模型列:', [col.name for col in User.__table__.columns])
    
    try:
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        print('\n实际数据库t_user表列:')
        columns = inspector.get_columns('t_user')
        for col in columns:
            print(f"- {col['name']} (类型: {col['type']})")
    except Exception as e:
        print(f'\n无法检查实际数据库列: {e}')
