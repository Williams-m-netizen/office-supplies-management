from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120))
    department = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    role = db.Column(db.String(20), nullable=False, default='employee')  # employee, manager, admin
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联
    purchase_requests = db.relationship('PurchaseRequest', backref='requester', lazy=True, foreign_keys='PurchaseRequest.requester_id')
    requisitions = db.relationship('Requisition', backref='requester', lazy=True, foreign_keys='Requisition.requester_id')
    approvals = db.relationship('ApprovalRecord', backref='approver', lazy=True, foreign_keys='ApprovalRecord.approver_id')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_manager(self):
        return self.role in ['admin', 'manager']


class SupplyCategory(db.Model):
    """办公用品分类"""
    __tablename__ = 'supply_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    supplies = db.relationship('Supply', backref='category', lazy=True)


class Supply(db.Model):
    """办公用品"""
    __tablename__ = 'supplies'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('supply_categories.id'))
    specification = db.Column(db.String(200))
    unit = db.Column(db.String(20), default='个')
    price = db.Column(db.Float, default=0)
    supplier = db.Column(db.String(100))
    min_stock = db.Column(db.Integer, default=10)  # 最低库存警戒线
    current_stock = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    inventory_records = db.relationship('InventoryRecord', backref='supply', lazy=True)
    purchase_items = db.relationship('PurchaseItem', backref='supply', lazy=True)
    requisition_items = db.relationship('RequisitionItem', backref='supply', lazy=True)


class InventoryRecord(db.Model):
    """库存变动记录"""
    __tablename__ = 'inventory_records'
    
    id = db.Column(db.Integer, primary_key=True)
    supply_id = db.Column(db.Integer, db.ForeignKey('supplies.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # in(入库), out(出库)
    quantity = db.Column(db.Integer, nullable=False)
    balance = db.Column(db.Integer, nullable=False)  # 变动后余额
    reason = db.Column(db.String(200))
    related_id = db.Column(db.Integer)  # 关联采购单/领用单ID
    operator = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now)


class PurchaseRequest(db.Model):
    """采购申请单"""
    __tablename__ = 'purchase_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_no = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    department = db.Column(db.String(50))
    total_amount = db.Column(db.Float, default=0)
    urgency = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, ordered, received
    remark = db.Column(db.Text)
    current_step = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    items = db.relationship('PurchaseItem', backref='purchase_request', lazy=True, cascade='all, delete-orphan')
    approvals = db.relationship('ApprovalRecord', backref='purchase_request', lazy=True, foreign_keys='ApprovalRecord.purchase_request_id')


class PurchaseItem(db.Model):
    """采购申请明细"""
    __tablename__ = 'purchase_items'
    
    id = db.Column(db.Integer, primary_key=True)
    purchase_request_id = db.Column(db.Integer, db.ForeignKey('purchase_requests.id'), nullable=False)
    supply_id = db.Column(db.Integer, db.ForeignKey('supplies.id'))
    item_name = db.Column(db.String(100), nullable=False)
    specification = db.Column(db.String(200))
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, default=0)
    amount = db.Column(db.Float, default=0)
    remark = db.Column(db.String(200))


class Requisition(db.Model):
    """领用单"""
    __tablename__ = 'requisitions'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_no = db.Column(db.String(50), unique=True, nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    department = db.Column(db.String(50))
    purpose = db.Column(db.String(200))
    total_items = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, issued
    remark = db.Column(db.Text)
    current_step = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    items = db.relationship('RequisitionItem', backref='requisition', lazy=True, cascade='all, delete-orphan')
    approvals = db.relationship('ApprovalRecord', backref='requisition', lazy=True, foreign_keys='ApprovalRecord.requisition_id')


class RequisitionItem(db.Model):
    """领用明细"""
    __tablename__ = 'requisition_items'
    
    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    supply_id = db.Column(db.Integer, db.ForeignKey('supplies.id'))
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit = db.Column(db.String(20), default='个')
    remark = db.Column(db.String(200))


class ApprovalRecord(db.Model):
    """审批记录"""
    __tablename__ = 'approval_records'
    
    id = db.Column(db.Integer, primary_key=True)
    purchase_request_id = db.Column(db.Integer, db.ForeignKey('purchase_requests.id'))
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'))
    step = db.Column(db.Integer, nullable=False)
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # approve, reject
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class OperationLog(db.Model):
    """操作日志"""
    __tablename__ = 'operation_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(50), nullable=False)
    target_type = db.Column(db.String(50))
    target_id = db.Column(db.Integer)
    detail = db.Column(db.String(500))
    ip_address = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now)
