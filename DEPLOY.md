# 部署说明

## 本地启动
pip install -r requirements.txt
python init_db.py
python app.py

默认账号 admin/admin123 manager/manager123

## Docker
cp .env.example .env
vi .env
SECRET_KEY=your-key
docker compose up -d --build

## 常见问题
- 端口占用：taskkill /PID <pid> /F
- 外部打不开：放行防火墙、检查 host=0.0.0.0
- 登录失败：必须先跑 python init_db.py
