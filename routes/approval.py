from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from models import PurchaseRequest, Requisition, ApprovalRecord

bp = Blueprint('approval', __name__)

@bp.route('/')
@login_required
def index():
    """审批中心"""
    if not current_user.is_manager:
        # 普通员工只能看自己提交的申请状态
        my_purchase = PurchaseRequest.query.filter_by(requester_id=current_user.id).order_by(PurchaseRequest.created_at.desc()).limit(10).all()
        my_requisition = Requisition.query.filter_by(requester_id=current_user.id).order_by(Requisition.created_at.desc()).limit(10).all()
        return render_template('approval/index.html', 
                             my_purchase=my_purchase,
                             my_requisition=my_requisition,
                             is_manager=False)
    
    # 待审批
    pending_purchase = PurchaseRequest.query.filter_by(status='pending').order_by(PurchaseRequest.created_at.desc()).all()
    pending_requisition = Requisition.query.filter_by(status='pending').order_by(Requisition.created_at.desc()).all()
    
    # 已处理
    approved_purchase = PurchaseRequest.query.filter(PurchaseRequest.status.in_(['approved', 'ordered', 'received'])).order_by(PurchaseRequest.created_at.desc()).limit(20).all()
    rejected_purchase = PurchaseRequest.query.filter_by(status='rejected').order_by(PurchaseRequest.created_at.desc()).limit(10).all()
    approved_requisition = Requisition.query.filter(Requisition.status.in_(['approved', 'issued'])).order_by(Requisition.created_at.desc()).limit(20).all()
    rejected_requisition = Requisition.query.filter_by(status='rejected').order_by(Requisition.created_at.desc()).limit(10).all()
    
    return render_template('approval/index.html',
                         pending_purchase=pending_purchase,
                         pending_requisition=pending_requisition,
                         approved_purchase=approved_purchase,
                         rejected_purchase=rejected_purchase,
                         approved_requisition=approved_requisition,
                         rejected_requisition=rejected_requisition,
                         is_manager=True)
