# 技术学习指引：Python Web 项目

结合项目代码学习前端、后端、数据库和测试的核心概念。

## 目录

1. [阅读路线](#阅读路线)
2. [页面由什么组成](#1-页面由什么组成)
3. [Vue：数据变化时更新页面](#2-vue数据变化时更新页面)
4. [Axios：网页如何请求后端](#3-axios网页如何请求后端)
5. [FastAPI 后端：`main.py`](#4-fastapi-后端mainpy)
6. [数据库配置：`database.py`](#5-数据库配置databasepy)
7. [数据表模型：`models.py`](#6-数据表模型modelspy)
8. [新增价格时发生了什么](#7-新增价格时发生了什么)
9. [Pytest 入门：给代码写自动检查](#8-pytest-入门给代码写自动检查)
10. [Python 虚拟环境命令](#9-python-虚拟环境命令)

## 阅读路线

1. 先看 [index.html](../index.html) 页面结构和 Vue 模板，认识 `{{ }}`、`v-for`、`v-if`、`v-model`。
2. 看页面脚本里的 `ref()`、`onMounted()`，理解数据如何保存，以及页面加载时如何获取数据。
3. 跟踪 `fetchCommunities()`、`updateStatus()`、`submitPrice()`，观察 Axios 如何发出 `GET`、`PUT`、`POST` 请求。
4. 查看 [main.py](../main.py) 对应的 FastAPI 路由，理解后端怎样接收、校验和处理请求。
5. 最后读 [database.py](../database.py) 和 [models.py](../models.py)，了解数据库会话、数据表和小区与价格记录的关系。

遇到新术语时，可继续查阅下面对应章节。

## 1. 页面由什么组成

文件使用 HTML 定义结构，并通过 CDN 引入三种工具：

- **Tailwind CSS**：用 HTML 元素上的 `class` 设置布局、颜色和间距。
- **Vue 3**：管理页面数据和交互。
- **Axios**：向 FastAPI 发送 HTTP 请求。

页面主体放在 `<div id="app">` 中。文件底部的 Vue 程序挂载到这个容器，之后容器内的 Vue 语法就会生效。

具体可以对照两处代码：HTML 的 `id="app"` 定义了容器；Vue 的 `.mount('#app')` 使用 `#app` 选择这个元素。`#` 是 CSS 中选择 ID 的写法，因此两处名称要对应。

页面主要分为三块：统计卡片、小区列表、价格管理弹窗。

## 2. Vue：数据变化时更新页面

### 响应式数据

```js
const communities = ref([]);
communities.value = response.data.data;
```

`ref()` 创建响应式数据。JavaScript 中通过 `.value` 读写；数据改变后，Vue 会自动更新页面。模板里直接使用变量，例如 `{{ total }}`，不用写 `.value`。

页面用 `ref()` 保存小区列表、总数、弹窗开关、当前小区和价格表单。

### 模板常见写法

| 写法 | 用途 | 页面中的作用 |
|---|---|---|
| `{{ item.community_name }}` | 显示数据 | 显示小区名称 |
| `v-for="item in communities"` | 重复生成元素 | 每个小区显示一行 |
| `v-if="showModal"` | 按条件显示 | 控制价格弹窗 |
| `v-model="priceForm.source_name"` | 双向绑定 | 输入框内容同步到表单数据 |
| `@click="openPriceModal(item)"` | 绑定事件 | 点击按钮打开价格弹窗 |
| `@change="updateStatus(item)"` | 绑定事件 | 修改状态后保存 |

`v-model.number` 还会尝试把输入内容转换成数字，适合价格字段。

### 计算值与页面生命周期

```js
const totalPriceCount = computed(() => {
    return communities.value.reduce(
        (acc, curr) => acc + (curr.prices ? curr.prices.length : 0),
        0
    );
});

onMounted(() => fetchCommunities());
```

- `computed()` 根据小区列表计算价格记录总数；列表变化时结果会自动更新。
- `onMounted()` 是 Vue 提供的生命周期钩子：组件内容首次挂载到网页 DOM 后，执行传入的函数。它常用于初始化数据或启动需要页面元素的操作。

本项目在 `onMounted()` 中调用 `fetchCommunities()`，因此页面加载后会开始请求小区数据。注意：`onMounted()` 表示页面已挂载，不代表网络请求也已经完成；请求完成后才会更新列表。

## 3. Axios：网页如何请求后端

Axios 把页面操作转换成 HTTP 请求。项目使用的接口地址以 `http://127.0.0.1:8000` 开头，因此使用网页时 FastAPI 服务也要运行。

| 方法 | 用途 | 页面中的操作 |
|---|---|---|
| `GET` | 读取数据 | `fetchCommunities()` 获取小区及价格记录 |
| `PUT` | 更新数据 | `updateStatus(item)` 更新白名单状态 |
| `POST` | 新增数据 | `submitPrice()` 新增价格记录 |

例如，读取小区列表：

```js
const response = await axios.get('http://127.0.0.1:8000/communities');
communities.value = response.data.data;
total.value = response.data.total;
```

### 异步操作是什么

有些操作需要等待一段时间才有结果，例如网络请求、定时器或读写文件。这类操作称为异步操作。JavaScript 不必停住整个网页等待它完成，可以先继续处理其他事情；操作完成后，再执行后续逻辑。

Axios 请求就是异步操作：请求发出后，服务器需要时间响应。`async` 和 `await` 是 JavaScript 语法，让这类代码更容易阅读：

- `async` 标记异步函数；调用它会返回一个 Promise，代表稍后完成或失败的操作。
- `await` 等待 Promise 的结果，再继续执行当前函数中的下一行。它不会冻结整个网页。
- 如果 Promise 失败，`await` 会抛出错误，可以用 `try/catch` 处理。

```js
const fetchCommunities = async () => {
    try {
        const response = await axios.get('http://127.0.0.1:8000/communities');
        communities.value = response.data.data;
    } catch (error) {
        alert('获取数据失败');
    }
};
```

这里，`await` 等待服务器返回小区数据；等待期间网页仍可响应操作。请求成功后，代码才把结果放进 `communities`；请求失败则进入 `catch`。

## 4. FastAPI 后端：`main.py`

[main.py](../main.py) 是后端入口，负责接收网页请求、校验输入、调用数据库并返回结果。

### 应用启动与数据库

- `app = FastAPI(...)` 创建 FastAPI 应用；运行 `python -m uvicorn main:app --reload` 时，`main:app` 表示从 `main.py` 中找到名为 `app` 的对象。
- `Base.metadata.create_all(bind=engine)` 根据 SQLAlchemy 模型创建尚不存在的表；它不是数据库迁移工具，不负责自动修改已有表结构。
- CORS 中间件允许浏览器页面从不同来源请求 API。当前配置较宽松，适合本地开发；正式部署时应限制允许的来源。

启动命令可以拆开理解：

```text
python -m uvicorn main:app --reload
```

- `python -m uvicorn`：让当前 Python 环境以模块方式运行 Uvicorn；Uvicorn 是负责运行 FastAPI 应用的 ASGI 服务器。
- `main:app`：冒号左边 `main` 指 `main.py` 文件，右边 `app` 指文件里的 FastAPI 应用对象。
- `--reload`：开发时监视代码变更并自动重启服务；主要用于本地开发。

应在项目目录中、使用安装了项目依赖的 Python 环境运行此命令。

### 请求模型与数据库会话

`StatusUpdateSchema` 和 `PriceCreateSchema` 是 Pydantic 模型，用来描述并校验请求 JSON。字段类型和默认值决定了哪些数据必填、哪些可选。

接口参数中的 `db: Session = Depends(get_db)` 是 FastAPI 的依赖注入：每次请求取得一个数据库会话，操作结束后由 `get_db()` 关闭。

### 三个主要接口

| 路由 | 用途 | 主要步骤 |
|---|---|---|
| `GET /communities` | 读取小区列表 | 查询小区，并为每个小区读取价格记录；价格按采集时间倒序排列 |
| `PUT /communities/{community_id}/status` | 更新白名单状态 | 查找小区、更新状态和核验时间、提交事务 |
| `POST /communities/{community_id}/prices` | 新增价格记录 | 检查小区存在、创建价格记录、提交事务 |

`@app.get(...)`、`@app.put(...)` 和 `@app.post(...)` 是路由装饰器：它们把 URL 和 HTTP 方法绑定到下面的 Python 函数。`{community_id}` 是 URL 路径参数。

例如：

```python
@app.get("/")
def read_root():
    return {"message": "欢迎来到金湾小区研究系统后端！", "status": "running"}
```

装饰器和函数定义应分成两行。`@app.get("/")` 表示收到对根路径 `/` 的 GET 请求时，调用下面的 `read_root()` 函数；返回的 Python 字典会被 FastAPI 转成 JSON。浏览器访问 `http://127.0.0.1:8000/` 就会调用它。

### 如何理解“接口”

这里的接口指 API：前端和后端之间约定好的通信入口。一个接口通常由 **HTTP 方法 + URL + 输入格式 + 返回结果** 组成。例如：

- `GET /communities`：前端请求小区列表，后端返回 JSON。
- `PUT /communities/c01/status`：前端提交新状态，后端更新后返回结果。

前端不直接读取 SQLite，而是按接口约定发送请求；后端负责处理请求并访问数据库。

更新或新增时，`.commit()` 把改动保存到数据库；`.refresh()` 从数据库重新读取对象。找不到对应小区时，`HTTPException(status_code=404, ...)` 会返回 404 错误。

## 5. 数据库配置：`database.py`

[database.py](../database.py) 集中配置 SQLAlchemy 如何连接 SQLite，以及每个请求如何取得数据库会话。

- `SQLALCHEMY_DATABASE_URL` 指定数据库位置：`sqlite:///./data/housing.db` 是相对于启动程序时的工作目录的路径。
- `create_engine(...)` 创建 Engine，可理解为数据库连接的管理入口。`check_same_thread=False` 是传给 Python SQLite 驱动的参数：默认情况下，驱动会限制一个数据库连接只能由创建它的线程使用；设为 `False` 后，会取消这项线程检查，允许连接在不同线程间使用。这在 Web 框架把同步数据库工作交给线程池时很常见。
- 这个参数**不等于**让 SQLite 可以无限并行，也不会自动解决并发写入冲突；SQLite 同时写入仍可能遇到数据库锁定，程序仍需正确管理每次请求的 Session。

```text
数据库连接由线程 A 创建
          │
          └── 后续在另一个线程 B 使用
                    │
          ┌─────────┴─────────┐
          │                   │
 check_same_thread=True   check_same_thread=False
 (默认)                   (本项目设置)
          │                   │
 驱动拒绝跨线程使用       通过线程检查
                              │
                    SQLite 写入锁定规则仍然适用
```

这里的“数据库锁定”和“写入锁定”有关联，但不完全是同一个说法：

- **数据库锁定**是比较宽泛的现象，表示当前操作遇到其他事务持有的冲突锁，暂时无法继续；常见表现是 `database is locked`。
- **写入锁定**指写事务占用了 SQLite 允许的写入位置。SQLite 同一时刻通常只允许一个写入者，因此另一个写事务可能需要等待，或遇到锁定错误。
- **锁表**通常指数据库系统只锁某一张表。SQLite 的锁定机制通常作用于整个数据库文件，而不是只锁某一张表；所以这里不宜把“数据库锁定”理解成“锁住某个小区表”。

简单说：写入锁定可能导致数据库锁定错误；对当前 SQLite 配置而言，主要需要理解为数据库文件级别的写入竞争，而非表级锁。

- `sessionmaker(...)` 创建会话工厂 `SessionLocal`。每次调用 `SessionLocal()` 会得到一个 Session，用来查询、添加、修改和提交数据。
- `Base = declarative_base()` 创建 ORM 模型的共同基类；`models.py` 中的表模型继承它。
- `get_db()` 创建一个 Session，通过 `yield` 把它交给 FastAPI 路由；请求处理结束后，`finally` 中的 `db.close()` 确保会话关闭。

简化理解：**Engine 管连接，Session 做一次数据库工作，get_db 负责按请求提供并关闭 Session。**

## 6. 数据表模型：`models.py`

[models.py](../models.py) 用 Python 类描述数据库表。ORM 是 **Object-Relational Mapping** 的缩写，中文通常译作“对象关系映射”。它把程序里的类和对象对应到数据库的表和记录，让代码可以用 Python 对象操作数据，而不必每次都手写 SQL。

SQLAlchemy ORM 会把这里的类和对象映射到表和记录。

### Python 命名规范与下划线

Python 的命名风格主要是约定（常参考 PEP 8），不是语法强制。项目里可以按下面方式读写：

| 对象 | 常见风格 | 项目示例 |
|---|---|---|
| 类名 | `PascalCase`，每个单词首字母大写 | `CommunityModel`、`PriceRecordModel` |
| 函数名、变量名、属性名 | `snake_case`，单词间用单下划线 | `get_db`、`community_id`、`price_value` |
| 常量 | 全大写，单词间用下划线 | `SQLALCHEMY_DATABASE_URL` |
| 模块文件名 | 小写，必要时用单下划线 | `database.py`、`init_data.py` |

`__tablename__` 是 SQLAlchemy ORM 约定识别的特殊类属性，用来告诉 ORM 此模型对应哪张数据库表，例如：

```python
class CommunityModel(Base):
    __tablename__ = "communities"
```

前后各两个下划线的名称常称为 **dunder**（double underscore）名称。Python 和框架会用这类名称定义特殊行为或配置，因此应按框架要求拼写；这里不能改成普通的 `table_name`，否则 SQLAlchemy 不会把它当作表名配置。

其他下划线习惯：

- `_name`（单个前导下划线）表示“内部使用”的约定，不会真的阻止外部访问。
- `__name`（双前导、无双下划线结尾）在类中会触发名称改写机制，通常用于避免子类意外覆盖，不是普通变量的常规写法。
- `__name__`（前后双下划线）通常是 Python 或库定义的特殊名称，不要自行发明类似名称。

### 小区模型

`CommunityModel` 对应 `communities` 表；`__tablename__` 指定表名。每个 `Column(...)` 定义一列：

- `community_id` 是主键，标识每个小区；`primary_key=True` 表示主键，`index=True` 表示建立索引。
- `nullable=False` 表示不能留空，`nullable=True` 表示可以留空。
- `default` 提供未显式填写时的默认值。
- `String`、`Float`、`DateTime` 等指定存储数据的类型。

### 价格模型与表关系

`PriceRecordModel` 对应 `price_records` 表。`community_id` 是外键，引用 `communities.community_id`，表示这条价格属于哪个小区。

`CommunityModel.prices` 和 `PriceRecordModel.community` 用 `relationship(...)` 建立 ORM 关系，方便从小区访问它的价格记录，也能从价格记录找到所属小区。整体关系是：**一个小区有多条价格记录（一对多）**。`cascade="all, delete-orphan"` 表示通过 ORM 删除小区时，其关联价格记录也会一并删除。

### 白名单状态枚举

`BoundaryStatus` 用枚举集中列出待核验、已纳入等允许的状态。它继承 `str` 和 `enum.Enum`，因此枚举值也能以字符串形式使用。注意当前 `boundary_status` 列定义为 `String`，并没有使用导入的 SQLAlchemy `Enum` 类型；理解时应区分 Python 枚举与数据库列类型。

### 主键定义

价格记录的 `id` 列使用 `primary_key=True` 标记主键。此前这里有一个拼错的 `primary_primary_key` 参数，会触发 SQLAlchemy 警告；该无效参数已删除。

## 7. 新增价格时发生了什么

1. 用户填写价格表单并提交。
2. `v-model` 已把输入内容同步到 `priceForm`。
3. `submitPrice()` 用 `POST` 把表单发给 `/communities/{小区ID}/prices`。
4. FastAPI 校验并保存数据。
5. 页面重新请求小区列表，更新弹窗中的价格履历和列表显示。

其他两个操作也遵循相同模式：页面事件调用 JavaScript 函数，函数通过 Axios 请求 API，成功后页面状态更新。

## 8. Pytest 入门：给代码写自动检查

pytest 是 Python 的测试工具。测试用代码检查程序结果是否符合预期；当以后修改代码时，可以快速发现原有行为是否被破坏。

### 最小测试

pytest 会自动发现文件名以 `test_` 开头或以 `_test.py` 结尾的测试文件，并运行其中名字以 `test_` 开头的函数。测试用 `assert` 表达预期：

```python
def test_addition():
    assert 1 + 1 == 2
```

若条件成立，测试通过；不成立，pytest 会报告实际值和失败位置。运行全部测试：

```powershell
python -m pytest
```

也可以指定文件运行，例如 `python -m pytest tests/test_main.py`。

命令中的 `-q` 是 `--quiet` 的缩写，表示减少运行过程的输出；例如 `python -m pytest -q` 通常只显示简洁的通过/失败结果。去掉 `-q` 会显示更多测试运行信息。

### 用 FastAPI 测试客户端检查接口

FastAPI 提供 `TestClient`，可以在测试代码中模拟 HTTP 请求，不必手动启动 Uvicorn 或真的打开浏览器。可以先测试后端根路径：

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root_returns_running_status():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"
```

例如把代码保存为 `tests/test_main.py` 后运行 `python -m pytest`。`response.status_code` 检查 HTTP 状态码；`response.json()` 读取 JSON 响应。

### 练习

项目已有的根路由测试在 [tests/test_main.py](../tests/test_main.py)，可用 `python -m pytest -q` 运行。可以继续给“不存在的小区更新状态时返回 404”编写测试，再学习 pytest 的 **fixture（测试夹具）**，为每个测试准备和清理资源。测试数据库应与日常使用的 `data/housing.db` 隔离。

当前 `.venv` 已安装 pytest 和 `httpx2`（此环境的 Starlette `TestClient` 所需）；这些依赖尚未记录到依赖清单中，因此新建环境时需要重新安装。

### 如何看测试警告

pytest 输出中的 `warnings summary` 是警告汇总，不代表测试失败。修复前曾显示 `1 passed, 2 warnings`：

- `MovedIn20Warning`：旧的 `declarative_base` 导入位置已弃用，已改为从 `sqlalchemy.orm` 导入。
- `SAWarning`：`primary_primary_key` 不是有效参数，已从价格记录模型中删除，保留 `primary_key=True`。

警告会标出文件名、行号和对应代码，方便定位。与异常不同，警告通常不会中断程序，但弃用警告或配置警告通常值得及时清理。

## 9. Python 虚拟环境命令

README 使用下面两条 PowerShell 命令建立并启用项目自己的 Python 环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 创建环境

- `python` 调用当前终端找到的 Python。
- `-m venv` 表示以模块方式运行 Python 自带的 `venv` 工具，用来创建虚拟环境。
- `.venv` 是环境文件夹名称；前面的点只是名称的一部分，不是特殊命令。

虚拟环境把项目安装的 Python 套件与系统环境及其他项目分开，减少版本互相影响。创建环境本身不会安装 FastAPI 等项目套件。

同一项目目录重复运行 `python -m venv .venv` 时，目标仍是同一个 `.venv` 文件夹；默认不会清空并重装里面已安装的套件。若显式加 `--clear`（`python -m venv --clear .venv`），才会清除目标环境原有内容后重新创建，所以不要在未确认前使用 `--clear`。

### 激活环境

- `.\` 表示从 PowerShell 当前目录运行一个路径。
- `.venv\Scripts\Activate.ps1` 是虚拟环境提供的 PowerShell 激活脚本。
- 激活后，当前终端会优先使用 `.venv` 中的 `python` 和 `pip`；只影响这个终端，新开终端后需要重新激活。
- 退出环境可运行 `deactivate`。激活只切换当前终端使用的 Python，不会安装或启动项目依赖。

若 PowerShell 不允许运行激活脚本，可以直接指定虚拟环境中的解释器，例如：

```powershell
.\.venv\Scripts\python.exe -m pip install fastapi
```

