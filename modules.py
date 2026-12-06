# -*- coding: utf-8 -*-
"""
功能模块定义。

每个模块 = 一份配置结构（网页上自动渲染）+ 一个执行函数（handler）。
status:
    ready  已实现，需要把 templates 里列出的按钮截图放进 templates/ 文件夹
    todo   只有配置界面，执行逻辑待开发
新增功能：在 MODULES 里加一项，写一个 handler 并登记到 HANDLERS，把 status 改成 ready。
"""

SEEDS = ["小麦", "玉米", "土豆", "番茄", "胡萝卜", "卷心菜", "大豆", "南瓜",
         "辣椒", "茄子", "花菜", "可可豆", "橡胶"]
FACTORY = ["耐火砖", "高温合金", "炮弹", "压电陶瓷", "碳纤维", "液态金属"]
LEVELS = ["最高已三星关卡"] + [f"第{i}关" for i in range(1, 13)]

GROUPS = [
    {"id": "basic",   "name": "基础设置", "icon": "⚙️"},
    {"id": "daily",   "name": "日常经营", "icon": "🌾"},
    {"id": "hero",    "name": "英雄与海兽", "icon": "🐋"},
    {"id": "dungeon", "name": "副本闯关", "icon": "🗝️"},
    {"id": "world",   "name": "世界玩法", "icon": "🌊"},
    {"id": "war",     "name": "城战", "icon": "🏰"},
    {"id": "trade",   "name": "海商", "icon": "🚢"},
    {"id": "welfare", "name": "福利活动", "icon": "🎁"},
]


def sw(key, label, default=False, hint=""):
    return {"key": key, "type": "switch", "label": label, "default": default, "hint": hint}


def num(key, label, default, mn=0, mx=9999, hint=""):
    return {"key": key, "type": "number", "label": label, "default": default, "min": mn, "max": mx, "hint": hint}


def sel(key, label, options, default=None, hint=""):
    return {"key": key, "type": "select", "label": label, "options": options,
            "default": default if default is not None else options[0], "hint": hint}


def multi(key, label, options, default=None, hint=""):
    return {"key": key, "type": "multi", "label": label, "options": options,
            "default": default or [], "hint": hint}


def order(key, label, options, hint=""):
    return {"key": key, "type": "order", "label": label, "options": options,
            "default": list(options), "hint": hint}


def text(key, label, default="", hint="", rows=0):
    return {"key": key, "type": "textarea" if rows else "text", "label": label,
            "default": default, "hint": hint, "rows": rows}


