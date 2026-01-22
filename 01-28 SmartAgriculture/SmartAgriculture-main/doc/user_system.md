# 用户权限系统开发者文档

## 1. 系统概述

### 1.1 系统功能

用户权限系统用于管理系统用户的身份认证和权限控制，主要功能包括：

- 用户注册
- 用户登录
- 用户登出
- 获取用户信息
- 修改用户权限级别

### 1.2 权限级别

系统定义了两种权限级别：

- **普通用户**：权限级别为1，具有基本的系统访问权限
- **管理员**：权限级别为2，具有系统管理权限，包括修改其他用户的权限

### 1.3 技术架构

- **后端**：Flask + SQLAlchemy + SQLite
- **前端**：Vue + Vuex + Element UI
- **密码安全**：werkzeug.security

## 2. 后端实现

### 2.1 数据模型

#### User模型

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | 主键，自增 | 用户ID |
| username | String(128) | 唯一，非空 | 用户名 |
| password | String(256) | 非空 | 密码（哈希存储） |
| permission_level | Integer | 默认1，非空 | 权限级别（1-普通用户，2-管理员） |

### 2.2 API文档

#### 2.2.1 用户注册

- **URL**：`/admin/register`
- **方法**：`POST`
- **请求参数**：
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **响应**：
  ```json
  {
    "code": 200,
    "message": "注册成功"
  }
  ```

#### 2.2.2 用户登录

- **URL**：`/admin/login`
- **方法**：`POST`
- **请求参数**：
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **响应**：
  ```json
  {
    "code": 200,
    "message": "登录成功",
    "data": {
      "tokenValue": "string"
    }
  }
  ```

#### 2.2.3 用户登出

- **URL**：`/admin/logout`
- **方法**：`POST`
- **响应**：
  ```json
  {
    "code": 200,
    "message": "登出成功"
  }
  ```

#### 2.2.4 获取用户信息

- **URL**：`/admin/info`
- **方法**：`GET`
- **响应**：
  ```json
  {
    "code": 200,
    "message": "获取用户信息成功",
    "data": {
      "username": "string",
      "permission_level": 1,
      "auth": ["1"]
    }
  }
  ```

#### 2.2.5 修改用户权限

- **URL**：`/admin/update-permission`
- **方法**：`PUT`
- **请求参数**：
  ```json
  {
    "id": 1,
    "permission_level": 2
  }
  ```
- **响应**：
  ```json
  {
    "code": 200,
    "message": "权限修改成功"
  }
  ```

## 3. 前端实现

### 3.1 用户状态管理

用户状态存储在Vuex中，包括：

- `token`：用户登录凭证
- `name`：用户名
- `avatar`：用户头像
- `roles`：用户角色
- `permission_level`：用户权限级别

### 3.2 API调用

前端通过axios调用后端API，主要API函数包括：

- `login(username, password)`：用户登录
- `getInfo()`：获取用户信息
- `logout()`：用户登出
- `updatePermission(data)`：修改用户权限

## 4. 代码结构

### 4.1 后端代码

```
smartalg/
├── flask_models.py    # 数据模型定义
├── server.py          # API实现
└── init_db.py         # 数据库初始化
```

### 4.2 前端代码

```
frontend/src/
├── api/
│   └── admin.js       # API调用
└── store/
    └── modules/
        └── user.js    # 用户状态管理
```

## 5. 部署与配置

### 5.1 数据库初始化

运行以下命令初始化数据库：

```bash
python init_db.py
```

该命令会创建所有表结构，并添加默认管理员账号：

- 用户名：`admin`
- 密码：`admin`

### 5.2 启动服务

运行以下命令启动后端服务：

```bash
python server.py
```

服务将在`0.0.0.0:54311`上运行。

## 6. 开发指南

### 6.1 添加新的权限级别

1. 在后端`User`模型中修改`permission_level`字段的约束
2. 在API中添加对新权限级别的验证
3. 在前端状态管理中添加对新权限级别的支持

### 6.2 扩展用户字段

1. 在后端`User`模型中添加新字段
2. 更新相关API以支持新字段
3. 更新前端状态管理以存储新字段

## 7. 安全注意事项

1. 密码必须使用`werkzeug.security.generate_password_hash`进行哈希存储
2. 登录凭证必须通过安全方式传输和存储
3. API访问必须进行适当的权限验证
4. 敏感操作必须进行二次确认

## 8. 测试建议

1. 测试用户注册功能，确保用户名唯一性
2. 测试用户登录功能，包括正确和错误的用户名密码
3. 测试用户登出功能，确保会话被正确清除
4. 测试获取用户信息功能，确保返回正确的权限级别
5. 测试修改权限功能，确保只有管理员可以修改权限

## 9. 版本历史

| 版本 | 日期 | 描述 |
|------|------|------|
| v1.0 | 2026-01-21 | 初始版本，实现基本的用户权限系统 |

## 10. 相关文件

- **后端模型**：`smartalg/flask_models.py`
- **后端API**：`smartalg/server.py`
- **数据库初始化**：`smartalg/init_db.py`
- **前端API调用**：`src/api/admin.js`
- **前端状态管理**：`src/store/modules/user.js`