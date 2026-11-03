# 企业办公用品采购与领用管理系统

一个基于 Flask + SQLite + Bootstrap 的轻量级企业办公用品管理系统，支持**采购、库存、领用、审批**四大核心流程。

## ✨ 功能特性

- 📦 **办公用品管理** - 物品分类、规格、价格、供应商信息维护
- 📊 **库存管理** - 实时库存、库存预警、出入库记录
- 🛒 **采购申请** - 新建采购申请、多级审批、到货自动入库
- 📤 **领用申请** - 员工领用申请、库存自动校验、发放自动出库
- ✅ **审批流程** - 经理/管理员审批中心，完整审批时间线
- 📈 **数据仪表盘** - 库存预警、待办事项、近期动态一览
- 🔐 **角色权限** - 管理员 / 经理 / 员工三种角色

## 🛠 技术栈

| 模块 | 技术 |
|------|------|
| 后端框架 | Python 3.8+ / Flask 3.0 |
| 数据库 | SQLite (零配置) |
| ORM | Flask-SQLAlchemy |
| 认证 | Flask-Login + Werkzeug |
| 前端 | Bootstrap 5 + Bootstrap Icons |

## 🚀 快速开始

### 1. 克隆项目

```bash
cd office-supplies-management
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 初始化数据库（可选，推荐运行以创建示例数据）

```bash
python init_db.py
```

### 4. 启动应用

```bash
python app.py
```

### 5. 访问系统

浏览器打开 `http://localhost:5000`

## 🔑 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 经理 | manager | manager123 |
| 员工 | employee1 | employee123 |
| 员工 | employee2 | employee123 |

## 📁 项目结构

```
office-supplies-management/
├── app.py                 # Flask 主应用入口
├── config.py              # 配置文件
├── models.py              # 数据库模型定义
├── init_db.py             # 数据库初始化脚本
├── requirements.txt       # Python 依赖
├── routes/                # 路由蓝图
│   ├── auth.py           # 登录/登出
│   ├── main.py           # 仪表盘
│   ├── supplies.py       # 办公用品管理
│   ├── inventory.py      # 库存管理
│   ├── purchase.py       # 采购申请
│   ├── requisition.py    # 领用申请
│   └── approval.py       # 审批中心
├── templates/             # Jinja2 模板
│   ├── base.html         # 基础模板
│   ├── layout.html       # 布局模板（含侧边栏）
│   ├── login.html        # 登录页
│   ├── dashboard.html    # 仪表盘
│   ├── supplies/         # 办公用品页面
│   ├── inventory/        # 库存页面
│   ├── purchase/         # 采购页面
│   ├── requisition/      # 领用页面
│   └── approval/         # 审批页面
├── static/                # 静态资源（可选）
└── office_supplies.db     # SQLite 数据库文件（运行后生成）
```

## 🔄 核心业务流程

### 采购流程
1. 员工/经理 → 新建采购申请 → 提交
2. 经理 → 审批（通过/拒绝）
3. 经理 → 确认到货 → **自动入库**

### 领用流程
1. 员工 → 新建领用申请（系统自动校验库存）
2. 经理 → 审批（通过/拒绝）
3. 经理 → 发放物品 → **自动扣减库存**

### 库存管理
- 支持手动入库/出库（一般用于采购入库和领用出库之外的场景）
- 自动记录所有变动日志
- 低于警戒线自动预警

## 👥 角色权限说明

| 功能 | 员工 | 经理 | 管理员 |
|------|:----:|:----:|:------:|
| 查看办公用品 | ✓ | ✓ | ✓ |
| 新增/编辑办公用品 | ✗ | ✓ | ✓ |
| 删除办公用品 | ✗ | ✗ | ✓ |
| 库存入库/出库 | ✗ | ✓ | ✓ |
| 提交采购/领用申请 | ✓ | ✓ | ✓ |
| 审批申请 | ✗ | ✓ | ✓ |
| 审批中心 | 仅查看自己的 | 全部 | 全部 |

## 📝 License

MIT License