MODULES = [
    # ---------- 基础设置（不执行，只提供参数） ----------
    {"id": "settings", "group": "basic", "name": "运行参数", "status": "config",
     "desc": "托管时间、窗口识别、点击节奏等全局设置。",
     "fields": [
         text("hours", "托管时间段", "全天",
              hint="填「全天」，或用逗号分隔的时间段，例如 08:00-12:00,20:00-02:00（可跨零点）"),
         text("window_keyword", "游戏窗口标题关键字", "小游戏", hint="抖音小游戏窗口的标题是「小游戏」"),
         num("loop_delay", "每轮间隔（秒）", 3, 1, 600),
         num("click_offset", "点击随机偏移（像素）", 6, 0, 30),
         num("threshold", "默认识别阈值（%）", 85, 50, 99, hint="越高越严格，识别不到就调低一点"),
         sw("auto_relogin", "异地登录后自动重新登录", True,
            hint="弹出「您的账号在其他设备登录」时自动点「重启游戏」顶回来。自己在手机上玩时请关掉，否则会把手机挤下线"),
         num("relogin_delay", "异地登录后等待多久再重登（分钟）", 0, 0, 600,
             hint="0 = 立刻重登；比如填 30，就是被挤下线 30 分钟后再登回来，留时间给你自己玩"),
     ]},

    # ---------- 日常经营 ----------
    {"id": "collect", "group": "daily", "name": "地图收集", "status": "ready", "handler": "collect",
     "interval": 10, "desc": "点掉地图上所有橙色的领取气泡：种子厂的种子、工坊产品、发电、金币等。",
     "templates": ["forge_shortcut.png"],
     "fields": [sel("range", "收集范围", ["装备厂附近", "附近+四周"], "附近+四周")]},
    {"id": "forge", "group": "daily", "name": "装备厂锻造", "status": "ready", "handler": "forge",
     "interval": 5, "desc": "通过左侧生产队列打开装备厂：领取成品，按上次选择的材料继续锻造。",
     "templates": ["forge_shortcut.png", "forge_start.png", "forge_busy.png", "back.png",
                   "reward_close.png", "levelup.png"],
     "fields": []},
    {"id": "plant", "group": "daily", "name": "农田种植", "status": "ready", "handler": "plant",
     "interval": 20, "desc": "找到农田，用镰刀收割成熟作物，再拖动种子种满空地。",
     "templates": ["forge_shortcut.png", "back.png", "farm_label.png", "sickle.png", "seed_corn.png"],
     "fields": [order("seed_priority", "种植优先级（排在前面的没满仓就先种）",
                      ["玉米", "小麦", "土豆", "番茄", "胡萝卜", "卷心菜"],
                      hint="农田界面左上角每种作物下面的白条就是库存，白条满了（约 250 个）就换下一种"),
                num("full_percent", "白条达到百分之多少算满仓", 96, 50, 100)]},
    {"id": "factory", "group": "daily", "name": "军工厂 / 锻造", "status": "todo", "interval": 30,
     "desc": "按优先级生产军工材料。",
     "fields": [order("products", "生产顺序", FACTORY), sw("fill_missing", "自动生产缺少的原料", True)]},
    {"id": "workshop", "group": "daily", "name": "家园工坊", "status": "todo", "interval": 30,
     "desc": "自动合成家园工坊产品链。",
     "fields": [sw("auto_chain", "自动补齐上游材料", True),
                num("keep_slots", "保留空格数", 1, 0, 10)]},
    {"id": "fishpond", "group": "daily", "name": "鱼塘", "status": "todo", "interval": 60,
     "desc": "收鱼、补投喂。", "fields": [sw("auto_feed", "自动投喂", True)]},
    {"id": "shop", "group": "daily", "name": "折扣商店", "status": "todo", "interval": 240,
     "desc": "按清单购买折扣商品。",
     "fields": [multi("items", "购买物品", ["强化石", "保险箱钥匙", "洗刷皂", "体力", "海兽经验"]),
                num("diamond_budget", "每日钻石预算", 0, 0, 100000)]},
    {"id": "stamina", "group": "daily", "name": "体力购买", "status": "todo", "interval": 120,
     "desc": "体力不足时按设定购买。",
     "fields": [num("times", "每日最多购买次数", 0, 0, 20), num("keep", "保留体力下限", 0, 0, 999)]},

    # ---------- 英雄与海兽 ----------
    {"id": "breed", "group": "hero", "name": "海兽培育", "status": "ready", "handler": "breed",
     "interval": 30, "desc": "找到海兽培育室，领取完成的海兽，按上次选择的基因继续培育。",
     "templates": ["beast_shortcut.png", "back.png", "beast_building.png", "beast_title.png",
                   "breed_start.png", "levelup2.png", "reward_close.png"],
     "fields": []},
    {"id": "dispatch", "group": "hero", "name": "英雄派遣", "status": "todo", "interval": 120,
     "desc": "自动派遣英雄执行任务。",
     "fields": [sel("strategy", "派遣策略", ["品质优先", "推荐英雄优先"]), sw("refresh", "使用免费刷新", True)]},
    {"id": "museum", "group": "hero", "name": "博物馆", "status": "todo", "interval": 480,
     "desc": "领取博物馆收益、放置藏品。", "fields": [sw("auto_place", "自动放置藏品", True)]},

    # ---------- 副本 ----------
    {"id": "dungeons", "group": "dungeon", "name": "日常副本", "status": "todo", "interval": 240,
     "desc": "按设置挑战或扫荡日常副本。",
     "fields": [sel("hero_exp", "英雄经验副本", LEVELS), sel("trial", "试炼副本", LEVELS),
                sel("stone", "强化石副本", LEVELS), sel("beast_exp", "海兽经验副本", LEVELS),
                sw("sweep", "优先扫荡", True)]},
    {"id": "stages", "group": "dungeon", "name": "主线闯关", "status": "todo", "interval": 60,
     "desc": "自动推进主线关卡，失败后停止。",
     "fields": [num("max_fails", "连续失败几次后停止", 2, 1, 10)]},

    # ---------- 世界 ----------
    {"id": "pirates", "group": "world", "name": "打海盗", "status": "todo", "interval": 30,
     "desc": "派舰队攻打海盗。",
     "fields": [multi("targets", "目标", ["海盗先锋", "海盗精锐", "海盗头目"], ["海盗先锋"]),
                multi("fleets", "使用舰队", ["舰队1", "舰队2", "舰队3"], ["舰队1"])]},
    {"id": "mining", "group": "world", "name": "采矿 / 抢矿", "status": "todo", "interval": 30,
     "desc": "派舰队采集硅矿。",
     "fields": [multi("mines", "矿点", ["初等硅矿", "中等硅矿", "高等硅矿"], ["初等硅矿"]),
                multi("fleets", "使用舰队", ["舰队1", "舰队2", "舰队3"], ["舰队2"])]},
    {"id": "freighter", "group": "world", "name": "抢货轮 / 万吨", "status": "todo", "interval": 15,
     "desc": "发现目标货轮后出击。",
     "fields": [multi("ships", "目标", ["小型货轮", "中型货轮", "万吨货轮"], ["万吨货轮"]),
                multi("fleets", "使用舰队", ["舰队1", "舰队2", "舰队3"], ["舰队3"])]},
    {"id": "events", "group": "world", "name": "随机事件", "status": "todo", "interval": 30,
     "desc": "处理海上随机事件。", "fields": [sw("auto", "自动处理", True)]},
    {"id": "alliance", "group": "world", "name": "联盟", "status": "todo", "interval": 120,
     "desc": "联盟捐献、请求和提供协助。",
     "fields": [sw("help", "帮助盟友", True), sw("request", "请求协助", False), sw("donate", "联盟捐献", True)]},

    # ---------- 城战 ----------
    {"id": "citywar", "group": "war", "name": "城战", "status": "todo", "interval": 10,
     "desc": "城战期间按模式出征。",
     "fields": [sel("mode", "模式", ["进攻（打已宣战敌城）", "防守（守被宣战己城）", "任务（做城战任务）", "定点（去指定城市）"]),
                text("target_city", "定点城市名", ""),
                multi("fleets", "使用舰队", ["舰队1", "舰队2", "舰队3"], ["舰队1"])]},

    # ---------- 海商 ----------
    {"id": "merchant", "group": "trade", "name": "跑海商", "status": "todo", "interval": 15,
     "desc": "自动买货、出港、卖货。",
     "fields": [sel("mode", "模式", ["稳定模式（持续跑船）", "卡刷新点到港"]),
                sw("auto_trade", "全程自动买卖", True),
                num("speedups", "每趟使用加速次数", 0, 0, 10)]},

    # ---------- 福利 ----------
    {"id": "redeem", "group": "welfare", "name": "兑换码", "status": "ready", "handler": "redeem",
     "interval": 360, "desc": "依次输入你填写的兑换码，已兑换的会记住不再重复。",
     "templates": ["avatar.png", "settings.png", "redeem_entry.png", "redeem_input.png",
                   "redeem_confirm.png", "close.png"],
     "fields": [text("codes", "兑换码（每行一个）", "", rows=5)]},
    {"id": "signin", "group": "welfare", "name": "签到 / 战令 / 邮件", "status": "todo", "interval": 360,
     "desc": "每日签到、领取战令和邮件奖励。",
     "fields": [sw("signin", "每日签到", True), sw("pass", "领取战令", True), sw("mail", "领取邮件", True)]},
    {"id": "activity", "group": "welfare", "name": "限时活动", "status": "todo", "interval": 120,
     "desc": "活动经常变化，按需逐个添加。",
     "fields": [multi("events", "参与活动", ["远古邪龟", "酆都诡事", "龙王罗盘", "极限试炼", "走江踏浪"])]},
]


