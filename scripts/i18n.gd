class_name I18n
extends RefCounted

# Centralized Bilingual (English / Simplified Chinese) Localization SSOT
# Auto-detects OS locale on first launch and supports instant live toggling via [中/EN] or [L].

const CFG_PATH: String = "user://settings.cfg"

static var lang: String = "en" # "en" or "zh"
static var _initialized: bool = false

static func init_locale(force_lang: String = "") -> void:
	if force_lang == "zh" or force_lang == "en":
		lang = force_lang
		_initialized = true
		return
	if _initialized:
		return
	_initialized = true
	var cfg := ConfigFile.new()
	if cfg.load(CFG_PATH) == OK:
		var saved := str(cfg.get_value("ui", "lang", ""))
		if saved == "zh" or saved == "en":
			lang = saved
			return
	var sys_loc: String = OS.get_locale_language().to_lower()
	lang = "zh" if sys_loc.begins_with("zh") else "en"

static func is_zh() -> bool:
	return lang == "zh"

static func set_lang(new_lang: String) -> void:
	lang = "zh" if new_lang == "zh" else "en"
	_initialized = true
	var cfg := ConfigFile.new()
	cfg.load(CFG_PATH)
	cfg.set_value("ui", "lang", lang)
	cfg.save(CFG_PATH)

static func toggle_lang() -> String:
	set_lang("en" if lang == "zh" else "zh")
	return lang

static func t(key: String) -> String:
	if lang == "zh" and ZH.has(key):
		return str(ZH[key])
	if EN.has(key):
		return str(EN[key])
	return key

static func diff_name(diff_en: String) -> String:
	if lang != "zh":
		return diff_en
	match diff_en:
		"EASY": return "简单"
		"NORMAL": return "普通"
		"ARCADE": return "街机"
	return diff_en

static func fighter_name(f: Dictionary) -> String:
	var fid := str(f.get("id", ""))
	if lang == "zh" and ZH_FIGHTERS.has(fid):
		return str(ZH_FIGHTERS[fid]["name"])
	return str(f.get("name", fid))

static func fighter_short(fid: String) -> String:
	if lang == "zh" and ZH_FIGHTERS.has(fid):
		return str(ZH_FIGHTERS[fid]["short"])
	return fid

static func fighter_field(f: Dictionary, field: String) -> String:
	var fid := str(f.get("id", ""))
	if lang == "zh" and ZH_FIGHTERS.has(fid) and ZH_FIGHTERS[fid].has(field):
		return str(ZH_FIGHTERS[fid][field])
	return str(f.get(field, ""))

static func fighter_tip(fid: String) -> String:
	if lang == "zh" and ZH_FIGHTERS.has(fid):
		return str(ZH_FIGHTERS[fid]["tip"])
	match fid:
		"P-38":     return "FAST 0.5S LOCK"
		"P-51":     return "SHIELD CLEARS BULLET"
		"SPITFIRE": return "BURN MISSILE + FLAME"
		"BF-109":   return "AUTO-AIM BOSS KILLER"
		"ZERO":     return "MAX POINT-BLANK DPS!"
		"SHINDEN":  return "MAX CHG + KATANA!"
	return ""

static func stage_field(st: Dictionary, field: String) -> String:
	var sid := str(st.get("id", ""))
	if lang == "zh" and ZH_STAGES.has(sid) and ZH_STAGES[sid].has(field):
		return str(ZH_STAGES[sid][field])
	return str(st.get(field, ""))

