# Python--03 · Django 多人博客

深圳大学《Python 程序设计》课程项目三（Web 开发 2）的 Django Blog 实现。项目完成了 **19-1 Blog** 与 **19-5 Protected Blog** 两个任务：所有访问者都可以阅读全部帖子，登录用户可以发布新帖，并且只有帖子作者可以编辑自己的帖子。

- 仓库：<https://github.com/Augustine024/Python--03>
- 技术栈：Python 3.11.5 · Django 5.2.20 · SQLite · Django Templates
- 测试：`python manage.py test blogs accounts -v 2` → **7 个测试全部通过**

## 功能

### 19-1 Blog

- Django 项目 `Blog` 与应用 `blogs`
- `BlogPost(title, text, date_added)` 模型
- 在 Django admin 中创建和查看帖子
- 公开首页按 `date_added` 升序显示全部帖子
- 新增帖子和编辑帖子的 `ModelForm` 表单

### 19-5 Protected Blog

- `accounts` 应用：注册、登录、登出
- 导航栏根据登录状态显示 Log in/Register，或用户名/Log out
- `BlogPost.owner` 外键记录作者，发帖时由服务器写入当前用户
- `@login_required` 保护发帖与编辑页
- 编辑页在处理表单之前检查 `post.owner == request.user`，非作者返回 404
- 表单校验、成功消息、未登录重定向到登录页
- admin 列表显示 title、owner、date_added，并支持按作者/日期筛选与搜索

## 权限设计

| 身份 | 阅读全部帖子 | 发布新帖 | 编辑帖子 |
| --- | --- | --- | --- |
| 游客 | 可以 | 不可以（重定向到登录页） | 不可以 |
| 已登录用户 | 可以 | 可以；owner 自动为当前用户 | 仅自己发布的帖子 |
| 超级用户（公开页面） | 可以 | 可以 | 仅自己发布的帖子；后台管理通过 `/admin/` |

首页**不能**按 `owner` 过滤，这是与 Learning Log 的关键区别。`@login_required` 只检查是否登录；真正的对象级授权在 `edit_post` 中完成：

```python
@login_required
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)

    if post.owner != request.user:
        raise Http404
    # 通过作者检查后，才构造、验证并保存表单
```

模板里“只有作者能看到 Edit post”只是界面优化，不能替代服务端检查。

## 数据模型

项目只有一个业务模型 `BlogPost`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | `CharField(max_length=200)` | 帖子标题 |
| `text` | `TextField` | 帖子正文 |
| `date_added` | `DateTimeField(auto_now_add=True)` | 创建时间，自动生成 |
| `owner` | `ForeignKey(User, on_delete=CASCADE, related_name="blog_posts")` | 作者外键；不由表单提交 |

`BlogPostForm` 只包含 `title` 和 `text`。新帖保存时先 `form.save(commit=False)`，再赋值 `post.owner = request.user` 并保存，避免用户伪造作者。

## 主要路由

| URL | 作用 | 访问要求 |
| --- | --- | --- |
| `/` | 公开首页，显示全部帖子及作者 | 所有人 |
| `/new_post/` | 新增帖子 | 登录用户 |
| `/edit_post/<int:post_id>/` | 编辑帖子 | 仅作者（否则 404） |
| `/accounts/register/` | 注册新用户 | 所有人 |
| `/accounts/login/` | 登录 | 所有人 |
| `/accounts/logout/` | 登出（POST + CSRF） | 登录用户 |
| `/admin/` | Django 后台 | 超级用户 |

## 项目结构

```text
Python--03/
├── Blog/                  # settings、根 urls、WSGI/ASGI
├── accounts/              # 用户注册与认证
│   ├── templates/registration/
│   │   ├── login.html
│   │   └── register.html
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── blogs/                 # 博客功能
│   ├── migrations/        # 0001_initial、0002_blogpost_owner
│   ├── templates/blogs/   # base、home、new_post、edit_post
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── manage.py
├── requirements.txt
└── .gitignore
```

## 本地运行

需要 Python 3.11+ 和 Git。以下命令以 Windows PowerShell 为例，在仓库根目录（`manage.py` 所在目录）执行：