# ---------------- 执行函数 ----------------
# 坐标都是「游戏窗口截图」里的像素位置（窗口约 415x794）。

BLANK = (207, 560)           # 弹窗外的空白处，用来关闭「恭喜获得」「等级提升」
WATER = (260, 200)           # 农田视图上方的海面，用来退出农田视图
# 以装备厂为中心时，拖动地图的方向（起点, 终点）
PAN_N = [(200, 210), (200, 615)]
PAN_E = [(340, 405), (40, 405)]
PAN_SE = [(250, 500), (120, 270)]
PAN_SW = [(170, 500), (330, 270)]
PAN_NE = [(330, 230), (110, 560)]
PAN_NW = [(80, 230), (320, 560)]
# 农田视图里覆盖整片田的之字形扫动路线
FIELD_SWEEP = [(20, 560), (330, 560), (330, 520), (20, 520), (20, 480), (330, 480), (330, 440),
               (20, 440), (20, 400), (330, 400), (330, 360), (20, 360), (40, 320), (300, 320),
               (260, 280), (80, 280)]
SEED_TPL = {"小麦": "seed_wheat.png", "玉米": "seed_corn.png", "土豆": "seed_potato.png",
            "番茄": "seed_tomato.png", "胡萝卜": "seed_carrot.png", "卷心菜": "seed_cabbage.png"}


