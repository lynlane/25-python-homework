from smartalg.flask_models import db, User
from smartalg.server import app

with app.app_context():
    print('Checking database tables...')
    print('Tables:', db.metadata.tables.keys())
    print('User columns:', [col.name for col in User.__table__.columns])
    # 检查实际数据库中的列
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    print('Actual t_user columns:', inspector.get_columns('t_user'))
