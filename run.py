# -*- coding: utf-8 -*-
"""本機開發啟動入口。

    python run.py            # http://127.0.0.1:5000
    PORT=8000 python run.py  # 換埠號

正式環境請用 gunicorn（見 README）。
"""
import os

from app import create_app

app = create_app(os.environ.get("APP_ENV", "development"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = os.environ.get("APP_ENV", "development") == "development"
    app.run(host=host, port=port, debug=debug)
