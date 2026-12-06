# -*- coding: utf-8 -*-
"""
本地网页控制台。运行：python app.py，然后浏览器打开 http://127.0.0.1:8765
只监听本机地址，不对外开放。
"""
import json
import os
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from engine import Engine
from modules import MODULES, default_config, public_schema

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "config.json")
TPL_DIR = os.path.join(BASE, "templates")
GRAB_PATH = os.path.join(BASE, "grab.png")
PORT = 8765

os.makedirs(TPL_DIR, exist_ok=True)
engine = Engine(BASE)
cfg_lock = threading.Lock()


def load_config():
    cfg = default_config()
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        for mid, vals in saved.get("modules", {}).items():
            if mid in cfg["modules"]:
                cfg["modules"][mid].update(vals)
    except FileNotFoundError:
        pass
    except Exception as e:
        engine.log(f"读取 config.json 失败，使用默认配置：{e}", "warn")
    return cfg


def save_config(cfg):
    with cfg_lock:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)


def template_status():
    have = set(os.listdir(TPL_DIR))
    need = sorted({t for m in MODULES for t in m.get("templates", [])})
    return {"have": sorted(have), "need": need}


def grab_window():
    """截取游戏窗口，保存为 grab.png。"""
    import cv2
    import mss
    import numpy as np
    import pygetwindow as gw
    kw = load_config()["modules"]["settings"].get("window_keyword") or "小游戏"
    wins = [w for w in gw.getWindowsWithTitle(kw) if w.width > 200 and w.height > 200 and not w.isMinimized]
    if not wins:
        titles = [f"{w.title!r} {w.width}x{w.height} @({w.left},{w.top}) min={w.isMinimized}"
                  for w in gw.getAllWindows() if w.title.strip()]
        with open(os.path.join(BASE, "windows.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(titles))
        raise RuntimeError(f"找不到标题含「{kw}」的窗口（所有窗口标题已写入 windows.txt）")
    w = max(wins, key=lambda x: x.width * x.height)
    from engine import bring_to_front
    bring_to_front(w)
    with mss.mss() as sct:
        img = np.array(sct.grab({"left": w.left, "top": w.top, "width": w.width, "height": w.height}))
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    cv2.imencode(".png", img)[1].tofile(GRAB_PATH)


def crop_template(name, x, y, w, h):
    import cv2
    import numpy as np
    if not re.fullmatch(r"[A-Za-z0-9_\-]+\.png", name):
        raise ValueError("模板名只能用英文、数字、下划线，并以 .png 结尾")
    img = cv2.imdecode(np.fromfile(GRAB_PATH, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError("请先截图")
    x, y, w, h = map(int, (x, y, w, h))
    if w < 4 or h < 4:
        raise ValueError("框选区域太小")
    part = img[max(0, y):y + h, max(0, x):x + w]
    cv2.imencode(".png", part)[1].tofile(os.path.join(TPL_DIR, name))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, ctype):
        try:
            with open(path, "rb") as f:
                self._send(200, f.read(), ctype)
        except FileNotFoundError:
            self._send(404, {"ok": False, "msg": "not found"})

    def _json_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p in ("/", "/index.html"):
            return self._file(os.path.join(BASE, "web", "index.html"), "text/html; charset=utf-8")
        if p == "/api/schema":
            return self._send(200, public_schema())
        if p == "/api/config":
            return self._send(200, load_config())
        if p == "/api/status":
            return self._send(200, engine.status())
        if p == "/api/logs":
            after = int(parse_qs(u.query).get("after", ["0"])[0])
            return self._send(200, engine.logs_after(after))
        if p == "/api/templates":
            return self._send(200, template_status())
        if p == "/api/grab.png":
            return self._file(GRAB_PATH, "image/png")
        if p.startswith("/api/template/"):
            name = os.path.basename(p[len("/api/template/"):])
            return self._file(os.path.join(TPL_DIR, name), "image/png")
        self._send(404, {"ok": False, "msg": "not found"})

    def do_POST(self):
        # 只接受本页面发起的请求，防止其他网站跨站调用本地接口
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).hostname not in ("127.0.0.1", "localhost"):
            return self._send(403, {"ok": False, "msg": "forbidden"})
        p = urlparse(self.path).path
        try:
            if p == "/api/config":
                body = self._json_body()
                cfg = load_config()
                for mid, vals in body.get("modules", {}).items():
                    if mid in cfg["modules"] and isinstance(vals, dict):
                        cfg["modules"][mid].update(vals)
                save_config(cfg)
                return self._send(200, {"ok": True, "msg": "配置已保存" + ("（重启挂机后生效）" if engine.running else "")})
            if p == "/api/start":
                ok, msg = engine.start(load_config())
                return self._send(200, {"ok": ok, "msg": msg})
            if p == "/api/stop":
                ok, msg = engine.stop()
                return self._send(200, {"ok": ok, "msg": msg})
            if p == "/api/grab":
                grab_window()
                return self._send(200, {"ok": True, "msg": "截图成功"})
            if p == "/api/template":
                b = self._json_body()
                crop_template(b.get("name", ""), b["x"], b["y"], b["w"], b["h"])
                return self._send(200, {"ok": True, "msg": f"已保存模板 {b['name']}"})
            if p == "/api/template/delete":
                name = os.path.basename(self._json_body().get("name", ""))
                path = os.path.join(TPL_DIR, name)
                if os.path.isfile(path):
                    os.remove(path)
                return self._send(200, {"ok": True, "msg": f"已删除 {name}"})
            if p == "/api/state/reset-redeem":
                engine.state["redeemed"] = []
                engine.save_state()
                return self._send(200, {"ok": True, "msg": "已清空兑换记录"})
        except ImportError as e:
            return self._send(200, {"ok": False, "msg": f"缺少依赖：{e.name}，请先 pip install -r requirements.txt"})
        except Exception as e:
            return self._send(200, {"ok": False, "msg": str(e)})
        self._send(404, {"ok": False, "msg": "not found"})


def set_dpi_aware():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass


if __name__ == "__main__":
    set_dpi_aware()
    if "--grab" in sys.argv:
        import time
        time.sleep(6)  # 留时间把游戏窗口切到最前面
        try:
            grab_window()
            print("已保存 grab.png")
        except Exception as e:
            with open(os.path.join(BASE, "grab_error.txt"), "w", encoding="utf-8") as f:
                f.write(str(e))
            print("截图失败：", e)
        sys.exit(0)
    if "--run" in sys.argv:
        # 无界面直接按 config.json 挂机，日志写入 run.log；在 stop.flag 出现时停止
        import time
        flag = os.path.join(BASE, "stop.flag")
        rflag = os.path.join(BASE, "restart.flag")
        for f in (flag, rflag):
            if os.path.exists(f):
                os.remove(f)
        logf = open(os.path.join(BASE, "run.log"), "a", encoding="utf-8")
        orig = engine.log

        def tee(msg, level="info"):
            orig(msg, level)
            logf.write(f"{time.strftime('%H:%M:%S')} [{level}] {msg}\n")
            logf.flush()
        engine.log = tee
        ok, msg = engine.start(load_config())
        engine.log(msg)
        limit = float(os.environ.get("RUN_MINUTES", "0") or 0) * 60
        t0 = time.time()
        while engine.running:
            if os.path.exists(flag) or os.path.exists(rflag) or (limit and time.time() - t0 > limit):
                engine.stop()
            time.sleep(1)
        sys.exit(0)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"控制台已启动：{url}  （关闭这个窗口即退出）")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
