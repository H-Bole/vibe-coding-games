"""Static arcade catalogue and the complete, sanitised daily archive."""

import json
from pathlib import Path
from archive import public_url
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from html import escape
from urllib.parse import urlsplit

from catalog import GENRES, genre, model_family, model_label


SITE_NAME = "Vibe Arcade · Vibe Coding 游戏合集"
GROUPS = {"A": "开源游戏", "B": "在线精选", "early": "早期收藏"}
ICONS = {
    "pad": "M8 6h8q4 0 5 6l1 5q0 5-5 1l-2-2H9l-2 2q-5 4-5-1l1-5q1-6 5-6ZM6 11h4M8 9v4m7-1h.1m2.5-2h.1",
    "news": "M5 4h16v14q0 2-2 2H4q-2 0-2-2V8h3m0-4v14q0 2-1 2M9 8h4v4H9zm7 0h2m-2 4h2m-9 4h9",
    "heart": "M12 21 3.5 12.4C-1 6.7 6.3 0 12 6.6 17.7 0 25 6.7 20.5 12.4Z",
    "search": "M17 10.5a6.8 6.8 0 1 0-13.6 0 6.8 6.8 0 0 0 13.6 0M16 16l5 5",
    "moon": "M21 13A9 9 0 0 1 11 3 9.1 9.1 0 1 0 21 13Z",
    "sun": "M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4",
    "arrow": "M5 19 19 5M6 5h13v13",
    "dice": "M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM7 7h.4M16.7 7h.4m-5.3 5h.4M7 17h.4m9.3 0h.4",
    "code": "m7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16",
    "globe": "M22 12a10 10 0 1 0-20 0 10 10 0 0 0 20 0ZM2 12h20M12 2q-9 10 0 20 9-10 0-20Z",
    "box": "M3 4h18v5H3zm2 5v11h14V9m-9 4h4",
    "grid": "M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z",
    "list": "M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5",
    "down": "m6 9 6 6 6-6",
    "close": "m5 5 14 14M5 19 19 5",
    "play": "M6 4v16l14-8Z",
    "back": "M20 12H4m7-7-7 7 7 7",
    "up": "M12 20V4m-7 7 7-7 7 7",
    "sort": "M4 6h16M4 12h11M4 18h6",
}


def icon(name):
    return f'<svg class="icon i-{name}" aria-hidden="true" viewBox="0 0 24 24"><use href="#i-{name}"/></svg>'


def link(url, label, cls=""):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return ""
    return f'<a class="{cls}" href="{escape(url)}" target="_blank" rel="noopener noreferrer">{label}</a>'


def page(title, description, root, active, body):
    home = ' aria-current="page"' if active == "home" else ""
    daily = ' aria-current="page"' if active != "home" else ""
    symbols = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24"><path d="{v}"/></symbol>' for k, v in ICONS.items())
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#fffbee">
<title>{escape(title)}</title>
<link rel="icon" href="{root}assets/icon.svg">
<link rel="stylesheet" href="{root}assets/style.css?v=2">
<script src="{root}assets/search.js?v=2" defer></script>
</head>
<body class="{active}" id="top">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{symbols}</svg>
<a class="skip" href="#main-content">跳到主要内容</a>
<header class="masthead">
  <div class="shell topbar">
    <a class="brand" href="{root}index.html"><img width="46" height="36" src="{root}assets/icon.svg" alt="">Vibe Arcade</a>
    <nav aria-label="主导航">
      <a id="hall" href="{root}index.html"{home}>{icon("pad")}游戏大厅</a>
      <a href="{root}daily/index.html"{daily}>{icon("news")}日报归档</a>
      <a id="saved" href="{root}index.html#favorites" data-js>{icon("heart")}我的收藏<span id="saved-count"></span></a>
      <details class="sites">
        <summary>{icon("globe")}更多游戏站{icon("down")}</summary>
        <div>
          {link("https://agentplugins.pro/ai-games/claude-opus-5-6/", "Awesome Claude Opus 5.6 " + icon("arrow"))}
          {link("https://agentplugins.pro/ai-games/gpt-6-3-astra/", "Awesome GPT-6.3 Astra " + icon("arrow"))}
          {link("https://vibefin.github.io/awesome-opus-5.5-games/", "Awesome Opus 5.5 Games " + icon("arrow"))}
          {link("https://momozi1996.github.io/ai-games/", "GPT-6.3 Astra 中文游戏厅 " + icon("arrow"))}
        </div>
      </details>
    </nav>
    <div class="tools" data-js>
      <label class="search">{icon("search")}<input id="game-search" type="search" aria-label="搜索游戏、玩法或模型" placeholder="搜索游戏、玩法、模型" autocomplete="off"><kbd>/</kbd></label>
      <button id="theme" aria-label="切换深色模式" title="切换主题">{icon("moon")}{icon("sun")}</button>
    </div>
  </div>
