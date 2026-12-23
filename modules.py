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
     "interval": 5, "desc": "通过左侧生产队列打开装备厂：领取成品，按设定的材料优先级继续锻造，材料不够就自动换下一种。",
     "templates": ["forge_shortcut.png", "forge_start.png", "forge_busy.png", "back.png",
                   "reward_close.png", "levelup.png"],
     "fields": [order("rarity_order", "材料稀有度优先级", ["稀有", "史诗", "传说"],
                      hint="排在前面的先用；材料数字变红（不够一次锻造）就换下一种"),
                order("weapon_order", "武器类型顺序", ["枪械", "防具", "兵刃"]),
                sel("switch_mode", "材料用完时先换什么",
                    ["先换武器类型（稀有用光三种再用史诗）", "先换稀有度（枪械稀有→史诗→传说，再换防具）"])]},
    {"id": "plant", "group": "daily", "name": "农田种植", "status": "ready", "handler": "plant",
     "interval": 20, "desc": "找到农田，用镰刀收割成熟作物，再拖动种子种满空地。",
     "templates": ["forge_shortcut.png", "back.png", "farm_label.png", "sickle.png", "seed_corn.png"],
     "fields": [order("seed_priority", "种植优先级（排在前面的没满仓就先种）",
                      ["玉米", "小麦", "土豆", "番茄", "胡萝卜", "卷心菜", "大豆"],
                      hint="农田界面左上角每种作物下面的白条就是库存，白条满了（约 280 个）就换下一种"),
                num("full_percent", "白条达到百分之多少算满仓", 96, 50, 100),
                sw("plant_all_lit", "种子栏里亮着的种子都种", True,
                   hint="优先级里的都满仓或没种子时，再把种子栏里其它亮着（有数量）的种子也种上，包括活动限时种子")]},
    {"id": "port", "group": "daily", "name": "贸易港口货船", "status": "ready", "handler": "port",
     "interval": 30, "desc": "通过左侧队列打开贸易港口：货船回港就「收货」，再「全部交货」让它出发；要的货不够就跳过那条船。",
     "templates": ["port_shortcut.png", "port_title.png"],
     "fields": [sw("deliver", "收货后自动交货", True,
                   hint="只在货船要的东西全部够（数字是绿色）时才交；有红色数字就跳过这条船，绝不点加速")]},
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
    {"id": "idle_reward", "group": "dungeon", "name": "闯关挂机收益", "status": "ready", "handler": "idle_reward",
     "interval": 120, "desc": "左下角「闯关」→ 再点左下角的挂机计时器 →「领取奖励」。没攒满也能领，上面的「执行间隔」就是领取间隔（收益最多攒 15 小时，间隔别超过 900 分钟）。",
     "templates": ["stage_tab.png", "stage_fight.png", "idle_reward_title.png", "idle_claim.png"],
     "fields": []},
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
    {"id": "recruit", "group": "world", "name": "联盟城市募兵", "status": "ready", "handler": "recruit",
     "interval": 60, "desc": "右下角「联盟」→「联盟城市」→ 第一个城市 →「募兵」。物资够就一直募，有物资不够（数字变红）就停。",
     "templates": ["alliance_tab.png", "alli_city_entry.png", "alli_cities_title.png", "recruit_btn.png"],
     "fields": [num("max_times", "每次最多连续募兵几次", 10, 1, 100,
                    hint="每募一次会消耗面板上要求的物资（会用到农田作物），募完会马上换一批新需求")]},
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
SEED_TPL = {"小麦": "seed_wheat.png", "玉米": "seed_corn.png", "土豆": "seed_potato.png",
            "番茄": "seed_tomato.png", "胡萝卜": "seed_carrot.png", "卷心菜": "seed_cabbage.png",
            "大豆": "seed_soybean.png"}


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
        if ctx.find("first_charge.png", threshold=0.8):
            # 「首充送传说英雄」弹窗没有 X：点弹窗左下方外面的空白处关掉，绝不点礼包按钮
            ctx.log("关掉「首充送传说英雄」弹窗")
            ctx.click_at(22, 727, after=1.5)
            n += 1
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
    leave_farm(ctx)                      # 脚本在农田里被停掉再启动时，画面会还停在农田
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
    # 拖动距离太短会被游戏当成点击，误点开装备厂或「农田建造」弹窗，所以要拖够 45 像素
    ctx.pan((207, 380), (207, 425), steps=6, after=1.5)


def tap_forge_shortcut(ctx):
    for i in range(3):
        # 窗口大小变了以后图标会被缩放得有点糊，0.6 仍远高于别的图标（约 0.37）
        if ctx.tap("forge_shortcut.png", timeout=2, threshold=0.6, after=1.5):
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
    # 装备厂有成品时，点图标会先弹「恭喜获得」挡住返回键，所以要反复关弹窗、点返回，
    # 直到确认装备厂界面真的关掉了，否则后面拖地图、找农田全都会在装备厂界面里乱点
    for _ in range(4):
        close_popups(ctx)
        if not ctx.find("back.png", timeout=1.0):
            return True
        ctx.tap("back.png", timeout=0, after=1.5)
    close_popups(ctx)
    if ctx.find("back.png", timeout=0.5):
        ctx.log(f"装备厂界面关不掉，截图 {ctx.save_debug('forge_stuck')}", "warn")
        return False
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


