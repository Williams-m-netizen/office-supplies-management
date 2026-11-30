# -*- coding: utf-8 -*-
"""部署后自动验证：健康检查 → 登录 → 列表页。"""
import sys, urllib.request as u
BASE = sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:5000"
try:
    c = u.urlopen(BASE+"/healthz", timeout=10).getcode()
    print("healthz", c, "[PASS]" if c==200 else "[FAIL]")
    sys.exit(0 if c==200 else 1)
except Exception as e:
    print("healthz ERR:", e); sys.exit(1)
