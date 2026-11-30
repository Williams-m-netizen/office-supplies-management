from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Supply, SupplyCategory

bp = Blueprint('supplies', __name__)

@bp.route('/')
@login_required
def index():
    """办公用品列表"""
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    keyword = request.args.get('keyword', '').strip()
    stock_status = request.args.get('status', '')
    
    query = Supply.query.filter_by(is_active=True)
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    if keyword:
        query = query.filter(
            db.or_(Supply.name.contains(keyword), Supply.code.contains(keyword))
        )
    if stock_status == 'low':
        query = query.filter(Supply.current_stock <= Supply.min_stock)
    elif stock_status == 'out':
        query = query.filter(Supply.current_stock == 0)
    
    supplies = query.order_by(Supply.category_id, Supply.name).paginate(page=page, per_page=20)
    categories = SupplyCategory.query.all()
    
    return render_template('supplies/index.html', 
                         supplies=supplies, 
                         categories=categories,
                         current_category=category_id,
                         keyword=keyword,
                         stock_status=stock_status)

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """新增办公用品"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('supplies.index'))
    
    if request.method == 'POST':
        supply = Supply(
            code=request.form.get('code'),
            name=request.form.get('name'),
            category_id=request.form.get('category_id', type=int),
            specification=request.form.get('specification'),
            unit=request.form.get('unit', '个'),
            price=request.form.get('price', type=float, default=0),
            supplier=request.form.get('supplier'),
            min_stock=request.form.get('min_stock', type=int, default=10),
            current_stock=request.form.get('current_stock', type=int, default=0)
        )
        db.session.add(supply)
        db.session.commit()
        flash('办公用品添加成功', 'success')
        return redirect(url_for('supplies.index'))
    
    categories = SupplyCategory.query.all()
    return render_template('supplies/new.html', categories=categories)

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑办公用品"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('supplies.index'))
    
    supply = Supply.query.get_or_404(id)
    
    if request.method == 'POST':
        supply.code = request.form.get('code')
        supply.name = request.form.get('name')
        supply.category_id = request.form.get('category_id', type=int)
        supply.specification = request.form.get('specification')
        supply.unit = request.form.get('unit', '个')
        supply.price = request.form.get('price', type=float, default=0)
        supply.supplier = request.form.get('supplier')
        supply.min_stock = request.form.get('min_stock', type=int, default=10)
        db.session.commit()
        flash('办公用品更新成功', 'success')
        return redirect(url_for('supplies.index'))
    
    categories = SupplyCategory.query.all()
    return render_template('supplies/edit.html', supply=supply, categories=categories)

@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除办公用品（软删除）"""
    if not current_user.is_admin:
        flash('没有权限', 'danger')
        return redirect(url_for('supplies.index'))
    
    supply = Supply.query.get_or_404(id)
    supply.is_active = False
    db.session.commit()
    flash('办公用品已删除', 'info')
    return redirect(url_for('supplies.index'))

@bp.route('/categories')
@login_required
def categories():
    """分类管理"""
    if not current_user.is_manager:
        flash('没有权限', 'danger')
        return redirect(url_for('supplies.index'))
    
    categories = SupplyCategory.query.all()
    return render_template('supplies/categories.html', categories=categories)

@bp.route('/categories/new', methods=['POST'])
@login_required
def new_category():
    """新增分类"""
    if not current_user.is_manager:
        return jsonify({'error': '无权限'}), 403
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if name:
        cat = SupplyCategory(name=name, description=description)
        db.session.add(cat)
        db.session.commit()
        flash('分类添加成功', 'success')
    
    return redirect(url_for('supplies.categories'))