# 装备厂界面（窗口像素）：三个材料页签、每页四档材料（稀有 / 史诗 / 传说 / 神话）
FORGE_TABS = {"枪械": (78, 396), "防具": (208, 396), "兵刃": (338, 396)}   # 页签只有下半部分能点（文字那一行点了没反应）
FORGE_TAB_PROBE = {"枪械": 30, "防具": 160, "兵刃": 290}        # 页签左侧空白处，选中时是亮白色
FORGE_TAB_Y = 395
FORGE_TILES = {"稀有": 97, "史诗": 172, "传说": 246, "神话": 322}
FORGE_TILE_Y = 462          # 材料图标
FORGE_NUM_Y = (480, 496)    # 图标下方「拥有/需要」数字，够用是白字，不够是红字


def forge_tab_selected(ctx, weapon):
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    x = FORGE_TAB_PROBE[weapon]
    return hsv[FORGE_TAB_Y - 3:FORGE_TAB_Y + 3, x - 4:x + 4, 2].mean() > 190


def forge_material_ok(ctx, rarity):
    """看材料图标下面的数字：白字 = 够锻造一次，红字 = 不够。返回 True / False / None（看不清）。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    x = FORGE_TILES[rarity]
    y0, y1 = FORGE_NUM_Y
    h, sat, v = hsv[y0:y1, x - 28:x + 28, 0], hsv[y0:y1, x - 28:x + 28, 1], hsv[y0:y1, x - 28:x + 28, 2]
    red = int((((h < 8) | (h > 172)) & (sat > 120) & (v > 120)).sum())
    white = int(((sat < 40) & (v > 225)).sum())
    if red > 40 and red > white:
        return False
    if white > 40 and white > red:
        return True
    return None


def forge_plan(cfg):
    rar = [r for r in (cfg.get("rarity_order") or ["稀有", "史诗", "传说"]) if r in FORGE_TILES]
    wpn = [w for w in (cfg.get("weapon_order") or ["枪械", "防具", "兵刃"]) if w in FORGE_TABS]
    if str(cfg.get("switch_mode", "")).startswith("先换稀有度"):
        return [(w, r) for w in wpn for r in rar]
    return [(w, r) for r in rar for w in wpn]


def forge_is_busy(ctx):
    """锻造中底部是黄色「加速」按钮，空闲时是蓝色「开始锻造」。"""
    if ctx.find("forge_busy.png", timeout=0):
        return True
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    patch = hsv[730:750, 170:245]
    hue = float(ctx.np.median(patch[..., 0]))
    return 10 <= hue <= 35 and float(patch[..., 1].mean()) > 90


def forge_open_tab(ctx, weapon):
    x, y = FORGE_TABS[weapon]
    # 依次试页签文字、页签上半部、页签左侧几个点，按住稍久一点再松开
    for dx, dy in ((0, 0), (0, 4), (-30, 0)):
        if forge_tab_selected(ctx, weapon):
            return True
        if not ctx.find("forge_start.png", timeout=0) and not forge_is_busy(ctx):
            return False          # 面板被关掉了
        sx, sy = ctx.to_screen(x + dx, y + dy)
        ctx.pg.moveTo(sx, sy, duration=0.15)
        ctx.sleep(0.2)
        ctx.pg.mouseDown()
        ctx.sleep(0.2)
        ctx.pg.mouseUp()
        ctx.sleep(1.2)
    return forge_tab_selected(ctx, weapon)


def h_forge(ctx, cfg):
    ensure_map(ctx)
    if not tap_forge_shortcut(ctx):
        ctx.log("左侧队列里没找到装备厂图标，跳过", "warn")
        return
    if close_popups(ctx):
        ctx.log("领取了锻造成品")
    ctx.sleep(1.0)
    if forge_is_busy(ctx):
        ctx.log("装备厂正在锻造中")
        ctx.tap("back.png", timeout=2, after=1.2)
        return
    if not ctx.find("forge_start.png", timeout=2):
        ctx.log(f"没认出装备厂界面，截图 {ctx.save_debug('forge_view')}", "warn")
        ctx.tap("back.png", timeout=2, after=1.2)
        return
    lacking = []
    for weapon, rarity in forge_plan(cfg):
        name = f"{rarity}{weapon}材料"
        if not forge_open_tab(ctx, weapon):
            ctx.log(f"切不到「{weapon}材料」页签，截图 {ctx.save_debug('forge_tab')}", "warn")
            continue
        ok = forge_material_ok(ctx, rarity)
        if ok is False:
            lacking.append(name)
            continue
        ctx.click_at(FORGE_TILES[rarity], FORGE_TILE_Y, after=1.0)
        close_popups(ctx)
        if ok is None:
            ok = forge_material_ok(ctx, rarity)
            if ok is False:
                lacking.append(name)
                continue
        if not ctx.tap("forge_start.png", timeout=2, after=1.8):
            ctx.log(f"选了{name}后没找到「开始锻造」，截图 {ctx.save_debug('forge_nostart')}", "warn")
            continue
        close_popups(ctx)
        ctx.sleep(1.0)
        if forge_is_busy(ctx):
            note = f"（{'、'.join(lacking)}不够，已跳过）" if lacking else ""
            ctx.log(f"开始锻造：{name}{note}")
            ctx.tap("back.png", timeout=2, after=1.2)
            return
        ctx.log(f"用{name}锻造失败（可能材料或金币不够），换下一种，截图 {ctx.save_debug('forge_fail')}", "warn")
        lacking.append(name)
        ensure_forge_panel = ctx.find("forge_start.png", timeout=1)
        if not ensure_forge_panel:
            break
    ctx.log(f"设定的材料都不够锻造了：{'、'.join(lacking) or '无'}", "warn")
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


def find_water(ctx):
    """找一块纯海面（没有建筑、田地）的位置，返回窗口像素坐标；找不到返回 None。"""
    cv2, np = ctx.cv2, ctx.np
    hsv = cv2.cvtColor(ctx.screen(), cv2.COLOR_BGR2HSV)
    m = (cv2.inRange(hsv, (100, 95, 110), (112, 215, 225)) > 0).astype(np.float32)
    m[:135] = 0
    m[585:] = 0                          # 下面是种子栏
    m[:, :70] = 0
    m[:, 345:] = 0
    dens = cv2.blur(m, (61, 61))
    _, val, _, loc = cv2.minMaxLoc(dens)
    return loc if val > 0.93 else None


def leave_farm(ctx):
    """只有在农田视图里（有「自动种植」字样或种子栏）才点海面退出，避免在地图上误点建筑。"""
    for _ in range(2):
        if not (ctx.find("farm_marker.png", timeout=0.5, threshold=0.42)
                or ctx.find("seed_wheat.png", timeout=0, threshold=0.75)):
            return
        ctx.click_at(*(find_water(ctx) or WATER), after=1.2)


CROP_ROWS = ["小麦", "玉米", "土豆", "番茄", "胡萝卜", "卷心菜", "大豆"]   # 农田界面左上角库存列表的顺序
CROP_ROW_Y = [137, 156, 174, 193, 211, 230, 249]                       # 每行白色库存条所在的高度
BAR_X0, BAR_W = 15, 38                                            # 白条起点和满格长度（像素）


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
        bar = hsv[y - 1:y + 2, BAR_X0:BAR_X0 + 42]
        over = ((bar[..., 0] > 165) | (bar[..., 0] < 5)) & (bar[..., 1] > 120) & (bar[..., 2] > 180)
        if over.sum() > 30:          # 超过仓库上限时白条会变成红色，算满仓
            levels[name] = 1.0
            continue
        levels[name] = min(1.0, best / BAR_W)
    return levels


def seed_greyed(ctx, pt):
    """种子栏里数量为 0 的种子图标会变成灰色：看图标区域的平均饱和度。"""
    try:
        # 窗口大小和基准不一样时要按比例换算，否则量到的是别的位置，灰色种子会被当成有货
        sx, sy = ctx.win_scale()
        x, y = int(round((pt[0] - ctx.win.left) / sx)), int(round((pt[1] - ctx.win.top) / sy))
        img = ctx.screen()
        reg = img[max(0, y - 18):y + 18, max(0, x - 16):x + 16]
        sat = ctx.cv2.cvtColor(reg, ctx.cv2.COLOR_BGR2HSV)[..., 1].mean()
        return sat < 30
    except Exception:
        return False


def find_seed(ctx, cfg, skip=()):
    """按优先级选种子：跳过已经满仓的作物和种子用完的作物。"""
    order_list = cfg.get("seed_priority") or ["玉米", "小麦", "土豆", "番茄"]
    full = float(cfg.get("full_percent", 96)) / 100
    levels = read_crop_levels(ctx)
    for _ in range(3):
        if any(levels.values()):
            break
        ctx.sleep(1.0)               # 刚进农田时左上角库存栏还没显示出来，等一下再读
        levels = read_crop_levels(ctx)
    if not any(levels.values()):
        ctx.log("没读到左上角的作物库存，这次先不播种", "warn")
        return None, None, "未知"
    summary = "、".join(f"{n}{int(levels.get(n, 0) * 280)}" for n in order_list)
    import time as _t
    nos = ctx.state.setdefault("no_seed", {})
    for name in order_list:
        if levels.get(name, 0) >= full or name in skip:
            continue
        if _t.time() - nos.get(name, 0) < 600:
            continue          # 10 分钟内拖过这种种子却种不上（种子用完了），先换下一种
        seed = ctx.find(SEED_TPL.get(name, ""), timeout=0.8, threshold=0.75)
        if seed and seed_greyed(ctx, seed):
            continue          # 种子图标是灰色的 = 这种种子数量为 0
        if seed:
            return seed, name, summary
    if cfg.get("plant_all_lit", True):
        for name, pt in lit_seed_slots(ctx):
            if name in skip or _t.time() - nos.get(name, 0) < 600:
                continue
            if name in levels and levels.get(name, 0) >= full:
                continue          # 认得出的作物，满仓了就不种
            return pt, name, summary
    return None, None, summary


# 种子栏的格子位置（窗口基准 415x794 下的中心点）：每行 6 个，最多 3 行
SEED_GRID_X = [45, 112, 180, 245, 312, 378]
SEED_GRID_Y = [636, 694, 752]


def lit_seed_slots(ctx):
    """扫种子栏每个格子：亮着（有颜色、有数量）的种子按从左到右、从上到下返回。
    认得出的用作物名，认不出的（比如活动限时种子）叫「其他种子 行-列」。
    灰色 = 数量为 0；深蓝底 = 空格子。"""
    img = ctx.screen()
    hsv = ctx.cv2.cvtColor(img, ctx.cv2.COLOR_BGR2HSV)
    known = {}
    for name, tpl in SEED_TPL.items():
        pt = ctx.find(tpl, timeout=0, threshold=0.75)
        if pt:
            sx, sy = ctx.win_scale()
            known[name] = ((pt[0] - ctx.win.left) / sx, (pt[1] - ctx.win.top) / sy)
    out = []
    for r, y in enumerate(SEED_GRID_Y):
        for c, x in enumerate(SEED_GRID_X):
            reg = hsv[y - 18:y + 18, x - 16:x + 16]
            sat, val = reg[..., 1].mean(), reg[..., 2].mean()
            if not (30 <= sat <= 120 and val >= 135):
                continue
            name = next((n for n, (kx, ky) in known.items() if abs(kx - x) < 25 and abs(ky - y) < 25), None)
            out.append((name or f"其他种子{r + 1}-{c + 1}", ctx.to_screen(x, y)))
    return out


WORLD_BTN = (372, 758)     # 主界面右下角「世界」按钮（窗口像素）


def crop_ratio(ctx):
    """农田视图里绿色作物 + 金黄成熟作物占田地区域的比例。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    reg = hsv[250:590, 0:350]
    g = ctx.cv2.inRange(reg, (35, 120, 120), (85, 255, 255)).mean() / 255
    y = ctx.cv2.inRange(reg, (18, 150, 200), (30, 255, 255)).mean() / 255
    return g + y