const EN: Dictionary = {
	"HD_EDITION": "NEXT-GEN HD",
	"TITLE_SUB": "8 STAGES  |  6 AIRCRAFT  |  4X HD  |  60+ FPS",
	"TAP_TO_START": "TAP TO START",
	"PRESS_START": "PRESS SPACE TO START",
	"GOD_MODE_PREFIX": "[G] GOD MODE:  ",
	"GOD_ON_TAG": "ON  [INVINCIBLE]",
	"GOD_OFF_TAG": "OFF [STANDARD]",
	"DIFF_PREFIX": "[D] DIFFICULTY:  ",
	"BGM_PREFIX": "[M] BGM AUDIO:  ",
	"BGM_MUTE_TAG": "MUTE",
	"BGM_ON_TAG": "ON  [OPL4 STEREO]",
	"LANG_PREFIX": "[L] LANGUAGE:  ",
	"LANG_VAL": "ENGLISH  /  中文",
	"LANG_BTN": "中文/EN",
	"CTRL_MOBILE_1": "DRAG ANYWHERE TO PILOT  |  AUTO-FIRE",
	"CTRL_MOBILE_2": "BOTTOM DECK: CHARGE  |  BOMB  |  PAUSE",
	"CTRL_PC_1": "WASD/ARROWS: MOVE  |  Z/SPACE: FIRE",
	"CTRL_PC_2": "X: BOMB  |  HOLD: CHARGE  |  L: LANG  |  F3: FPS",
	"SELECT_TITLE": "SELECT AIRCRAFT",
	"GOD_ON_SHORT": "GOD ON",
	"GOD_BTN": "[G] GOD",
	"SUB_WEAPON": "SUB WEAPON:",
	"CHARGE_FMT": "CHARGE: %.1fS",
	"BOMB_LBL": "BOMB:",
	"COMBAT_RATING": "COMBAT RATING",
	"STAT_FIRE": "FIRE",
	"STAT_SUB": "SUB ",
	"STAT_CHG": "CHG ",
	"STAT_BOMB": "BOMB",
	"DIFF_SHORT": "DIFF: ",
	"TAP_PICK": "TAP PLANE TO PICK",
	"LAUNCH_MISSION": "LAUNCH MISSION",
	"SEL_PC_1": "LEFT/RIGHT: PICK  |  SPACE: PLAY",
	"SEL_PC_2": "G: GOD  |  M: BGM  |  L: LANG  |  ESC: BACK",
	"GOD_PILL": "GOD MODE",
	"MUTE": "MUTE",
	"COMBO_FMT": "X%d COMBO",
	"RESUME": "RESUME",
	"PAUSE": "PAUSE",
	"BGM_OFF": "BGM OFF",
	"BGM_ON": "BGM ON",
	"SLIDE_FLY": "SLIDE TO FLY",
	"CHARGE": "CHARGE",
	"READY": "READY!",
	"BOMB": "BOMB",
	"INF": "INF",
	"CHG_SHORT": "CHG",
	"PAUSED": "PAUSED",
	"PAUSE_HINT": "TAP OUTSIDE OR PRESS P TO RESUME",
	"PAUSE_MENU_BTN": "SELECT PLANE",
	"BACK_EXIT_HINT": "PRESS BACK AGAIN TO EXIT",
	"STAGE_RESULT": "STAGE RESULT",
	"CLEAR_BONUS": "CLEAR BONUS",
	"SHOOT_DOWN": "SHOOT DOWN",
	"GOLD_MEDAL": "GOLD MEDAL",
	"MAX_COMBO": "MAX COMBO",
	"NO_MISS": "NO MISS!",
	"TOTAL_SCORE": "TOTAL SCORE",
	"CONTINUE_Q": "CONTINUE?",
	"TAP_CONT": "TAP OR PRESS SPACE",
	"SCORE_RESET_WARN": "(SCORE RESETS ON CONTINUE)",
	"MISSION_FMT": "MISSION %d",
	"TARGET_PREFIX": "TARGET: ",
	"GET_READY": "GET READY!",
	"LOOP1_CLEAR": "LOOP 1 CLEAR!",
	"START_LOOP2": "START LOOP 2",
	"SELECT_PLANE": "SELECT PLANE",
	"WARNING": "WARNING!!",
	"BOSS_TRANSFORM": "FINAL FORM!",
	"STAGE_CLEAR": "STAGE CLEAR!",
	"GAME_OVER": "GAME OVER",
	"GAME_OVER_SUB": "PRESS SPACE OR TAP",
	"ALL_CLEAR": "ALL CLEAR!",
	"ALL_CLEAR_1CC": "1CC ACE PILOT!",
	"POP_POWER_UP": "POWER UP!",
	"POP_MAX_POWER": "MAX +4000",
	"POP_BOMB_UP": "BOMB +1",
	"POP_MAX_BOMB": "MAX +10000",
	"POP_1UP": "1UP EXTEND!",
	"POP_SHIELD": "SHIELD!",
	"POP_LOCK": "FORMATION LOCK!",
	"POP_COMBO_10": "ACE X10!",
	"POP_COMBO_20": "SUPREME X20!",
}

