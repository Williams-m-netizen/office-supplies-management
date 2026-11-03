from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Supply, PurchaseRequest, PurchaseItem, ApprovalRecord, InventoryRecord
from datetime import datetime

bp = Blueprint('purchase', __name__)

def generate_request_no():
    """生成采购申请单号"""
    today = datetime.now().strftime('%Y%m%d')
    last = PurchaseRequest.query.filter(
        PurchaseRequest.request_no.like(f'PR{today}%')
    ).order_by(PurchaseRequest.request_no.desc()).first()
    
    if last:
        seq = int(last.request_no[-4:]) + 1
    else:
        seq = 1
    return f'PR{today}{seq:04d}'

@bp.route('/')
@login_required
def index():
    """采购申请列表"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '').strip()
    mine_only = request.args.get('mine', '')
    
    query = PurchaseRequest.query
    
    if status:
        query = query.filter_by(status=status)
    if keyword:
        query = query.filter(
            db.or_(PurchaseRequest.title.contains(keyword), 
                   PurchaseRequest.request_no.contains(keyword))
        )
    if mine_only == '1':
        query = query.filter_by(requester_id=current_user.id)
    
    # 普通员工只能看自己的，管理员和经理可以看所有
    if not current_user.is_manager:
        query = query.filter_by(requester_id=current_user.id)
    
    requests = query.order_by(PurchaseRequest.created_at.desc()).paginate(page=page, per_page=20)
    
    return render_template('purchase/index.html', 
                         requests=requests,
                         status=status,
                         keyword=keyword,
                         mine_only=mine_only)

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """新建采购申请"""
    if request.method == 'POST':
        title = request.form.get('title').strip()
        urgency = request.form.get('urgency', 'normal')
        remark = request.form.get('remark', '').strip()
        
        # 获取物品列表
        item_names = request.form.getlist('item_name[]')
        supply_ids = request.form.getlist('supply_id[]')
        specs = request.form.getlist('specification[]')
        quantities = request.form.getlist('quantity[]')
        unit_prices = request.form.getlist('unit_price[]')
        item_remarks = request.form.getlist('item_remark[]')
        
        if not item_names:
            flash('请至少添加一个采购物品', 'danger')
            return redirect(url_for('purchase.new'))
        
        purchase_request = PurchaseRequest(
            request_no=generate_request_no(),
            title=title,
            requester_id=current_user.id,
            department=current_user.department,
            urgency=urgency,
            status='pending',
            remark=remark,
            current_step=1
        )
        
        total_amount = 0
        for i, name in enumerate(item_names):
            if name.strip():
                qty = int(quantities[i]) if quantities[i] else 1
                price = float(unit_prices[i]) if unit_prices[i] else 0
                amount = qty * price
                total_amount += amount
                
                item = PurchaseItem(
                    supply_id=int(supply_ids[i]) if supply_ids[i] else None,
                    item_name=name.strip(),
                    specification=specs[i].strip() if specs[i] else '',
                    quantity=qty,
                    unit_price=price,
                    amount=amount,
                    remark=item_remarks[i].strip() if item_remarks[i] else ''
                )
                purchase_request.items.append(item)
        
        purchase_request.total_amount = total_amount
        db.session.add(purchase_request)
        db.session.commit()
        
        flash(f'采购申请创建成功！单号：{purchase_request.request_no}', 'success')
        return redirect(url_for('purchase.detail', id=purchase_request.id))
    
    supplies = Supply.query.filter_by(is_active=True).order_by(Supply.name).all()
    return render_template('purchase/new.html', supplies=supplies)

@bp.route('/<int:id>')
@login_required
def detail(id):
    """采购申请详情"""
    purchase_request = PurchaseRequest.query.get_or_404(id)
    
    # 权限检查
    if not current_user.is_manager and purchase_request.requester_id != current_user.id:
        flash('没有权限查看', 'danger')
        return redirect(url_for('purchase.index'))
    
    approvals = ApprovalRecord.query.filter_by(purchase_request_id=id).order_by(ApprovalRecord.step).all()
    
    return render_template('purchase/detail.html', 
                         purchase_request=purchase_request,
                         approvals=approvals)

@bp.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    """经理审批通过采购申请"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('purchase.index'))
    
    purchase_request = PurchaseRequest.query.get_or_404(id)
    action = request.form.get('action')
    comment = request.form.get('comment', '').strip()
    
    if purchase_request.status != 'pending':
        flash('该申请已处理', 'warning')
        return redirect(url_for('purchase.detail', id=id))
    
    if action == 'approve':
        approval = ApprovalRecord(
            purchase_request_id=id,
            step=1,
            approver_id=current_user.id,
            action='approve',
            comment=comment or '审批通过'
        )
        purchase_request.status = 'approved'
        purchase_request.current_step = 2
        db.session.add(approval)
        db.session.commit()
        flash('审批通过！', 'success')
    
    elif action == 'reject':
        approval = ApprovalRecord(
            purchase_request_id=id,
            step=1,
            approver_id=current_user.id,
            action='reject',
            comment=comment or '审批拒绝'
        )
        purchase_request.status = 'rejected'
        db.session.add(approval)
        db.session.commit()
        flash('已拒绝该申请', 'info')
    
    return redirect(url_for('purchase.detail', id=id))

@bp.route('/<int:id>/receive', methods=['POST'])
@login_required
def receive(id):
    """确认采购到货，自动入库"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('purchase.index'))
    
    purchase_request = PurchaseRequest.query.get_or_404(id)
    
    if purchase_request.status not in ['approved', 'ordered']:
        flash('只有已批准的采购单才能确认到货', 'warning')
        return redirect(url_for('purchase.detail', id=id))
    
    # 入库
    for item in purchase_request.items:
        if item.supply_id:
            supply = Supply.query.get(item.supply_id)
            if supply:
                old_stock = supply.current_stock
                supply.current_stock = old_stock + item.quantity
                
                record = InventoryRecord(
                    supply_id=supply.id,
                    type='in',
                    quantity=item.quantity,
                    balance=supply.current_stock,
                    reason=f'采购入库 - {purchase_request.request_no}',
                    related_id=purchase_request.id,
                    operator=current_user.real_name
                )
                db.session.add(record)
    
    purchase_request.status = 'received'
    db.session.commit()
    flash('采购已入库！', 'success')
    return redirect(url_for('purchase.detail', id=id))

@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除采购申请"""
    purchase_request = PurchaseRequest.query.get_or_404(id)
    
    if purchase_request.requester_id != current_user.id and not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('purchase.index'))
    
    if purchase_request.status not in ['pending', 'rejected']:
        flash('已审批的申请不能删除', 'warning')
        return redirect(url_for('purchase.detail', id=id))
    
    db.session.delete(purchase_request)
    db.session.commit()
    flash('申请已删除', 'info')
    return redirect(url_for('purchase.index'))