def close_popups(ctx, limit=6):
    """关闭「恭喜获得」「等级提升」之类点空白处就能关的弹窗。"""
    n = 0
    for _ in range(limit):
        if ctx.tap("close_x.png", timeout=0, threshold=0.8, after=1.0):
            n += 1
            continue
        if ctx.find("goto_get.png", threshold=0.8):
            # 物品说明小窗（带「前往获取」），点弹窗外的空白处收起，绝不点「前往获取」
            ctx.click_at(12, 420, after=1.0)
            n += 1
            continue
        if ctx.tap("promo_close.png", timeout=0, threshold=0.8, after=1.0):
            n += 1     # 「超值礼包」之类的付费宣传弹窗：只点右上角 X 关掉
            continue
        tick = ctx.find("no_more_today.png", threshold=0.8)
        if tick:   # 活动宣传弹窗：勾上「今日不再弹出」再点下方空白处关掉
            ctx.click(tick[0] - 45, tick[1])
            ctx.sleep(0.5)
            ctx.click_at(207, 784, after=1.5)
            n += 1
            continue
        if (ctx.find("reward_close.png") or ctx.find("levelup.png", threshold=0.75)
                or ctx.find("levelup2.png", threshold=0.75)):
            ctx.click_at(*BLANK, after=1.0)
            n += 1
        else:
            break
    return n


RELOGIN_OFFSET = 257      # 「重要消息」标题到「重启游戏」按钮的竖直距离（窗口像素）


def check_disconnect(ctx):
    """弹出「重要消息」对话框时处理：
    - 有「退出游戏」按钮 = 和服务器断线，只能退出重进；
    - 没有 = 「您的账号在其他设备登录」，按钮是「重启游戏」，按设置决定要不要自动顶回来。"""
    head = ctx.find("disconnect.png", threshold=0.8)
    if ctx.find("exit_game.png", threshold=0.85):
        ctx.log("游戏和服务器断线了，已点「退出游戏」。请重新打开疯狂水世界，脚本会自动继续", "error")
        ctx.tap("exit_game.png", timeout=1, threshold=0.8, after=3)
        ctx.win = None
        return True
    if not head:
        ctx.state.pop("kicked_at", None)
        return False
    return handle_kicked(ctx, head)


def handle_kicked(ctx, head):
    """账号在其他设备登录：返回 True 表示当前不能继续操作。"""
    import time as _t
    s = getattr(ctx, "settings", {}) or {}
    now = _t.time()
    if not ctx.state.get("kicked_at"):
        ctx.state["kicked_at"] = now
        ctx.save_debug("kicked")
        if not s.get("auto_relogin", True):
            ctx.log("账号在其他设备登录了。没开「自动重新登录」，等你手动点「重启游戏」", "warn")
        else:
            ctx.log("账号在其他设备登录了", "warn")
    if not s.get("auto_relogin", True):
        return True
    wait = float(s.get("relogin_delay", 0) or 0) * 60
    left = ctx.state["kicked_at"] + wait - now
    if left > 0:
        if not ctx.state.get("kick_wait_logged"):
            ctx.log(f"按设置等 {int(wait // 60)} 分钟后再重新登录")
            ctx.state["kick_wait_logged"] = True
        return True
    ctx.click(head[0], head[1] + RELOGIN_OFFSET)
    ctx.log("已点「重启游戏」重新登录，等游戏加载")
    ctx.sleep(25)
    ctx.win = None
    ctx.find_window()
    if ctx.find("disconnect.png", timeout=2, threshold=0.8):
        ctx.log(f"重启游戏后对话框还在，截图 {ctx.save_debug('relogin_fail')}", "warn")
        return True
    ctx.state.pop("kicked_at", None)
    ctx.state.pop("kick_wait_logged", None)
    close_popups(ctx)
    ctx.log("重新登录成功，继续挂机")
    return False