def refresh_via_world(ctx):
    leave_farm(ctx)
    ensure_map(ctx)
    wake_hud(ctx)
    ctx.click_at(*WORLD_BTN, after=4)
    close_popups(ctx)
    if not leave_world_map(ctx):
        ctx.log(f"没进到世界地图，截图 {ctx.save_debug('world_refresh')}", "warn")
    ctx.sleep(2)
    ensure_map(ctx)


def save_last(ctx, tag):
    try:
        import os as _os
        d = _os.path.join(ctx.engine.base, "debug")
        _os.makedirs(d, exist_ok=True)
        ctx.cv2.imencode(".png", ctx.screen())[1].tofile(_os.path.join(d, tag + ".png"))
    except Exception:
        pass


def find_crops_on_map(ctx):
    """地图视图里找一片作物（绿苗或金黄成熟作物），返回最密集处的屏幕坐标。"""
    cv2, np = ctx.cv2, ctx.np
    hsv = cv2.cvtColor(ctx.screen(), cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (18, 150, 200), (30, 255, 255)) | cv2.inRange(hsv, (35, 120, 120), (85, 255, 255))
    m[:130] = 0
    m[620:] = 0
    m[:, :65] = 0
    m[:, 350:] = 0
    dens = cv2.blur((m > 0).astype(np.float32), (41, 41))
    _, val, _, loc = cv2.minMaxLoc(dens)
    if val < 0.35:
        return None
    return ctx.win.left + loc[0], ctx.win.top + loc[1]