const ZH: Dictionary = {
	"HD_EDITION": "次世代高清版",
	"TITLE_SUB": "8大关卡  |  6架战机  |  4倍高清  |  60+帧",
	"TAP_TO_START": "点击开始出击",
	"PRESS_START": "按空格键开始出击",
	"GOD_MODE_PREFIX": "[G] 无敌模式:  ",
	"GOD_ON_TAG": "开启 [无敌]",
	"GOD_OFF_TAG": "关闭 [标准]",
	"DIFF_PREFIX": "[D] 难度选择:  ",
	"BGM_PREFIX": "[M] 背景音乐:  ",
	"BGM_MUTE_TAG": "静音",
	"BGM_ON_TAG": "开启 [立体声]",
	"LANG_PREFIX": "[L] 语言切换:  ",
	"LANG_VAL": "简体中文  /  EN",
	"LANG_BTN": "中/EN",
	"CTRL_MOBILE_1": "任意拖动飞行  |  自动连续开火",
	"CTRL_MOBILE_2": "底部操控台: 蓄力必杀  |  保险  |  暂停",
	"CTRL_PC_1": "方向键/WASD: 移动  |  Z/空格: 射击",
	"CTRL_PC_2": "X: 保险  |  长按: 蓄力  |  L: 中英文  |  F3: 帧率",
	"SELECT_TITLE": "选择出击战机",
	"GOD_ON_SHORT": "无敌开",
	"GOD_BTN": "[G]无敌",
	"SUB_WEAPON": "副武器系统:",
	"CHARGE_FMT": "蓄力时长: %.1f秒",
	"BOMB_LBL": "保险大招:",
	"COMBAT_RATING": "战机综合性能",
	"STAT_FIRE": "主炮",
	"STAT_SUB": "副武",
	"STAT_CHG": "蓄力",
	"STAT_BOMB": "保险",
	"DIFF_SHORT": "难度: ",
	"TAP_PICK": "点选下方战机",
	"LAUNCH_MISSION": "立即出击",
	"SEL_PC_1": "左右切换战机  |  空格确认出击",
	"SEL_PC_2": "G: 无敌  |  M: 音乐  |  L: 中英文  |  ESC: 返回",
	"GOD_PILL": "无敌模式",
	"MUTE": "静音",
	"COMBO_FMT": "%d 连击",
	"RESUME": "继续",
	"PAUSE": "暂停",
	"BGM_OFF": "音乐关",
	"BGM_ON": "音乐开",
	"SLIDE_FLY": "滑动操控战机",
	"CHARGE": "蓄力",
	"READY": "就绪!",
	"BOMB": "保险",
	"INF": "无限",
	"CHG_SHORT": "蓄力",
	"PAUSED": "游戏暂停",
	"PAUSE_HINT": "点击空白处或按 P 键继续",
	"PAUSE_MENU_BTN": "返回选机界面",
	"BACK_EXIT_HINT": "再按一次返回键退出游戏",
	"STAGE_RESULT": "关卡战果结算",
	"CLEAR_BONUS": "通关奖励",
	"SHOOT_DOWN": "击坠率",
	"GOLD_MEDAL": "金条勋章",
	"MAX_COMBO": "最高连击",
	"NO_MISS": "无伤达成!",
	"TOTAL_SCORE": "累计总分",
	"CONTINUE_Q": "是否续关?",
	"TAP_CONT": "点击屏幕或按空格续关",
	"SCORE_RESET_WARN": "(续关将重置当前分数)",
	"MISSION_FMT": "第 %d 关 任务简报",
	"TARGET_PREFIX": "歼灭目标: ",
	"GET_READY": "全员准备出击!",
	"LOOP1_CLEAR": "一周目通关!",
	"START_LOOP2": "挑战二周目",
	"SELECT_PLANE": "重选战机",
	"WARNING": "高能警报!!",
	"BOSS_TRANSFORM": "终极形态展开!",
	"STAGE_CLEAR": "关卡突破!",
	"GAME_OVER": "任务失败",
	"GAME_OVER_SUB": "按空格或点击返回",
	"ALL_CLEAR": "全关制霸!",
	"ALL_CLEAR_1CC": "一币通关王牌!",
	"POP_POWER_UP": "火力升级!",
	"POP_MAX_POWER": "满级 +4000",
	"POP_BOMB_UP": "保险 +1",
	"POP_MAX_BOMB": "满保险 +10000",
	"POP_1UP": "奖励残机!",
	"POP_SHIELD": "偏导护盾!",
	"POP_LOCK": "僚机锁定!",
	"POP_COMBO_10": "王牌 10连击!",
	"POP_COMBO_20": "传说 20连击!",
}