def ensure_map(ctx):
    """关掉弹窗、退出建筑界面，回到地图主界面。"""
    if check_disconnect(ctx):
        raise RuntimeError("游戏断线")
    close_popups(ctx)
    for _ in range(3):
        if not ctx.tap("back.png", timeout=0, after=1.2):
            break
        close_popups(ctx)
    leave_world_map(ctx)


WORLD_BASE_BTN = (375, 752)   # 世界地图右下角「基地」按钮（窗口相对坐标）


def leave_world_map(ctx):
    """如果停在世界地图（左上角是船只数量图标），点右下角「基地」回到自己的岛。"""
    for _ in range(2):
        if not ctx.find("world_ship.png", timeout=0.5, threshold=0.85):
            return False
        ctx.log("画面停在世界地图，点「基地」返回")
        close_popups(ctx)
        wake_hud(ctx)
        ctx.click_at(*WORLD_BASE_BTN, after=3)
        close_popups(ctx)
    if ctx.find("world_ship.png", timeout=0.5, threshold=0.85):
        ctx.log(f"没能从世界地图回到基地，截图 {ctx.save_debug('world_stuck')}", "warn")
    return True


def wake_hud(ctx):
    """游戏闲置一会儿会把界面按钮全部隐藏，轻轻拖一下地图就会重新显示。"""
    ctx.pan((207, 380), (207, 392), steps=3, after=1.5)


def tap_forge_shortcut(ctx):
    for i in range(3):
        if ctx.tap("forge_shortcut.png", timeout=2, threshold=0.7, after=1.5):
            return True
        ctx.ensure_front()       # 可能被别的窗口挡住了
        ensure_map(ctx)          # 可能还停在别的界面
        wake_hud(ctx)            # 也可能界面按钮被隐藏了
    ctx.save_debug("no_forge_shortcut")
    return False


def go_anchor(ctx):
    """点左侧队列里的装备厂再返回，让镜头停在装备厂，后面的拖动和找建筑才稳定。"""
    ensure_map(ctx)
    if not tap_forge_shortcut(ctx):
        ctx.log("左侧队列里没找到装备厂图标", "warn")
        return False
    close_popups(ctx)
    ctx.tap("back.png", timeout=2, after=1.5)
    return True


def find_building(ctx, templates, pans, threshold=0.7, quiet=False):
    """以装备厂为基准，依次朝几个方向拖地图，找到任意一个模板就返回屏幕坐标。"""
    for pan in pans:
        if not go_anchor(ctx):
            return None
        if pan:
            ctx.pan(*pan)
        for t in templates:
            pt = ctx.find(t, timeout=1.0, threshold=threshold)
            if pt:
                return pt
        if not quiet:
            ctx.log(f"找{templates[0]}：最高匹配度 {ctx.score(templates[0]):.2f}，截图 {ctx.save_debug(templates[0][:-4])}", "warn")
    return None


def h_forge(ctx, cfg):
    ensure_map(ctx)
    if not tap_forge_shortcut(ctx):
        ctx.log("左侧队列里没找到装备厂图标，跳过", "warn")
        return
    if close_popups(ctx):
        ctx.log("领取了锻造成品")
    if ctx.tap("forge_start.png", timeout=2, after=1.5):
        ctx.log("开始新一轮锻造")
        close_popups(ctx)
    elif ctx.find("forge_busy.png", timeout=1):
        ctx.log("装备厂正在锻造中")
    else:
        ctx.log("装备厂界面没认出开始按钮（可能材料或金币不足）", "warn")
    ctx.tap("back.png", timeout=2, after=1.2)


SEARCH_DIRS = {"东南": (-1, -1), "南": (0, -1), "东": (-1, 0), "西南": (1, -1),
               "东北": (-1, 1), "北": (0, 1), "西": (1, 0), "西北": (1, 1)}