FARM_PLOT_SW = (150, 300)   # 以装备厂为基准往西南拖一下后，农田里一块地的位置（窗口像素）


def find_farm_label(ctx, timeout=0, threshold=0.85):
    """农田价格牌：旧模板「金币+37300」；农田升级后价格变成 38300，左边金币常被资源栏挡住，
    所以再用只有数字「38300」的新模板找，换算成旧模板中心（往左 6 像素）。"""
    pt = ctx.find("farm_label.png", timeout=timeout, threshold=threshold)
    if pt:
        return pt
    pt = ctx.find("farm_label2.png", timeout=timeout, threshold=threshold)
    if pt:
        return (pt[0] - 6, pt[1])
    return None


def find_empty_on_map(ctx):
    """地图画面里找一块露出来最多的空地，返回它的中心（屏幕坐标）。
    不能用小块木纹模板：它会匹配到两块田的接缝上，点了没反应。"""
    cv2, np = ctx.cv2, ctx.np
    m = brown_mask(ctx, cv2.cvtColor(ctx.screen(), cv2.COLOR_BGR2HSV))
    m[:255] = 0
    m[600:] = 0
    m[:, :60] = 0
    m[:, 360:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, _, st, cen = cv2.connectedComponentsWithStats(m)
    best = None
    for k in range(1, n):
        x, y, w, h, area = st[k]
        if 60 <= w <= 102 and 44 <= h <= 65 and area > 2000 and (best is None or area > best[0]):
            best = (area, cen[k])
    if best is None:
        return None
    return ctx.to_screen(float(best[1][0]), float(best[1][1]))


FARM_AT_ANCHOR = (110, 571)   # 镜头停在装备厂时，左下角那块田的中心（不管种没种东西都在这）


def locate_farm(ctx, way=0):
    """找农田的点击位置。way=0 先看当前画面，没有再回装备厂；1 直接以装备厂定位；2 装备厂往西南拖一下再找。"""
    ensure_map(ctx)
    if way == 0:
        # 刚退出农田时镜头就停在农田旁边，不用再去点左侧队列的装备厂
        label = find_farm_label(ctx, timeout=0.8, threshold=0.85)
        if label:
            return (label[0] + 40, label[1] + 70)
        plot = find_empty_on_map(ctx)
        if plot:
            return plot
    if not go_anchor(ctx):
        return None
    if way < 2:
        return ctx.to_screen(*FARM_AT_ANCHOR)
    ctx.pan(*PAN_SW)
    label = find_farm_label(ctx, timeout=0.8, threshold=0.85)
    if label:
        return (label[0] + 40, label[1] + 70)
    return find_empty_on_map(ctx) or find_crops_on_map(ctx) or ctx.to_screen(*FARM_PLOT_SW)


def in_farm_view(ctx):
    return bool(ctx.find("farm_marker.png", timeout=0.8, threshold=0.42)
                or ctx.find("sickle.png", timeout=0, threshold=0.7)
                or ctx.find("seed_wheat.png", timeout=0, threshold=0.75))


# ---- 田块网格 ----
# 点哪块田，镜头就会把那块田移到画面固定位置 PLOT_C；其余的田按斜方格排在四周。
PLOT_C = (210, 427)
PLOT_DX, PLOT_DY = 69, 41.3


def brown_mask(ctx, hsv):
    return ctx.cv2.inRange(hsv, (5, 55, 55), (20, 155, 170))


def plot_anchor(ctx, img):
    """点开的那块田的中心。正常就是 PLOT_C；用完整露出来的空地校准几个像素的误差。"""
    cv2, np = ctx.cv2, ctx.np
    m = brown_mask(ctx, cv2.cvtColor(img, cv2.COLOR_BGR2HSV))
    m[:250] = 0
    m[600:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(m)
    off = []
    for x, y, w, h, area in st[1:]:
        if not (88 <= w <= 102 and 55 <= h <= 65 and area > 3000):
            continue
        ex, ey = x + w / 2 - PLOT_C[0], y + h / 2 - PLOT_C[1]
        u, v = ex / PLOT_DX, ey / PLOT_DY            # u=i-j, v=i+j
        i, j = round((u + v) / 2), round((v - u) / 2)
        off.append((ex - (i - j) * PLOT_DX, ey - (i + j) * PLOT_DY))
    if not off:
        return PLOT_C
    dx, dy = np.median(np.array(off), axis=0)
    return PLOT_C[0] + float(dx), PLOT_C[1] + float(dy)


def cell_kind(ctx, hsv, x, y):
    """一格是什么：empty 空地 / gold 金黄成熟 / red 番茄熟了 / crop 其他作物 / sprout 小苗 / None 不是田。"""
    cv2 = ctx.cv2
    x, y = int(round(x)), int(round(y))
    p = hsv[max(0, y - 11):y + 12, max(0, x - 24):x + 25]
    if p.size == 0:
        return None
    brown = brown_mask(ctx, p).mean() / 255
    if brown > 0.72:
        return "empty"
    q = hsv[max(0, y - 34):y + 14, max(0, x - 30):x + 31]
    gold = cv2.inRange(q, (18, 150, 200), (30, 255, 255)).mean() / 255
    green = cv2.inRange(q, (32, 90, 60), (88, 255, 255)).mean() / 255
    red = (cv2.inRange(q, (0, 170, 150), (6, 255, 255)) | cv2.inRange(q, (174, 170, 150), (180, 255, 255))).mean() / 255
    if gold > 0.30 or (gold > 0.10 and green > 0.12):
        return "gold"
    if red > 0.08 and green > 0.12:
        return "red"
    if green > 0.25:
        return "crop"
    if brown > 0.30:
        return "sprout"                      # 刚种下的小苗，还露着泥土
    return None


def edge_x(x):
    """屏幕边上只露出一半的田，改用露出来的那一半。"""
    if -12 <= x < 20:
        return 20
    if 395 < x <= 427:
        return 395
    return x


def scan_plots(ctx, farm_view=True, hidden=None, visible=None):
    """从点开的那块田往四周找相连的田，返回 {(i, j): (x, y, 种类)}，(0, 0) 是点开的那块。
    hidden 传一个集合进来，会把紧挨着田、但在屏幕外或被界面挡住看不到的格子放进去；
    visible 同理，放看得到的格子（不管是不是田）。"""
    img = ctx.screen()
    hsv = ctx.cv2.cvtColor(img, ctx.cv2.COLOR_BGR2HSV)
    ax, ay = plot_anchor(ctx, img)
    # 地图画面左边是生产队列、右边是活动图标，不能点；农田画面没有这些
    x0, x1 = (14, 400) if farm_view else (78, 342)
    out, seen, todo = {}, set(), [(0, 0)]
    while todo:
        c = todo.pop(0)
        if c in seen:
            continue
        seen.add(c)
        i, j = c
        x, y = ax + (i - j) * PLOT_DX, ay + (i + j) * PLOT_DY
        if farm_view:
            x = edge_x(x)
        if not (x0 <= x <= x1 and 262 <= y <= 593):
            if hidden is not None:
                hidden.add(c)
            continue
        if visible is not None:
            visible.add(c)
        kind = cell_kind(ctx, hsv, x, y)
        if kind:
            out[c] = (x, y, kind)
        if kind or c == (0, 0):
            todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return out


def sweep_points(ctx):
    """拖动路线：从点开的那块田开始，一圈一圈往外，每一步都走到相邻的田，不跳格。"""
    ax, ay = plot_anchor(ctx, ctx.screen())
    path, (i, j) = [(0, 0)], (0, 0)
    for r in range(1, 5):
        i, j = i + 1, j                      # 走到外一圈
        path.append((i, j))
        for di, dj, n in ((0, 1, 2 * r - 1), (-1, 0, 2 * r), (0, -1, 2 * r), (1, 0, 2 * r)):
            for _ in range(n):
                i, j = i + di, j + dj
                path.append((i, j))
    pts = []
    for i, j in path:
        x, y = edge_x(ax + (i - j) * PLOT_DX), ay + (i + j) * PLOT_DY
        if 14 <= x <= 400 and 258 <= y <= 593:   # 再往下是种子栏
            pts.append((x, y))
    return pts


def h_plant(ctx, cfg):
    """点进农田：先收熟的，再种空地；每次都从点开的那块田起手，拖完检查有没有漏的，漏了就点漏的那块再来。"""
    import time as _t
    entered = False
    for way in (0, 1, 2, 1):
        if way == 1 and entered is None:
            # 游戏偶尔会卡住不显示农田，去世界地图转一圈再回来就好了
            ctx.log("没能进入农田界面，去世界地图切换一下刷新画面")
            refresh_via_world(ctx)
        pt = locate_farm(ctx, way)
        if pt:
            ctx.click(*pt)
            ctx.sleep(1.8)
            if in_farm_view(ctx):
                entered = True
                break
        if way == 2:
            entered = None
    if not entered:
        ctx.log(f"刷新后还是进不了农田，截图 {ctx.save_debug('farm_view')}", "warn")
        ensure_map(ctx)
        return
    save_last(ctx, "farm_enter")

    harvest = plant = opens = 0
    probed = []                 # 点过但没出镰刀（没熟）的作物颜色，同样的不再点
    pos = [0, 0]                # 现在点开的是哪块田（以最初点开的那块为原点）
    seen = set()                # 已经看清楚过的格子
    pending = {}                # 紧挨着田、还没看清的格子 -> 已经试着去看过几次
    moves = 0
    skip = set()                # 这一趟里拖了却一块都没种上的种子，先换别的种
    cells = {}
    no_seed = False

    def open_cell(c, cell):
        pos[0] += c[0]
        pos[1] += c[1]
        ctx.click(*ctx.to_screen(cell[0], cell[1]))
        ctx.sleep(1.6)

    def colour(cell):
        x, y = int(cell[0]), int(cell[1])
        img = ctx.screen()
        return img[max(0, y - 30):y + 12, max(0, x - 28):x + 29].reshape(-1, 3).mean(axis=0)

    for _ in range(30):
        close_popups(ctx)
        sickle = ctx.find("sickle.png", timeout=0.8, threshold=0.7)
        if sickle and harvest < 6:
            save_last(ctx, "harvest_last")
            ctx.sweep_from(sickle, sweep_points(ctx), after=1.8)
            harvest += 1
            seen.clear()
            pending.clear()                     # 收完田变了样，屏幕外的要重新看
            ctx.log(f"用镰刀收割了第 {harvest} 遍（从点开的那块田开始，满仓的作物也照样收）")
            continue

        view = in_farm_view(ctx)
        hidden, visible = set(), set()
        cells = scan_plots(ctx, view, hidden, visible)
        # 看到了但还没处理的（空地、熟的）也算没看完，免得镜头挪走后忘了回来
        undone = {c for c, cell in cells.items() if cell[2] in (("gold", "red") if no_seed else ("empty", "gold", "red"))}
        seen |= {(pos[0] + i, pos[1] + j) for i, j in visible - undone}
        for i, j in hidden | undone:
            pending.setdefault((pos[0] + i, pos[1] + j), 0)
        near = sorted(cells.items(), key=lambda kv: abs(kv[1][0] - PLOT_C[0]) + abs(kv[1][1] - PLOT_C[1]))

        # 1. 还有熟的没收：点开它（镜头会移过去），下一轮从它开始收
        if harvest < 6 and len(probed) < 4:
            rank = {"gold": 0, "red": 1, "crop": 2}
            target = None
            for c, cell in sorted(near, key=lambda kv: rank.get(kv[1][2], 9)):
                if cell[2] not in rank:
                    continue
                col = colour(cell)
                if c == (0, 0) and view:
                    probed.append(col)       # 已经点开着，没出镰刀 = 没熟
                    continue
                if any(abs(col - p).max() < 14 for p in probed):
                    continue
                target = (c, cell, col)
                break
            if target:
                open_cell(*target[:2])
                if not ctx.find("sickle.png", timeout=1, threshold=0.7):
                    probed.append(target[2])
                continue

        # 2. 还有空地：从空地起手播种
        empty = [(c, cell) for c, cell in near if cell[2] == "empty"]
        if empty and plant < 8 and not no_seed:
            bar = view and ctx.find("seed_wheat.png", timeout=0.5, threshold=0.75)
            if not bar or empty[0][0] != (0, 0):
                if opens >= 8:
                    ctx.log(f"点了空地但种子栏没出来，截图 {ctx.save_debug('no_seedbar')}", "warn")
                    break
                opens += 1
                open_cell(*empty[0])
                continue
            seed, name, summary = find_seed(ctx, cfg, skip)
            if not seed:
                ctx.log(f"还有 {len(empty)} 块空地，但优先级里的作物都满仓或没种子了（库存约：{summary}）", "warn")
                no_seed = True
                continue
            save_last(ctx, "plant_last")
            ctx.sweep_from(seed, sweep_points(ctx), after=1.8)
            plant += 1
            hidden, visible = set(), set()
            after = scan_plots(ctx, True, hidden, visible)
            # 这次没拖到的（屏幕外的）田，之前看到的空地可能还空着，要重新看
            seen = {(pos[0] + i, pos[1] + j) for i, j in visible if after.get((i, j), (0, 0, ""))[2] != "empty"}
            pending = {(pos[0] + i, pos[1] + j): 0 for i, j in hidden}
            left = sum(1 for c, _cell in empty if after.get(c, (0, 0, ""))[2] == "empty")
            ctx.log(f"播种{name}：{len(empty)} 块空地种上 {len(empty) - left} 块（库存约：{summary}）")
            if left == len(empty):
                skip.add(name)               # 剩下的空地马上换下一种，不干等
                ctx.state.setdefault("no_seed", {})[name] = _t.time()
                ctx.log(f"{name}种子一块都没种上，先改种下一种，截图 {ctx.save_debug('plant_fail')}", "warn")
            continue

        # 3. 眼前的都处理完了：田可能伸到屏幕外或被种子栏挡住，点边上的田把镜头挪过去再看一遍
        todo = [p for p, n in pending.items() if p not in seen and n < 2]
        best = None
        for p in todo:
            for c, cell in near:
                d = abs(pos[0] + c[0] - p[0]) + abs(pos[1] + c[1] - p[1])
                if c != (0, 0) and (best is None or d < best[0]):
                    best = (d, p, c, cell)
        if not best or moves >= 10:
            break
        moves += 1
        _, p, c, cell = best
        pending[p] += 1
        open_cell(c, cell)

    left = sum(1 for cell in cells.values() if cell[2] == "empty")
    if harvest or plant:
        ctx.log(f"农田处理完：收割 {harvest} 遍、播种 {plant} 遍，画面里还剩 {left} 块空地")
    if left and not no_seed:
        ctx.log(f"还有 {left} 块空地没种上，截图 {ctx.save_debug('after_harvest')}", "warn")
    leave_farm(ctx)
    ensure_map(ctx)
    if not harvest and not plant and not left:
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


# 贸易港口面板（窗口像素）：三条货船从上到下排列
PORT_BTN_Y = [309, 500, 691]      # 每条船右下角按钮（黄色「收货」/ 蓝色「全部交货」）
PORT_NUM_Y = [231, 422, 613]      # 货船需要的货物下方的数量（够是绿字，不够是红字）
PORT_BTN_X = (280, 370)
PORT_NUM_X = [109, 173, 237, 300]  # 四种货物数量的中心
PORT_CLOSE = (386, 132)           # 面板右上角 X
PORT_BLANK = (207, 600)           # 「恭喜获得」弹窗的空白处


def port_open(ctx):
    return bool(ctx.find("port_title.png", timeout=0.5, threshold=0.8))


def port_slot_state(ctx, i):
    """返回 'collect'（黄色收货）、'deliver'（蓝色全部交货）或 None（出航中 / 看不清）。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    y = PORT_BTN_Y[i]
    x0, x1 = PORT_BTN_X
    patch = hsv[y - 16:y + 16, x0:x1]
    sat = patch[..., 1] > 120
    if sat.mean() < 0.4:
        return None
    hue = float(ctx.np.median(patch[..., 0][sat]))
    if 8 <= hue <= 35:
        return "collect"
    if 95 <= hue <= 125:
        return "deliver"
    return None


def port_lacking(ctx, i):
    """货物数量里有红色数字 = 有东西不够；一个绿色数字都看不到也当作不够（看不清就别交）。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    y = PORT_NUM_Y[i]
    red = green = 0
    for x in PORT_NUM_X:
        cell = hsv[y - 5:y + 5, x - 9:x + 9]
        h, sv, v = cell[..., 0], cell[..., 1], cell[..., 2]
        red += int((((h < 8) | (h > 172)) & (sv > 120) & (v > 140)).sum())
        green += int(((h > 45) & (h < 75) & (sv > 150) & (v > 150)).sum())
    return red > 8 or green < 10


def port_enter(ctx):
    for attempt in range(3):
        ensure_map(ctx)
        if attempt:
            wake_hud(ctx)
        if ctx.tap("port_shortcut.png", timeout=2, threshold=0.75, after=2):
            if port_open(ctx):
                return True
            # 可能先弹了别的窗口，关掉后再点一次
            close_popups(ctx)
            if ctx.tap("port_shortcut.png", timeout=1, threshold=0.75, after=2) and port_open(ctx):
                return True
    return False


def h_port(ctx, cfg):
    if not port_enter(ctx):
        ctx.log(f"没能打开贸易港口（左侧队列里没找到货船图标？），截图 {ctx.save_debug('port_open')}", "warn")
        return
    done = []
    for i in range(3):
        name = f"{i + 1}号船"
        state = port_slot_state(ctx, i)
        if state == "collect":
            ctx.click_at(330, PORT_BTN_Y[i], after=1.8)
            if not port_open(ctx):
                ctx.click_at(*PORT_BLANK, after=1.5)       # 关「恭喜获得」
            if not port_open(ctx):
                close_popups(ctx)
            if not port_open(ctx):
                ctx.log(f"{name}收货后没回到港口面板，截图 {ctx.save_debug('port_collect')}", "warn")
                return
            done.append(f"{name}收货")
            state = port_slot_state(ctx, i)
        if state == "deliver":
            if not cfg.get("deliver", True):
                continue
            if port_lacking(ctx, i):
                done.append(f"{name}缺货跳过")
                continue
            ctx.click_at(330, PORT_BTN_Y[i], after=2.5)
            if not port_open(ctx):
                ctx.log(f"{name}点「全部交货」后弹出了别的窗口，截图 {ctx.save_debug('port_deliver')}，已关闭", "warn")
                ctx.tap("back.png", timeout=0.5)
                close_popups(ctx)
                return
            if port_slot_state(ctx, i) == "deliver":
                done.append(f"{name}交货没成功")
                ctx.save_debug("port_deliver_fail")
            else:
                done.append(f"{name}交货出发")
    if done:
        ctx.log("贸易港口：" + "，".join(done))
    else:
        ctx.log("贸易港口：货船都在航行中")
    ctx.click_at(*PORT_CLOSE, after=1.2)
    if port_open(ctx):
        ctx.click_at(*PORT_CLOSE, after=1.2)


# 底部导航栏（窗口像素）
ALLIANCE_TAB = (306, 765)
STAGE_TAB = (38, 765)
# 联盟
ALLI_CITY_ENTRY = (120, 225)     # 联盟主界面左上的「联盟城市」
ALLI_FIRST_CITY = (82, 270)      # 联盟城市列表里第一个城市
RECRUIT_BTN = (207, 650)
RECRUIT_NUM_Y = (519, 537)       # 「物资需求」下面四个「拥有/需要」数字
RECRUIT_NUM_X = [74, 162, 250, 340]
PANEL_CLOSE = (383, 170)         # 弹窗右上角 X
# 闯关
IDLE_BOX = (48, 605)             # 闯关界面左下角的挂机计时器
IDLE_CLAIM = (292, 643)          # 「领取奖励」
IDLE_CLOSE = (383, 180)
REWARD_BLANK = (207, 745)        # 「恭喜获得 / 点击空白区域关闭」


def open_tab(ctx, tpl, xy, check):
    """点底部导航栏的按钮，确认进到了目标界面（check 是界面上的模板）。"""
    for attempt in range(2):
        ensure_map(ctx)
        if attempt:
            wake_hud(ctx)
        if not ctx.tap(tpl, timeout=1.5, threshold=0.75, after=2.5):
            ctx.click_at(*xy, after=2.5)        # 认不出图标（比如被红点挡住）就点固定位置
        close_popups(ctx)
        if ctx.find(check, timeout=2, threshold=0.75):
            return True
    return False


def recruit_lacking(ctx):
    """物资数字里有红字 = 有东西不够。返回 (是否不够, 红点数)。"""
    hsv = ctx.cv2.cvtColor(ctx.screen(), ctx.cv2.COLOR_BGR2HSV)
    y0, y1 = RECRUIT_NUM_Y
    red = 0
    for x in RECRUIT_NUM_X:
        cell = hsv[y0:y1, x - 30:x + 30]
        h, sv, v = cell[..., 0], cell[..., 1], cell[..., 2]
        red += int((((h < 8) | (h > 172)) & (sv > 120) & (v > 120)).sum())
    return red > 25, red


def recruit_snapshot(ctx):
    img = ctx.screen()
    return ctx.cv2.cvtColor(img[460:540, 30:385], ctx.cv2.COLOR_BGR2GRAY).astype("float32")


def h_recruit(ctx, cfg):
    if not open_tab(ctx, "alliance_tab.png", ALLIANCE_TAB, "alli_city_entry.png"):
        ctx.log(f"没能打开联盟界面，截图 {ctx.save_debug('alliance_open')}", "warn")
        ensure_map(ctx)
        return
    if not ctx.tap("alli_city_entry.png", timeout=1, threshold=0.75, after=2.5):
        ctx.click_at(*ALLI_CITY_ENTRY, after=2.5)
    if not ctx.find("alli_cities_title.png", timeout=2, threshold=0.75):
        ctx.log(f"没能打开联盟城市列表，截图 {ctx.save_debug('alliance_cities')}", "warn")
        ensure_map(ctx)
        return
    ctx.click_at(*ALLI_FIRST_CITY, after=2.5)
    if not ctx.find("recruit_btn.png", timeout=2, threshold=0.75):
        ctx.log(f"第一个城市里没找到「募兵」按钮，截图 {ctx.save_debug('alliance_city')}", "warn")
        ensure_map(ctx)
        return
    n, reason = 0, ""
    for _ in range(int(cfg.get("max_times", 10) or 10)):
        lacking, _red = recruit_lacking(ctx)
        if lacking:
            reason = "有物资不够了"
            break
        before = recruit_snapshot(ctx)
        ctx.click_at(*RECRUIT_BTN, after=2.0)
        # 不能用 close_popups：它会把城市面板右上角的 X 当弹窗关掉
        if ctx.find("reward_close.png", timeout=0.5):
            ctx.click_at(*REWARD_BLANK, after=1.5)
        if not ctx.find("recruit_btn.png", timeout=2, threshold=0.75):
            reason = "募兵后面板不见了"
            ctx.save_debug("recruit_after")
            break
        diff = float(ctx.np.abs(recruit_snapshot(ctx) - before).mean())
        if diff < 3:
            reason = "点了「募兵」没反应（可能物资不够或次数用完）"
            ctx.save_debug("recruit_noop")
            break
        n += 1
    else:
        reason = "到了设定的次数上限"
    ctx.log(f"联盟城市募兵：募了 {n} 次（{reason}）" if n else f"联盟城市募兵：这次没募（{reason}）")
    ensure_map(ctx)


def h_idle_reward(ctx, cfg):
    if not open_tab(ctx, "stage_tab.png", STAGE_TAB, "stage_fight.png"):
        ctx.log(f"没能打开闯关界面，截图 {ctx.save_debug('stage_open')}", "warn")
        ensure_map(ctx)
        return
    ctx.click_at(*IDLE_BOX, after=2.5)
    if not ctx.find("idle_reward_title.png", timeout=2, threshold=0.75):
        ctx.log(f"没能打开挂机奖励面板，截图 {ctx.save_debug('idle_reward')}", "warn")
        ensure_map(ctx)
        return
    if not ctx.tap("idle_claim.png", timeout=1.5, threshold=0.75, after=2.5):
        ctx.log(f"挂机奖励面板里没找到「领取奖励」，截图 {ctx.save_debug('idle_claim')}", "warn")
        ctx.click_at(*IDLE_CLOSE, after=1.5)
        ensure_map(ctx)
        return
    # 弹「恭喜获得」= 领到了，点空白处关掉；面板还在说明刚领过、暂时没有可领的
    if ctx.find("reward_close.png", timeout=1.5):
        ctx.click_at(*REWARD_BLANK, after=1.5)
        ctx.log("闯关挂机收益：已领取")
    elif ctx.find("idle_reward_title.png", timeout=0.5, threshold=0.75):
        ctx.log("闯关挂机收益：暂时没有可领的")
        ctx.click_at(*IDLE_CLOSE, after=1.5)
    else:
        ctx.log(f"闯关挂机收益：点了领取，但没认出结果，截图 {ctx.save_debug('idle_after')}", "warn")
    close_popups(ctx)
    ensure_map(ctx)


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
    "port": h_port,
    "recruit": h_recruit,
    "idle_reward": h_idle_reward,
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
