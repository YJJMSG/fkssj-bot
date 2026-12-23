# -*- coding: utf-8 -*-
"""挂机引擎：截图识别 + 模拟点击，在后台线程里按模块轮流执行。"""
import collections
import datetime
import json
import os
import random
import sys
import threading
import time
import traceback

from modules import MODULES, HANDLERS, precheck


class StopRequested(Exception):
    pass


def in_hours(spec):
    spec = (spec or "").strip()
    if not spec or spec == "全天":
        return True
    now = datetime.datetime.now()
    cur = now.hour * 60 + now.minute
    for part in spec.replace("，", ",").replace("\n", ",").split(","):
        part = part.strip().replace("：", ":")
        if "-" not in part:
            continue
        try:
            a, b = part.split("-")
            ah, am = map(int, a.split(":"))
            bh, bm = map(int, b.split(":"))
        except ValueError:
            continue
        s, e = ah * 60 + am, bh * 60 + bm
        if (s <= e and s <= cur < e) or (s > e and (cur >= s or cur < e)):
            return True
    return False


def bring_to_front(win):
    """把窗口放到最前面（绕过 Windows 的前台锁）。"""
    try:
        if sys.platform == "win32":
            import ctypes
            u = ctypes.windll.user32
            hwnd = win._hWnd
            u.keybd_event(0x12, 0, 0, 0)          # 按下 Alt，解除前台锁
            u.ShowWindow(hwnd, 9)                 # SW_RESTORE
            u.SetForegroundWindow(hwnd)
            u.BringWindowToTop(hwnd)
            u.keybd_event(0x12, 0, 2, 0)          # 松开 Alt
        else:
            win.activate()
    except Exception:
        try:
            win.minimize(); time.sleep(0.3); win.restore()
        except Exception:
            pass
    time.sleep(0.8)


