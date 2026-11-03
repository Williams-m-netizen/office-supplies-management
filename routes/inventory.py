from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Supply, InventoryRecord

bp = Blueprint('inventory', __name__)

@bp.route('/')
@login_required
def index():
    """库存总览"""
    page = request.args.get('page', 1, type=int)
    keyword = request.args.get('keyword', '').strip()
    stock_status = request.args.get('status', '')
    
    query = Supply.query.filter_by(is_active=True)
    
    if keyword:
        query = query.filter(
            db.or_(Supply.name.contains(keyword), Supply.code.contains(keyword))
        )
    if stock_status == 'low':
        query = query.filter(Supply.current_stock <= Supply.min_stock)
    elif stock_status == 'out':
        query = query.filter(Supply.current_stock == 0)
    
    supplies = query.order_by(Supply.current_stock.asc()).paginate(page=page, per_page=20)
    low_stock_count = Supply.query.filter(Supply.current_stock <= Supply.min_stock, Supply.is_active == True).count()
    out_of_stock_count = Supply.query.filter(Supply.current_stock == 0, Supply.is_active == True).count()
    
    return render_template('inventory/index.html', 
                         supplies=supplies,
                         keyword=keyword,
                         stock_status=stock_status,
                         low_stock_count=low_stock_count,
                         out_of_stock_count=out_of_stock_count)

@bp.route('/<int:id>')
@login_required
def detail(id):
    """库存详情"""
    supply = Supply.query.get_or_404(id)
    records = InventoryRecord.query.filter_by(supply_id=id).order_by(InventoryRecord.created_at.desc()).limit(50).all()
    return render_template('inventory/detail.html', supply=supply, records=records)

@bp.route('/<int:id>/stock-in', methods=['POST'])
@login_required
def stock_in(id):
    """入库操作"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('inventory.index'))
    
    supply = Supply.query.get_or_404(id)
    quantity = request.form.get('quantity', type=int)
    reason = request.form.get('reason', '').strip()
    
    if quantity and quantity > 0:
        old_stock = supply.current_stock
        supply.current_stock = old_stock + quantity
        
        record = InventoryRecord(
            supply_id=id,
            type='in',
            quantity=quantity,
            balance=supply.current_stock,
            reason=reason or '直接入库',
            operator=current_user.real_name
        )
        db.session.add(record)
        db.session.commit()
        flash(f'入库成功！{supply.name} +{quantity}，当前库存 {supply.current_stock}', 'success')
    else:
        flash('请输入有效的入库数量', 'danger')
    
    return redirect(url_for('inventory.detail', id=id))

@bp.route('/<int:id>/stock-out', methods=['POST'])
@login_required
def stock_out(id):
    """出库操作（直接出库，非领用流程）"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('inventory.index'))
    
    supply = Supply.query.get_or_404(id)
    quantity = request.form.get('quantity', type=int)
    reason = request.form.get('reason', '').strip()
    
    if quantity and quantity > 0:
        if supply.current_stock < quantity:
            flash(f'库存不足！当前库存 {supply.current_stock}', 'danger')
            return redirect(url_for('inventory.detail', id=id))
        
        old_stock = supply.current_stock
        supply.current_stock = old_stock - quantity
        
        record = InventoryRecord(
            supply_id=id,
            type='out',
            quantity=quantity,
            balance=supply.current_stock,
            reason=reason or '直接出库',
            operator=current_user.real_name
        )
        db.session.add(record)
        db.session.commit()
        flash(f'出库成功！{supply.name} -{quantity}，当前库存 {supply.current_stock}', 'success')
    else:
        flash('请输入有效的出库数量', 'danger')
    
    return redirect(url_for('inventory.detail', id=id))

@bp.route('/records')
@login_required
def records():
    """库存变动记录"""
    page = request.args.get('page', 1, type=int)
    record_type = request.args.get('type', '')
    
    query = InventoryRecord.query
    
    if record_type in ['in', 'out']:
        query = query.filter_by(type=record_type)
    
    records = query.order_by(InventoryRecord.created_at.desc()).paginate(page=page, per_page=30)
    return render_template('inventory/records.html', records=records, record_type=record_type)
