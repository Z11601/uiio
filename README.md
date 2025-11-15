# 贵州中医药大学二手交易平台

这是一个基于Django和Vue.js开发的校园二手交易平台，专为贵州中医药大学学生设计，实现了基于学号的用户认证系统和商品交易功能。

## 项目特点

- **基于学号的认证系统**：仅允许贵州中医药大学学生通过学号注册和登录
- **商品管理**：支持发布、编辑、删除、上架、下架二手商品
- **多图片上传**：商品可上传多张图片展示
- **搜索与筛选**：支持按关键词搜索和分类筛选商品
- **响应式设计**：适配不同屏幕尺寸的设备

## 技术栈

### 后端
- Python 3.x
- Django 4.x
- Django REST Framework
- MySQL 8.x
- JWT认证

### 前端
- Vue.js 3
- Element Plus
- Vue Router
- Axios

## 项目结构

```
校园二手交易平台/
├── zcmu_trading/          # Django项目目录
│   ├── trading/           # trading应用目录
│   │   ├── migrations/    # 数据库迁移文件
│   │   ├── models.py      # 数据模型
│   │   ├── serializers.py # 序列化器
│   │   ├── views.py       # API视图
│   │   ├── urls.py        # 应用路由
│   │   └── ...            # 其他应用文件
│   ├── zcmu_trading/      # 项目配置
│   │   ├── settings.py    # 项目设置
│   │   ├── urls.py        # 主路由
│   │   └── ...            # 其他配置文件
│   ├── manage.py          # Django管理脚本
│   └── ...                # 其他项目文件
├── frontend/              # Vue.js前端目录
│   ├── src/               # 源代码
│   │   ├── components/    # Vue组件
│   │   ├── views/         # 页面视图
│   │   ├── router/        # 路由配置
│   │   ├── App.vue        # 根组件
│   │   └── main.js        # 入口文件
│   ├── public/            # 静态资源
│   ├── index.html         # HTML模板
│   ├── package.json       # npm配置
│   └── vite.config.js     # Vite配置
└── README.md              # 项目说明
```

## 安装与配置

### 后端配置

1. **创建虚拟环境**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

3. **配置MySQL数据库**

修改 `zcmu_trading/settings.py` 中的数据库配置：

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'zcmu_trading',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

4. **创建.env文件**（可选，用于存储敏感配置）

```
SECRET_KEY=your_django_secret_key
DEBUG=True
DATABASE_URL=mysql://root:your_password@localhost:3306/zcmu_trading
```

5. **数据库迁移**

```bash
python manage.py makemigrations
python manage.py migrate
```

6. **创建超级用户**（用于管理后台）

```bash
python manage.py createsuperuser
```

7. **运行开发服务器**

```bash
python manage.py runserver
```

### 前端配置

1. **安装依赖**

```bash
cd frontend
npm install
```

2. **启动开发服务器**

```bash
npm run dev
```

3. **构建生产版本**

```bash
npm run build
```

## API接口文档

### 认证接口

- **用户注册**：`POST /api/register/`
  - 参数：`student_id`, `name`, `phone`, `password`, `confirm_password`

- **用户登录**：`POST /api/login/`
  - 参数：`student_id`, `password`
  - 返回：JWT token和用户信息

- **获取当前用户**：`GET /api/current_user/`
  - 需携带JWT认证token

### 商品接口

- **获取商品列表**：`GET /api/products/`
  - 参数：`search`, `category`, `page`, `page_size`

- **获取商品详情**：`GET /api/products/{id}/`

- **创建商品**：`POST /api/products/`
  - 需携带JWT认证token
  - 支持多图片上传

- **更新商品**：`PUT /api/products/{id}/`
  - 需携带JWT认证token
  - 仅商品作者可操作

- **删除商品**：`DELETE /api/products/{id}/`
  - 需携带JWT认证token
  - 仅商品作者可操作

- **更改商品状态**：`PATCH /api/products/{id}/change_status/`
  - 需携带JWT认证token
  - 仅商品作者可操作
  - 参数：`status` (available, sold, off_shelf)

- **获取我的商品**：`GET /api/products/my_products/`
  - 需携带JWT认证token
  - 参数：`search`, `status`, `page`, `page_size`

### 分类接口

- **获取分类列表**：`GET /api/categories/`

## 注意事项

1. 学号验证目前仅做格式验证，实际项目中可对接学校系统进行真实验证
2. 手机号已做脱敏显示，保护用户隐私
3. 图片上传支持多图，但单个图片大小限制为5MB
4. 发布商品时至少需要上传一张图片

## License

MIT