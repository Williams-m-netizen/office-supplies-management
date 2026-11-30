# -*- coding: utf-8 -*-
"""单号生成公共工具（实验三重构）：参数化 model + field + prefix，
替代 purchase/requisition 各自重复实现。"""
from datetime import datetime


def generate_doc_no(model, field_name, prefix):
    today = datetime.now().strftime('%Y%m%d')
    field = getattr(model, field_name)
    last = model.query.filter(field.like(f'{prefix}{today}%'))                       .order_by(field.desc()).first()
    seq = int(getattr(last, field_name)[-4:]) + 1 if last else 1
    return f'{prefix}{today}{seq:04d}'