class Ctx:
    """给模块用的工具箱：找图、点击、输入、等待。"""

    def __init__(self, engine, config):
        import cv2
        import mss
        import numpy as np
        import pyautogui
        import pygetwindow as gw
        self.cv2, self.np, self.pg, self.gw = cv2, np, pyautogui, gw
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.05
        self.sct = mss.mss()
        self.engine = engine
        self.apply_settings(config["modules"]["settings"])
        self.win = None
        self._tpl = {}
        self._missing = set()
        self.state = engine.state

    def apply_settings(self, s):
        self.settings = s
        self.keyword = s.get("window_keyword") or "小游戏"
        self.offset = int(s.get("click_offset", 6))
        self.threshold = int(s.get("threshold", 85)) / 100

    # --- 基础 ---
    def log(self, msg, level="info"):
        self.engine.log(msg, level)

    def check(self):
        if self.engine.stop_evt.is_set():
            raise StopRequested

    def sleep(self, sec):
        if self.engine.stop_evt.wait(sec):
            raise StopRequested

    def save_state(self):
        self.engine.save_state()

    # --- 窗口与截图 ---
    def find_window(self):
        wins = [w for w in self.gw.getWindowsWithTitle(self.keyword)
                if w.width > 200 and w.height > 200 and not w.isMinimized]
        win = max(wins, key=lambda w: w.width * w.height) if wins else None
        if win is None:
            self._activated = False      # 窗口重新出现时再切到最前面
        if win is not None and not getattr(self, "_activated", False):
            bring_to_front(win)
            self._activated = True
        self.win = win
        return self.win

    def ensure_front(self):
        """游戏窗口被别的窗口挡住时，重新切到最前面。"""
        if self.win is None or sys.platform != "win32":
            return
        try:
            import ctypes
            if ctypes.windll.user32.GetForegroundWindow() != self.win._hWnd:
                bring_to_front(self.win)
        except Exception:
            pass

    # 模板和坐标都是按 415x794 的游戏窗口做的；窗口大小略有变化（重开游戏后常见，
    # 比如变成 412x788）时，把截图缩放回这个基准尺寸，点击坐标再按比例换算回去。
    REF_W, REF_H = 415, 794

    def win_scale(self):
        w = self.win
        if w is None:
            return 1.0, 1.0
        if (w.width, w.height) == (self.REF_W, self.REF_H):
            return 1.0, 1.0
        if abs(w.width - self.REF_W) <= 40 and abs(w.height - self.REF_H) <= 80:
            return w.width / self.REF_W, w.height / self.REF_H
        return 1.0, 1.0

    def screen(self):
        w = self.win
        img = self.np.array(self.sct.grab({"left": w.left, "top": w.top, "width": w.width, "height": w.height}))
        img = self.cv2.cvtColor(img, self.cv2.COLOR_BGRA2BGR)
        if self.win_scale() != (1.0, 1.0):
            img = self.cv2.resize(img, (self.REF_W, self.REF_H), interpolation=self.cv2.INTER_LINEAR)
        return img

    def template(self, name):
        if name in self._tpl:
            return self._tpl[name]
        path = os.path.join(self.engine.base, "templates", name)
        img = None
        if os.path.exists(path):
            img = self.cv2.imdecode(self.np.fromfile(path, dtype=self.np.uint8), self.cv2.IMREAD_COLOR)
        if img is None and name not in self._missing:
            self._missing.add(name)
            self.log(f"缺少模板 {name}，相关步骤会跳过", "warn")
        self._tpl[name] = img
        return img

    # --- 识别与操作 ---
    def find(self, name, timeout=0, threshold=None):
        tpl = self.template(name)
        if tpl is None or self.win is None:
            return None
        th = threshold or self.threshold
        end = time.time() + timeout
        while True:
            self.check()
            scr = self.screen()
            h, w = tpl.shape[:2]
            if h <= scr.shape[0] and w <= scr.shape[1]:
                res = self.cv2.matchTemplate(scr, tpl, self.cv2.TM_CCOEFF_NORMED)
                _, val, _, loc = self.cv2.minMaxLoc(res)
                if val >= th:
                    return self.to_screen(loc[0] + w // 2, loc[1] + h // 2)
            if time.time() >= end:
                return None
            self.sleep(0.4)

    def find_all(self, name, threshold=None, min_dist=40, limit=8):
        """返回模板在画面里所有匹配位置（屏幕坐标），按匹配度从高到低。"""
        tpl = self.template(name)
        if tpl is None or self.win is None:
            return []
        th = threshold or self.threshold
        res = self.cv2.matchTemplate(self.screen(), tpl, self.cv2.TM_CCOEFF_NORMED)
        ys, xs = self.np.where(res >= th)
        cand = sorted(zip(res[ys, xs], xs, ys), reverse=True)
        h, w = tpl.shape[:2]
        out = []
        for v, x, y in cand:
            if all(abs(x - ox) > min_dist or abs(y - oy) > min_dist for ox, oy in out):
                out.append((x, y))
                if len(out) >= limit:
                    break
        return [self.to_screen(x + w // 2, y + h // 2) for x, y in out]

    def score(self, name):
        """当前画面里模板的最高匹配度（调试用）。"""
        tpl = self.template(name)
        if tpl is None or self.win is None:
            return 0.0
        scr = self.screen()
        res = self.cv2.matchTemplate(scr, tpl, self.cv2.TM_CCOEFF_NORMED)
        return float(self.cv2.minMaxLoc(res)[1])

    def save_debug(self, tag):
        """把当前游戏画面存到 debug 文件夹，方便排查识别问题。"""
        try:
            d = os.path.join(self.engine.base, "debug")
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"{tag}_{time.strftime('%H%M%S')}.png")
            self.cv2.imencode(".png", self.screen())[1].tofile(path)
            return path
        except Exception:
            return None

    def click(self, x, y):
        self.check()
        x += random.randint(-self.offset, self.offset)
        y += random.randint(-self.offset, self.offset)
        self.pg.moveTo(x, y, duration=random.uniform(0.08, 0.25))
        time.sleep(random.uniform(0.03, 0.1))
        self.pg.click()

    def tap(self, name, timeout=2, after=0.8, threshold=None):
        pt = self.find(name, timeout, threshold)
        if not pt:
            return False
        self.click(*pt)
        self.sleep(after + random.uniform(0, 0.4))
        return True

    # --- 以游戏窗口左上角为原点的坐标（截图像素） ---
    def to_screen(self, x, y):
        sx, sy = self.win_scale()
        return self.win.left + int(round(x * sx)), self.win.top + int(round(y * sy))

    def click_at(self, x, y, after=0.8):
        """点击窗口内的相对位置。"""
        self.click(*self.to_screen(x, y))
        self.sleep(after)

    def drag(self, points, step_time=0.12, after=0.8):
        """按住鼠标沿 points（窗口相对坐标）连续移动后松开，用于拖地图、拖镰刀/种子。"""
        self.check()
        sx, sy = self.to_screen(*points[0])
        self.pg.moveTo(sx, sy, duration=0.1)
        self.pg.mouseDown()
        try:
            time.sleep(0.15)
            for p in points[1:]:
                self.check()
                x, y = self.to_screen(*p)
                self.pg.moveTo(x, y, duration=step_time)
            time.sleep(0.1)
        finally:
            self.pg.mouseUp()
        self.sleep(after)

    def pan(self, start, end, steps=8, after=1.2):
        """慢慢拖动地图并在终点停一下再松手，避免惯性把地图甩太远。"""
        (x1, y1), (x2, y2) = start, end
        pts = [(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps + 1)]
        self.check()
        sx, sy = self.to_screen(*pts[0])
        self.pg.moveTo(sx, sy, duration=0.1)
        self.pg.mouseDown()
        try:
            time.sleep(0.2)
            for p in pts[1:]:
                x, y = self.to_screen(*p)
                self.pg.moveTo(x, y, duration=0.08)
            time.sleep(0.5)          # 停住，消掉惯性
        finally:
            self.pg.mouseUp()
        self.sleep(after)

    def drag_from(self, start_xy, points, step_time=0.12, after=0.8):
        """从屏幕坐标 start_xy（比如找到的镰刀）开始拖动，经过窗口相对坐标 points。"""
        sx, sy = self.win_scale()
        wx, wy = (start_xy[0] - self.win.left) / sx, (start_xy[1] - self.win.top) / sy
        self.drag([(wx, wy)] + list(points), step_time, after)

    def sweep_from(self, start_xy, points, after=0.8, step=14):
        """拖镰刀/种子专用。从屏幕坐标 start_xy 按住，直接跳到 points[0]（点开的那块田），
        中间不碰别的田；再小步连续滑过其余的点。
        不用 pg.moveTo 的 duration：它每 0.05 秒才挪一次，速度快时一步能跨过一整块田。"""
        self.check()
        mv = lambda x, y: self.pg.moveTo(int(round(x)), int(round(y)), _pause=False)
        pts = [self.to_screen(*p) for p in points]
        x, y = start_xy
        mv(x, y)
        time.sleep(0.12)
        self.pg.mouseDown()
        try:
            time.sleep(0.18)
            fx, fy = pts[0]
            d = max(1.0, ((fx - x) ** 2 + (fy - y) ** 2) ** 0.5)
            for k in (4, 8, 12):             # 先挪一点点，让游戏认出是在拖动
                mv(x + (fx - x) * k / d, y + (fy - y) * k / d)
                time.sleep(0.03)
            mv(fx, fy)
            time.sleep(0.15)
            for dx, dy in ((8, 0), (-8, 0), (0, 0)):     # 在第一块田上晃一下，确保它先被碰到
                mv(fx + dx, fy + dy)
                time.sleep(0.04)
            cx, cy = fx, fy
            for tx, ty in pts[1:]:
                self.check()
                n = max(1, int(max(abs(tx - cx), abs(ty - cy)) / step + 0.999))
                for i in range(1, n + 1):
                    mv(cx + (tx - cx) * i / n, cy + (ty - cy) * i / n)
                    time.sleep(0.016)
                cx, cy = tx, ty
                time.sleep(0.03)
            time.sleep(0.1)
        finally:
            self.pg.mouseUp()
        self.sleep(after)

    def type_text(self, text):
        self.check()
        self.pg.write(text, interval=0.05)
        self.sleep(0.3)

    def close_popups(self, limit=5):
        for _ in range(limit):
            if not self.tap("close.png", timeout=0, after=0.5):
                break

    def go_home(self):
        if not self.tap("home.png", timeout=1):
            self.close_popups()


class Engine:
    def __init__(self, base):
        self.base = base
        self.state_path = os.path.join(base, "state.json")
        self.logs = collections.deque(maxlen=800)
        self.seq = 0
        self.lock = threading.Lock()
        self.thread = None
        self.stop_evt = threading.Event()
        self.running = False
        self.current = "未启动"
        self.started_at = None
        self.stats = collections.Counter()
        self.last_run = {}
        self.state = self._load_state()

    def _load_state(self):
        try:
            with open(self.state_path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_state(self):
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)

    def log(self, msg, level="info"):
        with self.lock:
            self.seq += 1
            self.logs.append({"id": self.seq, "t": time.strftime("%H:%M:%S"), "level": level, "msg": msg})
            # 不管是控制台还是 run.bat 启动的，日志都写进 run.log，方便统一查看
            try:
                with open(os.path.join(self.base, "run.log"), "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%H:%M:%S')} [{level}] {msg}\n")
            except Exception:
                pass
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

    def _acquire_run_lock(self):
        """同一时间只允许一个挂机在跑（控制台和 run.bat 各开一个会互相抢鼠标）。"""
        path = os.path.join(self.base, "engine.lock")
        try:
            f = open(path, "a+")
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self._lockf = f
            return True
        except OSError:
            try:
                f.close()
            except Exception:
                pass
            return False

    def _release_run_lock(self):
        f = getattr(self, "_lockf", None)
        if not f:
            return
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            f.close()
        except Exception:
            pass
        self._lockf = None

    def paused_until(self):
        """pause.flag：临时暂停挂机。文件内容是暂停多少分钟（默认 30），从文件修改时间算起，到点自动恢复；
        内容写 0 立刻恢复。用于手动玩一会儿或调试界面时不让脚本抢鼠标。"""
        path = os.path.join(self.base, "pause.flag")
        try:
            if not os.path.exists(path):
                return None
            with open(path, encoding="utf-8") as f:
                txt = f.read().strip()
            mins = float(txt) if txt else 30.0
            until = os.path.getmtime(path) + mins * 60
            return until if time.time() < until else None
        except Exception:
            return None

    def cleanup_debug(self, keep=300):
        """debug 文件夹只保留最新的 keep 张截图，旧的删掉，免得越积越多占满硬盘。"""
        d = os.path.join(self.base, "debug")
        try:
            files = [os.path.join(d, n) for n in os.listdir(d) if n.lower().endswith(".png")]
        except Exception:
            return
        files.sort(key=lambda f: os.path.getmtime(f), reverse=True)
        removed = 0
        for f in files[keep:]:
            try:
                os.remove(f)
                removed += 1
            except Exception:
                pass
        self._last_cleanup = time.time()
        if removed:
            self.log(f"清理 debug 截图：删掉 {removed} 张旧图，保留最新 {keep} 张")

    def _snap(self, ctx):
        """snap.flag：把当前游戏窗口截图存到 debug/snap_时间.png（用来截新功能的按钮模板），然后删掉 flag。"""
        path = os.path.join(self.base, "snap.flag")
        if not os.path.exists(path):
            return
        try:
            os.remove(path)
        except Exception:
            pass
        try:
            if ctx.find_window():
                self.log(f"已截图：{ctx.save_debug('snap')}")
        except Exception as e:
            self.log(f"截图失败：{e}", "warn")

    def _probe(self, ctx):
        """probe.flag：按 JSON 步骤操作游戏并截图，用于远程摸清新界面（开发新功能用）。
        格式：[{"click":[x,y]}, {"wait":2}, {"snap":"名字"}, {"pan":[[x1,y1],[x2,y2]]}, {"home":true}]
        坐标是游戏窗口内像素。截图存为 debug/probe_名字.png，跑完写 probe_done.txt。"""
        path = os.path.join(self.base, "probe.flag")
        if not os.path.exists(path):
            return
        done = []
        try:
            with open(path, encoding="utf-8") as f:
                steps = json.load(f)
        except Exception as e:
            steps, done = [], [f"probe.flag 读不懂：{e}"]
        try:
            os.remove(path)
        except Exception:
            pass
        try:
            if steps and not ctx.find_window():
                done.append("找不到游戏窗口")
                steps = []
            for st in steps:
                ctx.ensure_front()          # 游戏窗口被别的窗口挡住时先切回来，免得点到别的程序
                if "click" in st:
                    old = ctx.offset
                    ctx.offset = 0
                    try:
                        ctx.click_at(*st["click"], after=float(st.get("after", 1.5)))
                    finally:
                        ctx.offset = old
                elif "pan" in st:
                    ctx.pan(tuple(st["pan"][0]), tuple(st["pan"][1]))
                elif "wait" in st:
                    ctx.sleep(float(st["wait"]))
                elif "snap" in st:
                    p = os.path.join(self.base, "debug", f"probe_{st['snap']}.png")
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    ctx.cv2.imencode(".png", ctx.screen())[1].tofile(p)
                    done.append(f"截图 {p}")
                elif st.get("home"):
                    from modules import ensure_map
                    ensure_map(ctx)
                    done.append("已回到地图")
        except StopRequested:
            raise
        except Exception as e:
            done.append(f"出错：{e}")
        with open(os.path.join(self.base, "probe_done.txt"), "w", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S") + "\n" + "\n".join(done))
        self.log(f"probe.flag 已执行：{len(steps)} 步")

    def logs_after(self, after):
        with self.lock:
            return [l for l in self.logs if l["id"] > after]

    def status(self):
        return {"running": self.running, "current": self.current,
                "started_at": self.started_at, "stats": dict(self.stats)}

    def start(self, config, reload=None):
        """reload：可选，无参函数，返回最新配置。每轮开始时调用，改了设置不用重启就生效。"""
        if self.running:
            return False, "已经在运行"
        try:
            import cv2, mss, numpy, pyautogui, pygetwindow  # noqa: F401
        except ImportError as e:
            return False, f"缺少依赖：{e.name}，请先运行 pip install -r requirements.txt"
        if sys.platform != "win32":
            self.log("提示：窗口识别依赖 pygetwindow，目前只在 Windows 上完整支持", "warn")
        if not self._acquire_run_lock():
            return False, "已经有另一个挂机在运行（控制台或 run.bat），两个同时跑会互相抢鼠标，请先停掉那个"
        self.stop_evt.clear()
        self.running = True
        self.started_at = time.strftime("%Y-%m-%d %H:%M:%S")
        self.thread = threading.Thread(target=self._run, args=(config, reload), daemon=True)
        self.thread.start()
        return True, "已启动"

    def stop(self):
        if not self.running:
            return False, "没有在运行"
        self.stop_evt.set()
        return True, "正在停止…"

    def _run(self, config, reload=None):
        try:
            self._loop(config, reload)
        except StopRequested:
            pass
        except Exception as e:
            name = type(e).__name__
            if name == "FailSafeException":
                self.log("鼠标移到了屏幕左上角，紧急停止", "warn")
            else:
                self.log(f"引擎异常：{e}", "error")
                traceback.print_exc()
        finally:
            self.running = False
            self.current = "已停止"
            self._release_run_lock()
            self.log("挂机已停止")

    def _loop(self, config, reload=None):
        ctx = Ctx(self, config)
        mods = config["modules"]
        settings = mods["settings"]
        active = [m for m in MODULES if m["status"] == "ready" and mods.get(m["id"], {}).get("enabled")]
        self.log(f"启动挂机，启用模块：{'、'.join(m['name'] for m in active) or '无'}")
        warned_window = False
        snapshot = json.dumps(mods, sort_keys=True, ensure_ascii=False)
        while not self.stop_evt.is_set():
            if reload:
                try:
                    new = reload()
                    new_snap = json.dumps(new["modules"], sort_keys=True, ensure_ascii=False)
                except Exception as e:
                    new_snap = snapshot
                    self.log(f"重新读取配置失败，继续用原来的设置：{e}", "warn")
                if new_snap != snapshot:
                    snapshot = new_snap
                    mods = new["modules"]
                    settings = mods["settings"]
                    ctx.apply_settings(settings)
                    active = [m for m in MODULES if m["status"] == "ready" and mods.get(m["id"], {}).get("enabled")]
                    self.log(f"检测到配置已修改，已按新设置继续。启用模块：{'、'.join(m['name'] for m in active) or '无'}")
            self._snap(ctx)
            self._probe(ctx)
            if time.time() - getattr(self, "_last_cleanup", 0) > 3600:
                self.cleanup_debug()
            until = self.paused_until()
            if until:
                if not getattr(self, "_pause_logged", False):
                    self.log(f"pause.flag 暂停中，{time.strftime('%H:%M', time.localtime(until))} 自动恢复")
                    self._pause_logged = True
                self.current = "临时暂停中"
                ctx.sleep(5)
                continue
            if getattr(self, "_pause_logged", False):
                self._pause_logged = False
                self.log("暂停结束，继续挂机")
            if not in_hours(settings.get("hours")):
                self.current = "不在托管时间，等待中"
                ctx.sleep(30)
                continue
            if not ctx.find_window():
                if not warned_window:
                    self.log(f"找不到标题含「{ctx.keyword}」的窗口，请打开游戏且不要最小化", "warn")
                    warned_window = True
                self.current = "等待游戏窗口"
                ctx.sleep(5)
                continue
            warned_window = False
            try:
                if precheck(ctx):
                    self.current = "账号在其他设备登录，等待中"
                    ctx.sleep(30)
                    continue
            except StopRequested:
                raise
            except Exception as e:
                self.log(f"检查登录状态出错：{e}", "warn")
            for m in active:
                if self.paused_until():
                    break
                self._probe(ctx)
                ctx.ensure_front()
                mc = mods[m["id"]]
                interval = float(mc.get("interval", m.get("interval", 10))) * 60
                if time.time() - self.last_run.get(m["id"], 0) < interval:
                    continue
                self.current = m["name"]
                try:
                    HANDLERS[m["handler"]](ctx, mc)
                    self.stats[m["name"]] += 1
                except StopRequested:
                    raise
                except Exception as e:
                    if type(e).__name__ == "FailSafeException":
                        raise
                    self.log(f"{m['name']} 出错：{e}", "error")
                    ctx.go_home()
                self.last_run[m["id"]] = time.time()
            self.current = "空闲，等待下一轮"
            ctx.sleep(float(settings.get("loop_delay", 3)) + random.uniform(0, 1.5))