const ZH_FIGHTERS: Dictionary = {
	"P-38": {
		"name": "P-38 闪电截击机",
		"short": "P-38 闪电",
		"nation": "美军",
		"missile_label": "追踪离子导弹",
		"charge_label": "僚机定点锁定",
		"bomb_label": "重型战术核弹",
		"tip": "0.5秒极速蓄力锁定",
	},
	"P-51": {
		"name": "P-51 野马星舰机",
		"short": "P-51 野马",
		"nation": "美军",
		"missile_label": "高速直航火箭",
		"charge_label": "旋转消弹护盾",
		"bomb_label": "B-29 地毯轰炸",
		"tip": "旋转护盾强力清弹",
	},
	"SPITFIRE": {
		"name": "喷火 MK-IX 战机",
		"short": "喷火战机",
		"nation": "英军",
		"missile_label": "热能燃烧导弹",
		"charge_label": "分叉离子齐射",
		"bomb_label": "烈焰光刃斩击",
		"tip": "高伤燃烧弹+烈焰刃",
	},
	"BF-109": {
		"name": "BF-109 猎鹰战机",
		"short": "BF-109",
		"nation": "德军",
		"missile_label": "自动索敌激光",
		"charge_label": "轨道聚焦炮击",
		"bomb_label": "斯图卡编队突袭",
		"tip": "自动瞄准 Boss 克星",
	},
	"ZERO": {
		"name": "A6M5 零式改",
		"short": "零式战机",
		"nation": "日军",
		"missile_label": "近距高爆航弹",
		"charge_label": "贴脸爆破齐射",
		"bomb_label": "雷电特攻冲击",
		"tip": "贴脸近战极致输出!",
	},
	"SHINDEN": {
		"name": "J7W1 震电超战机",
		"short": "震电战机",
		"nation": "日军",
		"missile_label": "重型等离子火箭",
		"charge_label": "超能光束齐射",
		"bomb_label": "新月光刃斩",
		"tip": "满级蓄力+居合光刃!",
	},
}

const ZH_STAGES: Dictionary = {
	"1-1": {"title": "云海港湾", "target_name": "BVUM1 巨型飞艇", "target_desc": "超重型空中战舰", "boss_name": "BVUM1 空中母舰", "boss_form2_name": "翼装天穹机甲"},
	"1-2": {"title": "极地冰海", "target_name": "破冰超级航母", "target_desc": "极地重装海上要塞", "boss_name": "极地破冰航母", "boss_form2_name": "舰桥步行机甲"},
	"1-3": {"title": "钢铁铁路", "target_name": "重装甲列车", "target_desc": "铁道重炮突击快车", "boss_name": "装甲铁道巨炮", "boss_form2_name": "黄金蜘蛛机甲"},
	"1-4": {"title": "废墟与赤漠", "target_name": "陆地巡洋舰", "target_desc": "双履带重型陆战舰", "boss_name": "重装陆地巡洋舰", "boss_form2_name": "重火力陆战机甲"},
	"1-5": {"title": "沙漠空港", "target_name": "沙漠堡垒母舰", "target_desc": "沙漠空军基地司令舰", "boss_name": "沙漠要塞巨舰", "boss_form2_name": "沙暴双联机甲"},
	"1-6": {"title": "峡谷巨坝", "target_name": "水电要塞母舰", "target_desc": "峡谷大坝重装旗舰", "boss_name": "大坝要塞母舰", "boss_form2_name": "水坝重装机甲"},
	"1-7": {"title": "地下核心峡谷", "target_name": "地下熔炉核心", "target_desc": "绝密地下能源中枢", "boss_name": "地底熔炉中枢", "boss_form2_name": "等离子反应机甲"},
	"1-8": {"title": "轨道星海终战", "target_name": "C.A.N.Y. 终极核心", "target_desc": "外星轨道母舰核心", "boss_name": "轨道母舰终极核", "boss_form2_name": "星际核心觉醒态"},
}