</header>
<main class="shell" id="main-content">{body}</main>
<footer class="shell bottom"><span>Vibe Arcade　/　Vibe Coding 游戏合集</span><a href="#top">回到顶部 {icon("up")}</a></footer>
<p role="status" id="toast" hidden></p>
</body>
</html>
'''


COVERS = json.loads((Path(__file__).resolve().parents[1] / "site/covers.json").read_text(encoding="utf8"))


def cover(game, lazy=True):
    url = public_url(game.get("cover") or COVERS.get(game["play"]))
    loading = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    if not url:
        return ""
    return f'<img src="{escape(url)}" alt="" {loading} decoding="async" referrerpolicy="no-referrer">'


def spotlight(games):
    featured = [g for g in games if g["play"] and cover(g)][:3]
    if not featured:
        return ""
    panels, dots = [], []
    for i, game in enumerate(featured):
        day = game["date"]
        issue = f'<a class="issue" href="daily/{day}/index.html">当期日报 {icon("arrow")}</a>' if day else ""
        summary = game["summary"].split("未实玩")[0].split("实玩")[0].strip()
        panels.append(f'''<article class="slide" {"" if not i else "hidden"}>
          <div class="scene">{cover(game, bool(i))}</div>
          <div class="pitch"><div class="eyebrow"><b>★</b> 精选游戏 <i></i> {escape(day.replace("-", "."))}</div>
          <h2>{escape(game["name"])}</h2>
          <p>{escape(summary)}</p>
          <div class="hero-actions">{link(game["play"], icon("play") + "立即试玩", "btn yellow")}{issue}</div></div>
        </article>''')
        dots.append(f'<button aria-label="精选游戏 {i+1}" aria-pressed="{str(not i).lower()}"></button>')
    return f'''<section class="hero" aria-label="精选游戏">
      {"".join(panels)}
      <div class="slide-controls" data-js><button aria-label="上一款">{icon("back")}</button>
      <div class="dots">{"".join(dots)}</div><button aria-label="下一款">{icon("back")}</button></div>
    </section>'''


def game_card(game, dates):
    name, group, day = (escape(game[k]) for k in ("name", "group", "date"))
    key = sha256((game["play"] or game["repository"] or name).encode()).hexdigest()[:16]
    category = genre(game)
    model, license_name = escape(game["model"]), escape(game["license"])
    summary = escape(game["summary"])
    play = link(game["play"], icon("play") + "试玩", "play")
    repository = link(game["repository"], icon("code") + "源码", "repo")
    report = f'<a href="daily/{day}/index.html">查看当期日报 {icon("arrow")}</a>' if day in dates else ""
    photo = public_url(game.get("cover") or COVERS.get(game["play"]))
    evidence = [
        ("收录日期", day or "早期收藏，日期未记录"),
        ("开发模型", link(game["model_url"], model) or model),
        ("代码许可", link(game["license_url"], license_name) or license_name),
        ("手机支持", escape(game["mobile"])),
        ("图片来源", link(photo, "查看原图 " + icon("arrow"))),
    ]
    if group == "B":
        evidence.append(("源码核对", "截至收录时未找到公开源码"))
    if not play:
        evidence.append(("试玩入口", "早期档案未记录试玩地址"))
    rows = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in evidence if value)
    return f'''<article class="game" data-key="{key}" data-group="{group}" data-genre="{category}" data-family="{model_family(game)}" data-aliases="{escape(" ".join(game["aliases"]))}">
  <div class="cover"><strong aria-hidden="true">{name}</strong>{cover(game)}
    <span class="badge">{("开源" if group == "A" else "在线" if group == "B" else "早期")}</span>
    <button data-js class="save" aria-label="收藏 {name}" aria-pressed="false">{icon("heart")}</button>
  </div>
  <div class="info">
    <h3>{name}</h3>
    <p class="description">{summary}</p>
    <div class="meta"><span>{category}</span><span>{model_label(game)}</span></div>
    <details><summary>详情与依据</summary><dl>{rows}</dl>{report}</details>
    <div class="actions">{repository}{play}</div>
  </div>
</article>'''


def dropdown(id_, label, options):
    choices = "".join(f'<option value="{value}">{title}</option>' for value, title in options)
    return f'<label class="dropdown"><select id="{id_}" aria-label="{label}">{choices}</select>{icon("down")}</label>'


def home(games, reports):
    dates = {r["date"] for r in reports}
    counts = Counter(g["group"] for g in games)
    buttons = []
    for (group, title), glyph in zip({"all": "全部游戏", **GROUPS}.items(), ("grid", "code", "globe", "box")):
        count = len(games) if group == "all" else counts[group]
        buttons.append(f'<button data-group="{group}" aria-pressed="{str(group=="all").lower()}">{icon(glyph)}{title}<span>{count}</span></button>')
    cards = "\n".join(game_card(game, dates) for game in games)
    types = dropdown("genre", "玩法类型", [("", "全部类型")] + [(g, g) for g in GENRES])
    models = dropdown("model", "开发模型", [("", "全部模型")] + [(m, m) for m in ("GPT", "Claude", "混合", "其他")])
    order = dropdown("order", "排序", [("new", "最新收录"), ("old", "最早收录"), ("name", "名称 A-Z")])
    body = f'''
