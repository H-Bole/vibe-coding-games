"""Browse tags derived only from archived descriptions and model credits."""

import re


GENRES = ("益智解谜", "模拟经营", "动作冒险", "休闲街机", "体育竞速", "卡牌策略", "射击生存", "音乐节奏", "其他")

# Specific mechanics take precedence over broad cues like 探索 or 按住.
_RULES = {
    "音乐节奏": r"音乐节奏|节拍|回应拍|按节奏|节奏跳跃|跟节奏|音游|rhythm",
    "体育竞速": (
        r"守门|补射|足球|踢球|篮球|排球|羽毛球|乒乓|台球|球手|高尔夫|棒球|飞镖|轻体育|摔跤|网球|滑雪|雪道|雪山中滑行|单板|跳台|转体"
        r"|竞速|赛车|拉力赛|拉力车|计时赛|赛道|卡丁车|漂移|氮气|特技驾驶|football|golf|darts|racing"
    ),
    "卡牌策略": (
        r"卡牌|卡组|组牌|翻三张|单花色|纸牌|扑克|副牌|张卡|卡片在|抽卡|棋子|棋盘游戏|对弈|战棋|连棋|五子|落子|象棋|麻将|桌游|掷骰|面骰"
        r"|回合制|回合潜行|每回合|战略|塔防|炮塔|布塔|造塔|防御塔|箭塔|守塔|守城|部署|派兵|攻城|自动作战|战术动作|占领|相克|tactics|turn based"
    ),
    "射击生存": r"射击(?!靶)|射手|射杀|枪战|丧尸|生存|撑过(?: \d+ 秒|.{1,3}夜晚)|求生|敌群|武器|瞄准、蓄力锁定|觅食|狙击|survival|shooter",
    "益智解谜": (
        r"解谜|谜题|益智|推理|寻物|密室|扫雷|数独|猜词|成语|单词|拼词|字母|知识题|选择题|算术(?!门)|加减题|逻辑|找不同|找.{0,5}处不同"
        r"|拼图|滑块|消除|消行|三消|合成|配对|拼接|拼回|色块|魔方|推箱|缺色|迷宫|旋转房间|旋转盒|开关|互换|分袋|归类|走满|连锁反应"
        r"|指定轮廓|同色瓶|四维空间|机关|水池|走格|解读|翻转|清单物品|填色|解锁插槽|对称|拼成|抵达出口|接线|切成|叠叠乐|影子|投影"
        r"|线索|嫌疑人|记住|有限的斜坡|承重|整行或整列|环形地图|路线规划|规划拜访|改变流向|控制板|指令|压力板|名册|间接操纵"
        r"|puzzle|sudoku|sokoban|wordle|nonogram|2048"
    ),
    "模拟经营": (
        r"经营|模拟|农场|种田|农牧|种植|耕种|烹饪|厨房|做工具|钓鱼|抛竿|卖鱼|陶艺|工坊|孵化|放置养成|收租|生产线|自动产|自动化|自动生产|运输|铺路|修路|建城|住宅|沙盒"
        r"|口粮|房贷|贷款|接单|订单|接客|接送|小巴|出租车|渡轮|游艇|月球车|驾驶|驾船|骑行|交通|隔离墩|采鲍鱼|产业|果园|牧场|生意|养殖|还贷|tycoon"
        r"|矿道|下矿|锅炉|补货|采购|雇|路口|火候|烤肉|手作|摊位|割草|投票决定|家务|低买高卖|采蜜|图鉴|家具|热气球|摄影|点火|清扫|航天"
        r"|核对旅客|取货|六角星球|天气|送货|果子|摩托送|工作|拓画"
    ),
    "动作冒险": (
        r"冒险|探索|探险|闯关|动作|首领战|剧情|叙事|格斗|武侠|潜行|地下城|地牢|调查|居民|故事|下潜|攀爬|攀登|平台跳跃|横版|跑跳|滑翔|浮岛|营救"
        r"|逃离|寻找|传送门|躲过|海怪|飞行|步行|潜入|回家路|钩住|荡绳|rpg"
    ),
    "休闲街机": (
        r"街机|跑酷|单键|弹珠|弹球|弹射|弹跳|弹起|躲避|避障|障碍|得分|连击|抢|金币|空格|拖动|拖拽|蓄力|反弹|闪避|叠[楼塔高]|下落|躲开|击碎|收集"
        r"|点按|闯|跳跃|旋转|吃掉|按住|吞|点击|贪吃蛇|滚动|拖进|换道|接住|点灯|派对|冲刺|套圈|划线|俯冲|触发|连锁|滑过|纸飞机|微游戏|光束|盲盒"
        r"|走位|准确率|地界|弹进|轨道|躲藏|吸附|加速|jump|breakout|pinball|stack"
    ),
}


def genre(game: dict) -> str:
    # A play log or a comparison later in the description may mention unrelated genres.
    text = f"{game['name']} {game.get('summary', '')[:42].split('。 ')[0]}"
    for label, pattern in _RULES.items():
        if re.search(pattern, text, re.I):
            return label
    return "其他"


_MODEL = re.compile(r"(GPT|Opus|Sonnet|Haiku|Fable|Claude)[\s‐‑–—-]*(\d+(?:\.\d+)?)", re.I)


def _credits(game: dict) -> list[str]:
    # Some earlier reports kept the model credit in the summary.
    text = game.get("model") or game.get("summary", "")
    labels = []
    for match in _MODEL.finditer(text):
        if re.match(r"(?:\s*(?:Astra|Sol|Luna))?\s*(?:仅绘|制作展示页面媒体|仅制图|只做美术)", text[match.end():]):
            continue
        name, version = match.groups()
        labels.append(f"GPT-{version}" if name.upper() == "GPT" else f"{name.title()} {version}")
    return list(dict.fromkeys(labels))


def model_family(game: dict) -> str:
    families = {"GPT" if name.startswith("GPT-") else "Claude" for name in _credits(game)}
    if len(families) > 1:
        return "混合"
    return next(iter(families), "其他")


def model_label(game: dict) -> str:
    labels = _credits(game)
    if not labels:
        return "未标注"
    if len(labels) == 1:
        return labels[0]
    if model_family(game) == "混合":
        return "Claude + GPT"
    return labels[1 if "早期" in game.get("model", "")[:4] else 0] + " 等"
