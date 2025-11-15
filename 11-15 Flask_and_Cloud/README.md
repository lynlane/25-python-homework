




### 从 gitee 更新服务器端网页内容
尽管可以手动上传下载代码文件，管理 pythonanywhere 的代码文件的最佳方式是使用像 Git 这样的源代码控制系统（或 VCS） Mercurial 或 Subversion。然后可以将代码“推送”到 GitHub 或 Bitbucket，然后将其“拉取”到 PythonAnywhere，或者从 PythonAnywhere“推送”到 Bitbucket 或 GitHub。这样还能获得使用版本控制系统的所有好处，比如能够回滚到文件的旧版本等。

对于本项目，需要进入服务器的控制台， 结合稀疏检出地拉取gitee仓库中网页文件夹中的内容，并移动到指定位置。

``` bash
# 进入 myapp 目录
cd /home/Lynlane/myapp

# 清空根目录所有文件（别删错）
rm -rf * .gitignore .git

# 重新初始化 Git 并拉取
git init
git remote add origin https://gitee.com/Lynlane/25-python-homework.git
git config core.sparseCheckout true
# 写入正确路径（保留空格，不用 %20）
echo "11-15 Flask_and_Cloud/myapp/" >> .git/info/sparse-checkout
git pull origin master --force

# 移动嵌套目录的代码到根目录
cp -r "11-15 Flask_and_Cloud/myapp/"/* .
rm -rf "11-15 Flask_and_Cloud/"

# 验证结果
ls
```