def search_building(ctx, template, key, threshold=0.7, step=110, max_steps=3):
    """以装备厂为基准，按方向小步拖动地图找建筑；找到后记住位置，下次直接去。"""
    cx, cy = 207, 420
    memo = ctx.state.get("building_pos", {}).get(key)
    order = list(SEARCH_DIRS.items())
    if memo:
        order.sort(key=lambda kv: kv[0] != memo[0])
    best = 0.0
    for name, (dx, dy) in order:
        if not go_anchor(ctx):
            return None
        pt = ctx.find(template, timeout=0.8, threshold=threshold)
        if pt:
            return pt
        for i in range(1, max_steps + 1):
            ctx.pan((cx, cy), (cx + dx * step, cy + dy * step), steps=6, after=1.0)
            pt = ctx.find(template, timeout=0.8, threshold=threshold)
            if pt:
                ctx.state.setdefault("building_pos", {})[key] = [name, i]
                ctx.save_state()
                return pt
            best = max(best, ctx.score(template))
    ctx.log(f"找{key}：最高匹配度 {best:.2f}，截图 {ctx.save_debug(key)}", "warn")
    return None


def h_breed(ctx, cfg):
    ensure_map(ctx)
    # 左侧队列里有培育室图标就直接点，没有再去地图上找
    if not ctx.tap("beast_shortcut.png", timeout=2, threshold=0.75, after=2):
        wake_hud(ctx)
        if not ctx.tap("beast_shortcut.png", timeout=2, threshold=0.75, after=2):
            pt = search_building(ctx, "beast_building.png", "海兽培育室")
            if not pt:
                ctx.log("没在地图上找到海兽培育室", "warn")
                return
            ctx.click(*pt)
            ctx.sleep(2)
    if close_popups(ctx):
        ctx.log("领取了培育完成的海兽")
    if not ctx.find("beast_title.png", timeout=2, threshold=0.75):
        # 第一次点可能只是领奖，再点一次建筑进入界面
        pt = ctx.find("beast_building.png", threshold=0.7)
        if pt:
            ctx.click(*pt)
            ctx.sleep(2)
            close_popups(ctx)
    if not ctx.find("beast_title.png", timeout=2, threshold=0.75):
        ctx.log("没能进入海兽培育室界面", "warn")
        ctx.tap("back.png", timeout=1)
        return
    if ctx.tap("breed_start.png", timeout=2, after=1.5):
        ctx.log("开始培育海兽")
        close_popups(ctx)
    else:
        ctx.log("培育中或条件不足，本轮不操作")
    ctx.tap("back.png", timeout=2, after=1.2)


def leave_farm(ctx):
    """只有在农田视图里（右下角有「自动种植」字样）才点海面退出，避免在地图上误点建筑。"""
    if ctx.find("farm_marker.png", timeout=0.5, threshold=0.8):
        ctx.click_at(*WATER, after=1.0)


CROP_ROWS = ["小麦", "玉米", "土豆", "番茄", "胡萝卜", "卷心菜"]   # 农田界面左上角库存列表的顺序
CROP_ROW_Y = [137, 156, 174, 193, 211, 230]                       # 每行白色库存条所在的高度
BAR_X0, BAR_W = 15, 36                                            # 白条起点和满格长度（像素）


