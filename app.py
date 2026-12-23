# -*- coding: utf-8 -*-
"""
本地网页控制台。运行：python app.py，然后浏览器打开 http://127.0.0.1:8765
默认只监听本机地址。加 --remote 参数时监听所有网卡（配合 Tailscale 在外网用手机访问），
此时除本机外的访问都需要输入 remote_password.txt 里的密码。
"""
import hashlib
import hmac
import json
import secrets
import time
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
REMOTE = "--remote" in sys.argv
PWD_PATH = os.path.join(BASE, "remote_password.txt")


def load_password():
    try:
        with open(PWD_PATH, encoding="utf-8") as f:
            pwd = f.read().strip()
        if pwd:
            return pwd
    except FileNotFoundError:
        pass
    pwd = "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8))
    with open(PWD_PATH, "w", encoding="utf-8") as f:
        f.write(pwd)
    return pwd


PASSWORD = load_password() if REMOTE else ""
# 登录凭证由密码派生：改了密码，旧的登录自动失效
TOKEN = hashlib.sha256(("fkssj-bot:" + PASSWORD).encode("utf-8")).hexdigest() if REMOTE else ""

LOGIN_HTML = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>登录 · 水世界控制台</title>
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:#0b1a24;color:#dce9ee;font:16px/1.5 "Microsoft YaHei","PingFang SC",system-ui,sans-serif}
form{background:#11252f;border:1px solid #22414f;border-radius:14px;padding:28px 24px;width:min(320px,88vw)}
h1{font-size:19px;margin:0 0 16px}input{width:100%;box-sizing:border-box;font:inherit;padding:10px 12px;
border-radius:9px;border:1px solid #22414f;background:#0c1e27;color:#dce9ee;margin-bottom:14px}
button{width:100%;font:inherit;font-weight:600;padding:10px;border:0;border-radius:9px;background:#3cc6b4;color:#06221e}
.err{color:#ef6b5e;font-size:14px;margin:-4px 0 12px}</style></head><body>
<form method="post" action="/login"><h1>水世界 · 挂机控制台</h1>__ERR__
<input type="password" name="password" placeholder="访问密码" autofocus autocomplete="current-password">
<button type="submit">进入</button></form></body></html>"""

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

    def _is_local(self):
        return self.client_address[0] in ("127.0.0.1", "::1")

    def _authed(self):
        if not REMOTE or self._is_local():
            return True
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "ssj" and hmac.compare_digest(v, TOKEN):
                return True
        return False

    def _redirect(self, to, cookie=None):
        self.send_response(303)
        self.send_header("Location", to)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _deny(self, p):
        if p.startswith("/api/"):
            return self._send(401, {"ok": False, "msg": "请先登录"})
        return self._redirect("/login")

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p == "/login":
            return self._send(200, LOGIN_HTML.replace("__ERR__", ""), "text/html; charset=utf-8")
        if not self._authed():
            return self._deny(p)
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
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        if origin and origin != "null" and urlparse(origin).hostname not in ("127.0.0.1", "localhost", host):
            return self._send(403, {"ok": False, "msg": "forbidden"})
        p = urlparse(self.path).path
        if p == "/login":
            n = int(self.headers.get("Content-Length") or 0)
            pwd = parse_qs(self.rfile.read(min(n, 4096)).decode("utf-8", "ignore")).get("password", [""])[0]
            if REMOTE and hmac.compare_digest(pwd.strip(), PASSWORD):
                cookie = f"ssj={TOKEN}; Path=/; Max-Age=2592000; HttpOnly; SameSite=Strict"
                return self._redirect("/", cookie)
            time.sleep(1.5)  # 减慢暴力猜密码
            err = '<div class="err">密码不对</div>'
            return self._send(200, LOGIN_HTML.replace("__ERR__", err), "text/html; charset=utf-8")
        if not self._authed():
            return self._deny(p)
        try:
            if p == "/api/config":
                body = self._json_body()
                cfg = load_config()
                for mid, vals in body.get("modules", {}).items():
                    if mid in cfg["modules"] and isinstance(vals, dict):
                        cfg["modules"][mid].update(vals)
                save_config(cfg)
                return self._send(200, {"ok": True, "msg": "配置已保存，挂机中的脚本下一轮自动生效"})
            if p == "/api/start":
                ok, msg = engine.start(load_config(), load_config)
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


def disable_quickedit():
    """关掉命令行窗口的「快速编辑」：否则在窗口里点一下就会进入「选择」状态，脚本整个卡住。"""
    if os.name != "nt":
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-10)          # STD_INPUT_HANDLE
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            # 去掉 ENABLE_QUICK_EDIT_MODE(0x40)，保留 ENABLE_EXTENDED_FLAGS(0x80)
            k.SetConsoleMode(h, (mode.value & ~0x0040) | 0x0080)
    except Exception:
        pass


if __name__ == "__main__":
    disable_quickedit()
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
        ok, msg = engine.start(load_config(), load_config)
        engine.log(msg)
        limit = float(os.environ.get("RUN_MINUTES", "0") or 0) * 60
        t0 = time.time()
        while engine.running:
            if os.path.exists(flag) or os.path.exists(rflag) or (limit and time.time() - t0 > limit):
                engine.stop()
            time.sleep(1)
        sys.exit(0)
    server = ThreadingHTTPServer(("0.0.0.0" if REMOTE else "127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"控制台已启动：{url}  （关闭这个窗口即退出）")
    if REMOTE:
        print(f"远程访问已开启：手机打开 http://<电脑的 Tailscale 地址>:{PORT}")
        print(f"访问密码：{PASSWORD}  （在 remote_password.txt 里，可自行修改后重启）")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
