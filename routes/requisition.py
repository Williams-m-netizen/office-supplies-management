from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Supply, Requisition, RequisitionItem, ApprovalRecord, InventoryRecord
from datetime import datetime

bp = Blueprint('requisition', __name__)

def generate_requisition_no():
    """生成领用单号"""
    today = datetime.now().strftime('%Y%m%d')
    last = Requisition.query.filter(
        Requisition.requisition_no.like(f'RQ{today}%')
    ).order_by(Requisition.requisition_no.desc()).first()
    
    if last:
        seq = int(last.requisition_no[-4:]) + 1
    else:
        seq = 1
    return f'RQ{today}{seq:04d}'

@bp.route('/')
@login_required
def index():
    """领用单列表"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '').strip()
    mine_only = request.args.get('mine', '')
    
    query = Requisition.query
    
    if status:
        query = query.filter_by(status=status)
    if keyword:
        query = query.filter(
            db.or_(Requisition.purpose.contains(keyword), 
                   Requisition.requisition_no.contains(keyword))
        )
    if mine_only == '1':
        query = query.filter_by(requester_id=current_user.id)
    
    # 普通员工只能看自己的
    if not current_user.is_manager:
        query = query.filter_by(requester_id=current_user.id)
    
    requisitions = query.order_by(Requisition.created_at.desc()).paginate(page=page, per_page=20)
    
    return render_template('requisition/index.html', 
                         requisitions=requisitions,
                         status=status,
                         keyword=keyword,
                         mine_only=mine_only)

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """新建领用单"""
    if request.method == 'POST':
        purpose = request.form.get('purpose', '').strip()
        remark = request.form.get('remark', '').strip()
        
        supply_ids = request.form.getlist('supply_id[]')
        item_names = request.form.getlist('item_name[]')
        quantities = request.form.getlist('quantity[]')
        item_remarks = request.form.getlist('item_remark[]')
        
        # 验证库存
        for i, sid in enumerate(supply_ids):
            if sid:
                supply = Supply.query.get(int(sid))
                qty = int(quantities[i]) if quantities[i] else 1
                if supply and supply.current_stock < qty:
                    flash(f'库存不足：{supply.name}，当前库存 {supply.current_stock}', 'danger')
                    return redirect(url_for('requisition.new'))
        
        if not supply_ids:
            flash('请至少添加一个领用物品', 'danger')
            return redirect(url_for('requisition.new'))
        
        requisition = Requisition(
            requisition_no=generate_requisition_no(),
            requester_id=current_user.id,
            department=current_user.department,
            purpose=purpose,
            status='pending',
            remark=remark,
            current_step=1
        )
        
        total_items = 0
        for i, sid in enumerate(supply_ids):
            if sid:
                supply = Supply.query.get(int(sid))
                qty = int(quantities[i]) if quantities[i] else 1
                total_items += qty
                
                item = RequisitionItem(
                    supply_id=int(sid),
                    item_name=item_names[i].strip() if item_names[i] else supply.name,
                    quantity=qty,
                    unit=supply.unit if supply else '个',
                    remark=item_remarks[i].strip() if item_remarks[i] else ''
                )
                requisition.items.append(item)
        
        requisition.total_items = total_items
        db.session.add(requisition)
        db.session.commit()
        
        flash(f'领用申请创建成功！单号：{requisition.requisition_no}', 'success')
        return redirect(url_for('requisition.detail', id=requisition.id))
    
    supplies = Supply.query.filter_by(is_active=True).order_by(Supply.name).all()
    return render_template('requisition/new.html', supplies=supplies)

@bp.route('/<int:id>')
@login_required
def detail(id):
    """领用单详情"""
    requisition = Requisition.query.get_or_404(id)
    
    if not current_user.is_manager and requisition.requester_id != current_user.id:
        flash('没有权限查看', 'danger')
        return redirect(url_for('requisition.index'))
    
    approvals = ApprovalRecord.query.filter_by(requisition_id=id).order_by(ApprovalRecord.step).all()
    
    return render_template('requisition/detail.html', 
                         requisition=requisition,
                         approvals=approvals)

@bp.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    """经理审批领用单"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('requisition.index'))
    
    requisition = Requisition.query.get_or_404(id)
    action = request.form.get('action')
    comment = request.form.get('comment', '').strip()
    
    if requisition.status != 'pending':
        flash('该申请已处理', 'warning')
        return redirect(url_for('requisition.detail', id=id))
    
    if action == 'approve':
        # 二次检查库存
        for item in requisition.items:
            supply = Supply.query.get(item.supply_id)
            if supply and supply.current_stock < item.quantity:
                flash(f'审批失败！库存不足：{supply.name}，当前库存 {supply.current_stock}', 'danger')
                return redirect(url_for('requisition.detail', id=id))
        
        approval = ApprovalRecord(
            requisition_id=id,
            step=1,
            approver_id=current_user.id,
            action='approve',
            comment=comment or '审批通过'
        )
        requisition.status = 'approved'
        requisition.current_step = 2
        db.session.add(approval)
        db.session.commit()
        flash('审批通过！', 'success')
    
    elif action == 'reject':
        approval = ApprovalRecord(
            requisition_id=id,
            step=1,
            approver_id=current_user.id,
            action='reject',
            comment=comment or '审批拒绝'
        )
        requisition.status = 'rejected'
        db.session.add(approval)
        db.session.commit()
        flash('已拒绝该申请', 'info')
    
    return redirect(url_for('requisition.detail', id=id))

@bp.route('/<int:id>/issue', methods=['POST'])
@login_required
def issue(id):
    """发放办公用品，自动扣减库存"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('requisition.index'))
    
    requisition = Requisition.query.get_or_404(id)
    
    if requisition.status != 'approved':
        flash('只有已审批的领用单才能发放', 'warning')
        return redirect(url_for('requisition.detail', id=id))
    
    # 扣减库存
    for item in requisition.items:
        if item.supply_id:
            supply = Supply.query.get(item.supply_id)
            if supply:
                supply.current_stock -= item.quantity
                
                record = InventoryRecord(
                    supply_id=supply.id,
                    type='out',
                    quantity=item.quantity,
                    balance=supply.current_stock,
                    reason=f'领用出库 - {requisition.requisition_no}',
                    related_id=requisition.id,
                    operator=current_user.real_name
                )
                db.session.add(record)
    
    requisition.status = 'issued'
    db.session.commit()
    flash('办公用品已发放！', 'success')
    return redirect(url_for('requisition.detail', id=id))

@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除领用单"""
    requisition = Requisition.query.get_or_404(id)
    
    if requisition.requester_id != current_user.id and not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('requisition.index'))
    
    if requisition.status not in ['pending', 'rejected']:
        flash('已审批的领用单不能删除', 'warning')
        return redirect(url_for('requisition.detail', id=id))
    
    db.session.delete(requisition)
    db.session.commit()
    flash('领用单已删除', 'info')
    return redirect(url_for('requisition.index'))
