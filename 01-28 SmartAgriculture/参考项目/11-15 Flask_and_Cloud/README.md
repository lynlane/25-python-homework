

### 项目简介
1. 基于Flask框架实现登录和注册模块；具备验证码、注册信息的数据库等基本功能。
2.已部署到云主机（pythonanywhere）上，开平台的会员可作为生产环境下的Web应用部署，并公网可访问。
3. 借助git实现专业的代码版本控制。


- 在线体验：https://lynlane.pythonanywhere.com/ （2026年2月15日前可用）
- 项目地址：https://gitee.com/Lynlane/25-python-homework/11-15%20Flask_and_Cloud

### 项目截图

注册

![注册.png](res/%E6%B3%A8%E5%86%8C.png)

注册成功

![注册成功.png](res/%E6%B3%A8%E5%86%8C%E6%88%90%E5%8A%9F.png)

登录

![登录.png](res/%E7%99%BB%E5%BD%95.png)

登录成功

![登录成功.png](res/%E7%99%BB%E5%BD%95%E6%88%90%E5%8A%9F.png)

角落里有直达项目地址的超链接

![项目地址超链接.png](res/%E9%A1%B9%E7%9B%AE%E5%9C%B0%E5%9D%80%E8%B6%85%E9%93%BE%E6%8E%A5.png)

### 项目实现

#### 架构

**整体架构：** 项目采用经典的Flask MVC架构，实现了完整的用户认证流程。

- **后端技术栈：** 
  - Flask作为Web框架
  - SQLite作为轻量级数据库存储用户信息
  - PIL (Python Imaging Library)用于生成验证码

- **前端技术栈：**
  - HTML5 + CSS3 (使用Tailwind CSS进行样式设计)
  - JavaScript进行表单验证和交互
  - Font Awesome提供图标支持

- **项目结构：**
  ```
  myapp/
  ├── app.py                 # 主应用程序入口和路由定义
  ├── database/
  │   └── users.db           # SQLite数据库文件
  ├── static/
  │   └── captcha/           # 验证码图片存储目录
  ├── templates/             # HTML模板文件
  │   ├── login.html         # 登录页面
  │   ├── register.html      # 注册页面
  │   ├── success_login.html # 登录成功页面
  │   └── success_register.html # 注册成功页面
  └── requirements.txt       # 项目依赖
  ```

#### 功能设计

1. **用户注册功能**
   - 收集用户名、密码、邮箱、电话号码
   - 前端和后端双重验证确保数据有效性
   - 用户名唯一性检查
   - 密码长度验证（至少6位）
   - 手机号码格式验证

2. **用户登录功能**
   - 用户名和密码验证
   - 验证码防机器人攻击
   - 错误处理和用户友好的提示

3. **验证码系统**
   - 自动生成随机4位验证码（字母和数字组合）
   - 使用PIL库创建验证码图片
   - 支持点击刷新验证码
   - 会话存储验证码用于验证

4. **数据库设计**
   - users表存储用户信息
   - 字段：id (主键), username, password, email, phone
   - 用户名唯一索引确保不重复

#### 安全性考虑

1. 表单数据在前后端均进行验证
2. 验证码机制防止暴力破解
3. 用户名唯一性确保账户安全

#### 部署架构

项目已部署到PythonAnywhere云平台，实现了：
- WSGI服务器配置与数据库自动初始化
- 公网可访问（https://lynlane.pythonanywhere.com/）

#### 用户体验设计

1. **响应式界面**：适配不同屏幕尺寸的设备
2. **现代化UI**：使用Tailwind CSS实现简洁美观的界面设计
3. **交互动效**：表单输入焦点效果、按钮悬停动画、验证码刷新交互
4. **友好反馈**：错误提示、成功页面的动画效果
5. **便捷导航**：登录和注册页面之间的快速切换




### 从 gitee 更新服务器端网页内容
尽管可以手动上传下载代码文件，管理 pythonanywhere 的代码文件的最佳方式是使用像 Git 这样的源代码控制系统（或 VCS） Mercurial 或 Subversion。然后可以将代码“推送”到 GitHub 或 Bitbucket，然后将其“拉取”到 PythonAnywhere，或者从 PythonAnywhere“推送”到 Bitbucket 或 GitHub。这样还能获得使用版本控制系统的所有好处，比如能够回滚到文件的旧版本等。

对于本项目，需要进入服务器的控制台，结合稀疏检出拉取gitee仓库中网页文件夹中的内容，并移动到指定位置。

``` bash
# 进入服务器端用于网页内容的 myapp 目录
cd /home/Lynlane/myapp

# 清空此目录所有文件（别删错）
rm -rf * .gitignore .git

# 重新初始化 Git 并拉取
git init
git remote add origin https://gitee.com/Lynlane/25-python-homework.git
git config core.sparseCheckout true
# 写入正确路径（保留空格，不用 %20）
echo "11-15 Flask_and_Cloud/myapp/" >> .git/info/sparse-checkout
git pull origin master --force

# 移动嵌套目录的代码到当前根目录
cp -r "11-15 Flask_and_Cloud/myapp/"/* .
rm -rf "11-15 Flask_and_Cloud/"

# 验证结果
ls
```

### 参考文档
- Flask-user，现学的Flask框架：https://flask-user.readthedocs.io/en/latest/
- 如何将你的代码导入和导出 PythonAnywhere https://help.pythonanywhere.com/pages/UploadingAndDownloadingFiles