def read_crop_levels(ctx):
    """读农田界面左上角每种作物的库存白条，返回 {作物: 0~1 的满仓比例}。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    levels = {}
    for name, y in zip(CROP_ROWS, CROP_ROW_Y):
        best = 0
        for yy in range(y - 2, y + 3):
            row = (hsv[yy, BAR_X0:BAR_X0 + 42, 2] > 190) & (hsv[yy, BAR_X0:BAR_X0 + 42, 1] < 70)
            start = next((i for i in range(6) if row[i]), None)
            if start is None:
                continue
            n = 0
            for v in row[start:]:
                if not v:
                    break
                n += 1
            best = max(best, n)
        levels[name] = min(1.0, best / BAR_W)
    return levels


def find_seed(ctx, cfg):
    """按优先级选种子：跳过已经满仓的作物和种子用完的作物。"""
    order_list = cfg.get("seed_priority") or ["玉米", "小麦", "土豆", "番茄"]
    full = float(cfg.get("full_percent", 96)) / 100
    levels = read_crop_levels(ctx)
    summary = "、".join(f"{n}{int(levels.get(n, 0) * 250)}" for n in order_list)
    for name in order_list:
        if levels.get(name, 0) >= full:
            continue
        seed = ctx.find(SEED_TPL.get(name, ""), timeout=0.8, threshold=0.75)
        if seed:
            return seed, name, summary
    return None, None, summary


def find_ripe(ctx):
    """在农田视图里找成熟作物（金黄色的小麦穗、玉米棒），返回最密集处的屏幕坐标。"""
    cv2, np = ctx.cv2, ctx.np
    img = ctx.screen()
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (18, 150, 200), (30, 255, 255))
    mask[:250] = 0
    mask[595:] = 0                       # 下面是种子栏
    mask[:, 360:] = 0                    # 右边是界面按钮
    lab = ctx.find("farm_label.png", timeout=0, threshold=0.8)
    if lab:                              # 价格牌、作物名、倒计时条也是橙黄色，挖掉
        lx, ly = lab[0] - ctx.win.left, lab[1] - ctx.win.top
        mask[max(0, ly - 30):ly + 40, max(0, lx - 40):lx + 160] = 0
    dens = cv2.blur((mask > 0).astype(np.float32), (31, 31))
    _, val, _, loc = cv2.minMaxLoc(dens)
    if val < 0.45:
        return None
    return ctx.win.left + loc[0], ctx.win.top + loc[1]


def h_plant(ctx, cfg):
    """点进农田：出现镰刀就收割，出现种子栏就播种，反复几次直到两样都做完。"""
    # 农田旁边固定有一块「37300 / 10 / 1000」的价格牌，用它定位，不管种的是什么作物都能找到
    label = find_building(ctx, ["farm_label.png"], [PAN_SW, None], threshold=0.85, quiet=True)
    if label:
        pt = (label[0] + 40, label[1] + 70)
    else:
        pt = find_building(ctx, ["corn.png", "empty_plot.png"], [PAN_SW], threshold=0.75, quiet=True)
    if not pt:
        ctx.log(f"没找到农田，截图 {ctx.save_debug('farm_view')}", "warn")
        return
    ctx.click(*pt)
    ctx.sleep(1.8)
    done = {"harvest": 0, "plant": 0}
    for _ in range(8):
        sickle = ctx.find("sickle.png", timeout=1, threshold=0.7)
        if not sickle and done["harvest"] < 3:
            ripe = find_ripe(ctx)            # 点到的是没熟的地时不会出镰刀，改点金黄色的成熟作物
            if ripe:
                ctx.click(*ripe)
                ctx.sleep(1.5)
                sickle = ctx.find("sickle.png", timeout=1, threshold=0.7)
        if sickle and done["harvest"] < 3:
            ctx.drag_from(sickle, FIELD_SWEEP, step_time=0.15, after=1.5)
            ctx.log("用镰刀收割了一遍")
            done["harvest"] += 1
        else:
            seed, name, summary = find_seed(ctx, cfg)
            if not seed and done["plant"] < 4:
                # 种子栏没出来：直接点一块空地再找一次（收割后常停在作物详情上）
                empty = ctx.find("empty_plot.png", timeout=0.8, threshold=0.75)
                if empty:
                    ctx.click(*empty)
                    ctx.sleep(1.5)
                    seed, name, summary = find_seed(ctx, cfg)
                if not seed and done["harvest"] and not done["plant"]:
                    ctx.log(f"没看到种子栏，截图 {ctx.save_debug('no_seedbar')}", "warn")
            if seed and done["plant"] < 4:
                ctx.save_debug(f"plant_before_{name}")
                ctx.drag_from(seed, FIELD_SWEEP, step_time=0.15, after=1.5)
                ctx.save_debug(f"plant_after_{name}")
                ctx.log(f"拖动{name}种子播种了一遍（库存约：{summary}）")
                done["plant"] += 1
            else:
                if done["plant"] == 0 and ctx.find("seed_wheat.png", timeout=0, threshold=0.75):
                    ctx.log(f"优先级里的作物都满仓或没种子了，不播种（库存约：{summary}）", "warn")
                break
        close_popups(ctx)
        # 再进一次农田，看还有没有要收割或播种的：优先用价格牌定位（收割后游戏常会退回地图）
        ctx.sleep(1.0)
        lab = ctx.find("farm_label.png", timeout=0.5, threshold=0.85)
        if not lab:
            leave_farm(ctx)
            lab = find_building(ctx, ["farm_label.png"], [PAN_SW, None], threshold=0.85, quiet=True)
        nxt = (lab[0] + 40, lab[1] + 70) if lab else None
        if not nxt:
            break
        ctx.click(*nxt)
        ctx.sleep(1.8)
    if done["harvest"] and not done["plant"]:
        ctx.log(f"收割后没能补种，截图 {ctx.save_debug('after_harvest')}", "warn")
    leave_farm(ctx)
    ensure_map(ctx)
    if not done["harvest"] and not done["plant"]:
        ctx.log("田里的作物还在生长，本轮不操作")


def find_pins(ctx):
    """按颜色找地图上橙色的领取气泡，返回窗口内坐标（避开四周的界面按钮）。"""
    cv2, np = ctx.cv2, ctx.np
    img = ctx.screen()
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (15, 140, 225), (26, 255, 255))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    h_img, w_img = img.shape[:2]
    pins = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        # 领取气泡大小很固定（约 35x42），橙色帐篷屋顶的色块尺寸不一样，借此排除
        if not (32 <= w <= 37 and 39 <= h <= 45 and area > 550):
            continue
        cx, cy = x + w // 2, y + int(h * 0.4)
        if cy < 160 or cy > h_img - 160 or cx < 60 or cx > w_img - 65:
            continue
        pins.append((cx, cy, area))
    pins.sort(key=lambda p: -p[2])
    return [(x, y) for x, y, _ in pins]


def collect_here(ctx, limit=12):
    n = 0
    for _ in range(limit):
        pins = find_pins(ctx)
        if not pins:
            break
        ctx.click_at(*pins[0], after=1.2)
        n += 1
        ensure_map(ctx)          # 万一点开了建筑界面就退出来
    return n


def h_collect(ctx, cfg):
    if not go_anchor(ctx):
        return
    total = collect_here(ctx)
    if cfg.get("range", "附近+四周") != "装备厂附近":
        for name, (dx, dy) in list(SEARCH_DIRS.items())[:4] + list(SEARCH_DIRS.items())[4:]:
            if not go_anchor(ctx):
                break
            for _ in range(2):
                ctx.pan((207, 420), (207 + dx * 130, 420 + dy * 130), steps=6, after=1.0)
                total += collect_here(ctx)
    if total:
        ctx.log(f"地图收集：点了 {total} 个领取气泡")


def h_redeem(ctx, cfg):
    codes = [c.strip() for c in str(cfg.get("codes", "")).splitlines() if c.strip()]
    used = ctx.state.setdefault("redeemed", [])
    todo = [c for c in codes if c not in used]
    if not todo:
        return
    for code in todo:
        ctx.close_popups()
        for step in ["avatar.png", "settings.png", "redeem_entry.png", "redeem_input.png"]:
            if not ctx.tap(step, timeout=3):
                ctx.log(f"兑换码流程卡在 {step}，本轮放弃", "warn")
                ctx.go_home()
                return
        ctx.type_text(code)
        ctx.tap("redeem_confirm.png", timeout=2, after=1.5)
        used.append(code)
        ctx.save_state()
        ctx.log(f"已提交兑换码 {code}")
        ctx.go_home()


def precheck(ctx):
    """每轮开始前看一眼有没有断线/异地登录对话框，返回 True 表示这轮先别操作。"""
    if ctx.win is None:
        return False
    return check_disconnect(ctx)


HANDLERS = {
    "collect": h_collect,
    "forge": h_forge,
    "plant": h_plant,
    "breed": h_breed,
    "redeem": h_redeem,
}


def default_config():
    return {"modules": {m["id"]: {
        "enabled": m["status"] == "config",
        **({"interval": m["interval"]} if "interval" in m else {}),
        **{f["key"]: f["default"] for f in m.get("fields", [])},
    } for m in MODULES}}


def public_schema():
    return {"groups": GROUPS,
            "modules": [{k: v for k, v in m.items() if k != "handler"} for m in MODULES]}
