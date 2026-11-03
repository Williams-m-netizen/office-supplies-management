from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import db, Supply, PurchaseRequest, Requisition, ApprovalRecord, InventoryRecord
from sqlalchemy import func

bp = Blueprint('main', __name__)

@bp.route('/')
@login_required
def dashboard():
    # 统计数据
    total_supplies = Supply.query.filter_by(is_active=True).count()
    low_stock = Supply.query.filter(Supply.current_stock <= Supply.min_stock, Supply.is_active == True).all()
    
    # 采购申请统计
    my_pending_purchase = PurchaseRequest.query.filter_by(requester_id=current_user.id, status='pending').count()
    pending_purchase_count = PurchaseRequest.query.filter_by(status='pending').count()
    approved_purchase_month = PurchaseRequest.query.filter(
        PurchaseRequest.status.in_(['approved', 'ordered', 'received'])
    ).count()
    
    # 领用统计
    my_pending_requisition = Requisition.query.filter_by(requester_id=current_user.id, status='pending').count()
    pending_requisition_count = Requisition.query.filter_by(status='pending').count()
    total_requisition_month = Requisition.query.count()
    
    # 待我审批
    my_approval_purchase = ApprovalRecord.query.join(PurchaseRequest).filter(
        ApprovalRecord.approver_id == current_user.id,
        PurchaseRequest.status == 'pending',
        ApprovalRecord.step == PurchaseRequest.current_step
    ).count() if current_user.is_manager else 0
    
    my_approval_requisition = ApprovalRecord.query.join(Requisition).filter(
        ApprovalRecord.approver_id == current_user.id,
        Requisition.status == 'pending',
        ApprovalRecord.step == Requisition.current_step
    ).count() if current_user.is_manager else 0
    
    # 最近采购申请
    recent_purchases = PurchaseRequest.query.order_by(PurchaseRequest.created_at.desc()).limit(5).all()
    
    # 最近领用单
    recent_requisitions = Requisition.query.order_by(Requisition.created_at.desc()).limit(5).all()
    
    stats = {
        'total_supplies': total_supplies,
        'low_stock_count': len(low_stock),
        'pending_purchase': pending_purchase_count,
        'my_pending_purchase': my_pending_purchase,
        'approved_purchase': approved_purchase_month,
        'pending_requisition': pending_requisition_count,
        'my_pending_requisition': my_pending_requisition,
        'total_requisition': total_requisition_month,
        'my_approval_count': my_approval_purchase + my_approval_requisition,
    }
    
    return render_template('dashboard.html', 
                         stats=stats,
                         low_stock=low_stock,
                         recent_purchases=recent_purchases,
                         recent_requisitions=recent_requisitions)