<h1 class="sr" id="home-title">Vibe Coding 游戏合集</h1>
{spotlight(games)}
<section id="directory" aria-labelledby="directory-title">
  <div class="library-heading"><h2 id="directory-title">{icon("pad")}游戏库 <span>{len(games)}</span></h2><div class="quick" data-js><label><input type="checkbox" id="pictured">仅看有图</label><button class="random">{icon("dice")}随机来一款</button></div></div>
  <div class="toolbar" data-js>
    <div class="filters" role="group" aria-label="按收录分组筛选">{"".join(buttons)}</div>
    <div class="options">{types}{models}{order}
      <div class="views"><button aria-label="网格视图" aria-pressed="true" data-view="grid">{icon("grid")}</button><button aria-label="列表视图" aria-pressed="false" data-view="list">{icon("list")}</button></div>
    </div>
  </div>
  <div class="result" hidden><span id="result-count" aria-live="polite"></span><button id="reset">重置筛选</button></div>
  <div class="games">{cards}</div>
  <p id="empty" hidden></p>
  <button id="more" class="btn" hidden></button>
  <p class="note-line">封面来自游戏作者或发布平台，缺图时显示游戏名。类型按游戏简介归类。在线精选指收录时未找到公开源码的作品。模型与许可见游戏详情。</p>
</section>
<dialog aria-labelledby="dialog-title"><button id="close" aria-label="关闭">{icon("close")}</button><div id="detail"></div><button class="random" id="reroll">{icon("dice")}再来一款</button></dialog>'''
    return page(SITE_NAME, "按玩法、模型和源码筛选 Vibe Coding 游戏，在线试玩，浏览每日游戏精选。", "", "home", body)


def archive(reports):
    months = defaultdict(list)
    for r in reports:
        months[r["date"][:7]].append(r)
    sections = []
    for month, items in months.items():
        year, number = month.split("-")
        cards = []
        for r in items:
            day = r["date"]
            dt = date.fromisoformat(day)
            weekday = "一二三四五六日"[dt.weekday()]
            cards.append(f'''<li><a href="{day}/index.html">
              <time datetime="{day}"><strong>{dt.day:02}</strong>周{weekday}</time>
              <span>开源 {r["a"]} 款 · 在线 {r["b"]} 款</span>{icon("arrow")}
            </a></li>''')
        sections.append(f'''<section class="month" id="m{month}">
          <h2>{year} 年 {int(number)} 月 <small>{len(items)} 期</small></h2>
          <ul>{"".join(cards)}</ul></section>''')
    links = "".join(f'<a href="#m{m}">{m}</a>' for m in months)
    body = f'''
    <header class="banner"><span>VIBE ARCADE　/　DAILY</span>
      <h1>日报归档</h1><p>已更新 {len(reports)} 期，按日期回看游戏精选和试玩记录。</p>
    </header>
    <nav class="months" aria-label="月份跳转">{links}</nav>
    {"".join(sections)}'''
    return page(f"日报归档 · {SITE_NAME}", "按月浏览 Vibe Coding 游戏精选日报。", "../", "archive", body)


def daily_report(report, reports, picks):
    day = report["date"]
    index = reports.index(report)
    previous = f'<a href="../{reports[index+1]["date"]}/index.html">{icon("back")} 上一期</a>' if index+1 < len(reports) else '<span></span>'
    following = f'<a href="../{reports[index-1]["date"]}/index.html">下一期 {icon("back")}</a>' if index else '<span></span>'
    content = report["content"]
    # Keep the captured prose and tables intact. Illustrate only the standalone pick cards.
    for g in picks:
        href = f'<a href="{escape(g["play"])}"'
        if not g["play"] or not cover(g) or href not in content:
            continue
        start = content.index(href)
        article = content.rfind("<article>", 0, start)
        if article >= 0 and start - article < 80 and "</" not in content[article:start]:
            at = article + len("<article>")
            content = content[:at] + cover(g) + content[at:]
    pager = f'<nav class="pager" aria-label="切换日报">{previous}<a href="../index.html">{icon("news")}全部日期</a>{following}</nav>'
    body = f'''
    <header class="banner"><span>VOL. {len(reports)-index:03}　/　<time datetime="{day}">{day}</time></span>
      <h1>游戏精选日报</h1><p>A 组 · 开源 {report["a"]} 款　 /　 B 组 · 未找到源码 {report["b"]} 款</p>
    </header>
    {pager}
    <article class="report-content" aria-label="日报正文">{content}</article>
    {pager}'''
    title = f"{day} 游戏精选日报"
    return page(f"{title} · {SITE_NAME}", title, "../../", "report", body)


def render_site(games, reports):
    games = sorted(games, key=lambda game: game.get("date", ""), reverse=True)
    reports = sorted(reports, key=lambda report: report["date"], reverse=True)
    pages = {"index.html": home(games, reports), "daily/index.html": archive(reports)}
    dated = defaultdict(list)
    for g in games:
        dated[g["date"]].append(g)
    for report in reports:
        pages[f"daily/{report['date']}/index.html"] = daily_report(report, reports, dated[report["date"]])
    return pages
