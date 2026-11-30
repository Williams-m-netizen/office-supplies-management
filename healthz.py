# -*- coding: utf-8 -*-
"""注册 /healthz 路由到 Flask 应用（实验七加固二）。
用法：import healthz; healthz.register_healthz(app, db)
""" 
from sqlalchemy import text

def register_healthz(app, db):
    @app.route("/healthz")
    def healthz():
        try:
            db.session.execute(text("SELECT 1"))
            ok = True
        except Exception:
            ok = False
        return ({"status":"ok" if ok else "degraded", "db":ok, "app":"office-supplies-management"},
                200 if ok else 503)
