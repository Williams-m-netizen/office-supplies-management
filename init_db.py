"""
数据库初始化脚本
创建初始数据：管理员、分类、办公用品等
"""
from app import create_app
from models import db, User, SupplyCategory, Supply

def init_db():
    app = create_app()
    with app.app_context():
        # 清空所有表
        db.drop_all()
        db.create_all()
        
        # 创建管理员
        admin = User(
            username='admin',
            real_name='系统管理员',
            email='admin@company.com',
            department='信息中心',
            phone='13800000000',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # 创建经理
        manager = User(
            username='manager',
            real_name='张经理',
            email='manager@company.com',
            department='行政部',
            phone='13800000001',
            role='manager'
        )
        manager.set_password('manager123')
        db.session.add(manager)
        
        # 创建普通员工
        employee1 = User(
            username='employee1',
            real_name='李小明',
            email='lixm@company.com',
            department='研发部',
            phone='13800000002',
            role='employee'
        )
        employee1.set_password('employee123')
        db.session.add(employee1)
        
        employee2 = User(
            username='employee2',
            real_name='王小红',
            email='wangxh@company.com',
            department='市场部',
            phone='13800000003',
            role='employee'
        )
        employee2.set_password('employee123')
        db.session.add(employee2)
        
        # 创建办公用品分类
        categories = [
            SupplyCategory(name='书写工具', description='笔、本、便签等'),
            SupplyCategory(name='纸类用品', description='A4纸、信封、文件夹等'),
            SupplyCategory(name='办公设备', description='打印机、扫描仪等'),
            SupplyCategory(name='装订用品', description='订书机、回形针、胶带等'),
            SupplyCategory(name='清洁用品', description='纸巾、清洁剂等'),
            SupplyCategory(name='电子耗材', description='墨盒、U盘、电池等'),
            SupplyCategory(name='其他用品', description='其他办公用品')
        ]
        for cat in categories:
            db.session.add(cat)
        
        db.session.flush()
        
        # 创建示例办公用品
        supplies_data = [
            # 书写工具
            {'code': 'PEN001', 'name': '中性笔', 'cat': '书写工具', 'spec': '0.5mm 黑色', 'unit': '支', 'price': 2.5, 'stock': 200, 'min': 50},
            {'code': 'PEN002', 'name': '圆珠笔', 'cat': '书写工具', 'spec': '0.7mm 蓝色', 'unit': '支', 'price': 1.5, 'stock': 150, 'min': 30},
            {'code': 'PEN003', 'name': '笔记本', 'cat': '书写工具', 'spec': 'A5 80页', 'unit': '本', 'price': 8.0, 'stock': 80, 'min': 20},
            {'code': 'PEN004', 'name': '便签纸', 'cat': '书写工具', 'spec': '76x76mm', 'unit': '本', 'price': 3.5, 'stock': 60, 'min': 15},
            
            # 纸类用品
            {'code': 'PAP001', 'name': 'A4复印纸', 'cat': '纸类用品', 'spec': '70g 500张/包', 'unit': '包', 'price': 25.0, 'stock': 30, 'min': 10},
            {'code': 'PAP002', 'name': 'A3复印纸', 'cat': '纸类用品', 'spec': '70g 500张/包', 'unit': '包', 'price': 45.0, 'stock': 15, 'min': 5},
            {'code': 'PAP003', 'name': '档案袋', 'cat': '纸类用品', 'spec': 'A4 牛皮纸', 'unit': '个', 'price': 2.0, 'stock': 100, 'min': 30},
            {'code': 'PAP004', 'name': '文件夹', 'cat': '纸类用品', 'spec': 'A4 双夹', 'unit': '个', 'price': 12.0, 'stock': 45, 'min': 15},
            
            # 装订用品
            {'code': 'BIN001', 'name': '订书机', 'cat': '装订用品', 'spec': '中型', 'unit': '个', 'price': 18.0, 'stock': 25, 'min': 5},
            {'code': 'BIN002', 'name': '订书钉', 'cat': '装订用品', 'spec': '24/6', 'unit': '盒', 'price': 3.0, 'stock': 80, 'min': 20},
            {'code': 'BIN003', 'name': '回形针', 'cat': '装订用品', 'spec': '28mm', 'unit': '盒', 'price': 2.5, 'stock': 60, 'min': 15},
            {'code': 'BIN004', 'name': '透明胶带', 'cat': '装订用品', 'spec': '18mm x 50m', 'unit': '卷', 'price': 5.0, 'stock': 40, 'min': 10},
            
            # 电子耗材
            {'code': 'ELE001', 'name': '打印机墨盒', 'cat': '电子耗材', 'spec': 'HP CF217A 黑色', 'unit': '个', 'price': 180.0, 'stock': 8, 'min': 3},
            {'code': 'ELE002', 'name': 'U盘', 'cat': '电子耗材', 'spec': '32GB USB3.0', 'unit': '个', 'price': 45.0, 'stock': 20, 'min': 5},
            {'code': 'ELE003', 'name': '干电池', 'cat': '电子耗材', 'spec': '5号 4节装', 'unit': '板', 'price': 12.0, 'stock': 35, 'min': 10},
        ]
        
        cat_map = {c.name: c for c in categories}
        for s in supplies_data:
            supply = Supply(
                code=s['code'],
                name=s['name'],
                category_id=cat_map[s['cat']].id,
                specification=s['spec'],
                unit=s['unit'],
                price=s['price'],
                supplier='得力集团',
                min_stock=s['min'],
                current_stock=s['stock']
            )
            db.session.add(supply)
        
        db.session.commit()
        print("✓ 数据库初始化完成！")
        print("\n默认账号：")
        print("  管理员: admin / admin123")
        print("  经理:   manager / manager123")
        print("  员工:   employee1 / employee123")
        print("  员工:   employee2 / employee123")

if __name__ == '__main__':
    init_db()