```powershell
git clone https://github.com/Augustine024/Python--03.git
cd Python--03

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

打开 <http://127.0.0.1:8000/>；后台地址为 <http://127.0.0.1:8000/admin/>。

`db.sqlite3`、虚拟环境、缓存和编辑器配置不提交到仓库。因此新克隆的仓库没有演示数据，需要先执行迁移，再按下节重建报告中的数据。

## 复现报告截图中的数据

报告中的页面截图来自同一份隔离副本：两篇已有帖子（作者均为 `augustine`）和两个已有超级用户 `augustine`、`Augustine`。仓库不提交数据库，从干净的新库重建时按以下步骤操作：

1. 创建两个超级用户（用户名大小写不同）：
   ```powershell
   python manage.py createsuperuser --username augustine
   python manage.py createsuperuser --username Augustine
   ```
   按提示分别设置邮箱和密码。
2. 用 `augustine` 登录 `/admin/`，在 **Blog posts** 中新增：
   - 标题 `Welcome to My Blog`，正文 `This is my first short post.`
   - 标题 `Django Practice`，正文 `This is my second short post.`
3. 退出登录后访问 `/`，应看到这 2 篇帖子、作者 `augustine`，导航为 Log in/Register；用 `augustine` 登录后打开第 1 篇的编辑页，标题和正文应被预填。
4. 以 `Augustine` 登录后访问 `/edit_post/1/`：该帖属于 `augustine`，应返回预期的 404。`alice`、`bob` 只出现在自动化测试使用的临时测试库中，不是报告截图数据。

## 可选：用普通用户演示权限

1. 打开 `/accounts/register/` 注册 `alice` 和 `bob`，需要时用导航栏的 Log out 切换账号。
2. 用 `alice` 登录，点 **New post** 发一篇帖子；再点该帖的 **Edit post** 修改标题或正文。
3. 用 `bob` 登录：公开首页仍能看到 alice 的帖子，但帖子旁没有 Edit post 链接；直接在地址栏访问 alice 帖子的编辑 URL 应返回 **404**。
4. 退出登录后访问 `/new_post/`，应被重定向到登录页。

## 运行测试

```powershell
python manage.py check
python manage.py test blogs accounts -v 2
```

测试在独立的测试数据库中运行，不会改动开发数据库。当前共 **7 个测试**全部通过：

- `blogs`（5 个）：首页公开、未登录访问发帖页跳转、发帖写入当前用户为 owner、作者可以编辑、非作者 GET/POST 均返回 404 且原帖不变；
- `accounts`（2 个）：注册新用户成功并跳转、已有用户登录成功并跳转。

## 实现说明

- 首页查询使用 `BlogPost.objects.select_related("owner").order_by("date_added")`，不按当前用户过滤；“oldest first” 是按时间升序显示。
- 登录和登出复用 `django.contrib.auth.urls`，注册由 `accounts.views.register` 使用 `UserCreationForm` 实现并在成功后自动登录。
- 所有 POST 表单带 `{% csrf_token %}`；Django 5 的登出视图要求 POST，因此导航栏的 Log out 是带 CSRF token 的表单按钮。
- 添加 `owner` 的迁移 `0002_blogpost_owner` 为已有的两篇帖子填入用户 id 1；之后新建的帖子由当前登录用户作为 owner。
- `ALLOWED_HOSTS = []`、`DEBUG = True` 和开发用 `SECRET_KEY` 仅适用于本地课程演示，部署到公网前应改为环境变量并关闭调试。

## 已知范围与后续改进

当前版本聚焦 19-1/19-5 的要求：没有帖子详情页、分页、搜索、评论、删除、点赞或修改历史；SQLite 和 Django 开发服务器也不用于生产部署。后续可以增加分页与搜索、帖子详情和友好的 404 页面，并将设置外部化、加入静态文件收集和备份。

## 本人贡献

本人提出项目三的实现目标与验收要求，参与确定 Django MVT 结构、权限规则、演示数据与报告口径；完成 Python 端各文件（项目配置、模型、视图、表单、URL、admin 与测试等）的初版编写，并使用 AI 工具辅助定位、修改运行报错，完善最终代码；执行了环境配置、项目与应用创建、数据库迁移、超级用户创建、启动服务、check 和测试等操作，并按真实数据核验首页、发帖、编辑、非作者 404 和 admin 列表，提供实验过程截图，审阅并确认最终版本，对最终提交内容负责。

## AI 使用说明

本项目使用 DeepSeek Harness 中的 AI 编程助手辅助完成实现与文档。Python 文件由本人完成初版后，使用 AI 工具辅助进行报错定位、修改与代码解释；base、home、new_post、edit_post、login、register 等 HTML 模板和页面样式由 AI 辅助生成。AI 还辅助将本地实验仓库推送至 GitHub，并协助整理 README 与实验报告文字。本人负责提出需求、运行验证、审阅并确认最终版本，对最终提交内容负责。

---

Author: [Augustine024](https://github.com/Augustine024)
