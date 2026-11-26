# Python Web 开发学习项目

这是一个以住房小区信息管理为练习主题的个人项目，主要用于学习 Python Web 开发，以及前后端交互、数据库建模和自动化测试。

**Repository name:** `python-web-housing-lab`

## 当前功能

- 查看候选小区及其白名单状态
- 更新小区状态（待核验、已纳入、待补资料等）
- 为小区新增参考价格，并查看价格来源和历史记录
- 展示候选小区和价格记录数量

本项目以学习和本地使用为主。当前不包含房价预测、爬虫、自动推荐、账号系统或云端部署；名称、价格和建成年代筛选及个人关注记录也尚未实现。

## 技术栈

- **Python、FastAPI、Uvicorn**：后端 API
- **SQLAlchemy、SQLite**：数据模型与本地数据库
- **Vue 3、Axios**：页面交互和 HTTP 请求
- **Tailwind CSS**：页面样式
- **pytest**：自动化测试

Vue、Axios 和 Tailwind CSS 通过 CDN 加载，浏览器访问页面时需要网络连接。

## 项目结构

```text
.
├── main.py                 # FastAPI 应用和 API 路由
├── database.py             # SQLite 连接与数据库会话
├── models.py               # 小区、价格记录等数据模型
├── init_data.py            # 初始化候选小区
├── index.html              # Vue 前端页面
├── tests/
│   └── test_main.py        # API 测试
├── data/
│   └── housing.db          # 本地 SQLite 数据库
└── notes/                  # 技术设计与学习笔记
```

## 本地运行（Windows）

在项目根目录打开 PowerShell。

### 1. 创建并准备虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install fastapi uvicorn sqlalchemy
```

如果 PowerShell 不允许激活虚拟环境，可直接使用 `.venv\Scripts\python.exe` 运行后续命令。

### 2. 启动后端并初始化数据

在一个终端启动 FastAPI：

```powershell
python -m uvicorn main:app --reload
```

首次启动会根据模型创建数据库表。保持此终端运行，在另一个项目终端中执行一次：

```powershell
.\.venv\Scripts\Activate.ps1
python init_data.py
```

如果数据库已经有小区数据，初始化脚本会跳过。后端 API 文档地址：<http://127.0.0.1:8000/docs>

### 3. 打开前端页面

在另一个项目终端启动静态文件服务器：

```powershell
python -m http.server 5500
```

然后访问 <http://127.0.0.1:5500>。前后端都在本机运行时，页面才能正常读取和保存数据。

## 运行测试

在项目虚拟环境安装测试依赖：

```powershell
python -m pip install pytest httpx2
```

运行测试：

```powershell
python -m pytest -q
```

## 本地数据提醒

人工录入的信息保存在 `data/housing.db`。提交到公开仓库前，请检查数据库中是否包含不希望公开的个人记录；不要把敏感信息或凭据提交到版本库。

## 学习笔记

- [技术设计文档](notes/technical-design.md)
- [系统流程图](notes/system-flow.mmd)
- [技术学习指引](notes/technical-learning-guide.md)
