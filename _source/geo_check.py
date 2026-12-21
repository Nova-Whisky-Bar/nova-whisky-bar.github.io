#!/usr/bin/env python3
"""Nova Whisky Bar 官網 GEO 健檢

檢查產生好的網站，讓 AI 與搜尋引擎看到的店家資訊前後一致、結構化資料正確。

用法：
  python3 _source/geo_check.py site     檢查 build.py 剛產生的 site/
  python3 _source/geo_check.py .        檢查 repository 根目錄（目前的正式網站內容）

有「錯誤」時結束代碼為 1，build.py 會因此停下來，不要推送。
「提醒」不會擋下，但建議看一下。

店家資料直接從 build.py 讀，資訊有變動時只要改 build.py。
健檢會確認四語頁面、結構化資料、llms.txt 彼此一致。
"""
import datetime
import html
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

BASE = "https://nova-whisky-bar.github.io/"

# ---------------------------------------------------------------
# 標準答案：直接讀 build.py，店家資訊只要改 build.py 一個地方
# （電話、社群、驗證碼讀常數；地址與營業時間讀 bar_schema()）
# ---------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True   # 每次都重新讀 build.py，不用快取
import build as _b

_zh, _en = _b.bar_schema("zh"), _b.bar_schema("en")
STORE = {
    "name": _zh["name"],
    "name_zh": "新星威士忌酒館",
    "old_names": ["高雄高地人小酒館", "Highlander Inn Takao"],
    "tel": _b.TEL,
    "street_zh": _zh["address"]["streetAddress"],
    "street_en": _en["address"]["streetAddress"],
    "postal": _zh["address"]["postalCode"],
    "hours": {},   # 星期 → (開, 關)；不在這裡的就是公休
    "socials": [u for _, u in _b.socials()],
    "gsc": _b.GSC_VERIFY,
}
for _spec in _zh["openingHoursSpecification"]:
    _days = _spec["dayOfWeek"] if isinstance(_spec["dayOfWeek"], list) else [_spec["dayOfWeek"]]
    for _d in _days:
        STORE["hours"][_d] = (_spec["opens"], _spec["closes"])
_floorless = re.sub(r"\d+樓$", "", STORE["street_zh"])
STORE["addr_zh"] = _zh["address"]["addressRegion"] + _zh["address"]["addressLocality"] + _floorless
STORE["addr_en"] = f'{STORE["street_en"]}, {_en["address"]["addressLocality"]}, {_en["address"]["addressRegion"]}'

_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_CLOSED = {   # 公休日在各語頁面上的寫法
    "zh": lambda i: "週" + "一二三四五六日"[i] + "公休",
    "en": lambda i: "Closed " + ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][i],
    "ja": lambda i: "月火水木金土日"[i] + "曜定休",
    "ko": lambda i: "월화수목금토일"[i] + "요일 휴무",
}
_times = sorted({f"{o}–{c}" for o, c in STORE["hours"].values()})
_tel_tail = STORE["tel"].split("-")[-2:]   # ["330", "8050"]
# 各語首頁「來店資訊」裡一定要看得到的字（全部由上面的資料推算）
HOME_MUST = {}
for _lg in ("zh", "en", "ja", "ko"):
    _must = [_CLOSED[_lg](i) for i, d in enumerate(_WEEK) if d not in STORE["hours"]] + _times
    _must.append(("-" if _lg == "zh" else " ").join(_tel_tail))
    _must.append({"zh": STORE["addr_zh"], "ja": _floorless.replace("號", "号")}.get(_lg, STORE["addr_en"]))
    HOME_MUST[_lg] = _must
HOME_PATH = {"zh": "", "en": "en/", "ja": "ja/", "ko": "ko/"}
HTML_LANG = {"zh": "zh-TW", "en": "en", "ja": "ja", "ko": "ko"}
# 舊的錯誤寫法：週二公休前的營業時間、未填標記
BAD_TEXT = [
    (r"Sun\s*[–-]\s*Fri", "舊營業時間寫法 Sun–Fri（現在週二公休）"),
    (r"週日至週五", "舊營業時間寫法 週日至週五（現在週二公休）"),
    (r"(?<![曜水木火月土])日曜?日?\s*[〜~～-]\s*金", "舊營業時間寫法 日〜金（現在週二公休）"),
    (r"(?<![가-힣])일(?:요일)?\s*[–~-]\s*금", "舊營業時間寫法 일–금（現在週二公休）"),
    (r"【待填|TO FILL|要記入】|기입 필요|尚未提供", "頁面上還有未填標記"),
]
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Bingbot", "Googlebot"]


# ---------------------------------------------------------------
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None; self.title = ""; self.meta = {}; self.links = []; self.ids = set()
        self.ld = []; self.text = []; self._in = None; self._buf = ""
    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a: self.ids.add(a["id"])
        if tag == "html": self.lang = a.get("lang")
        elif tag == "title": self._in = "title"
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k: self.meta[k] = a.get("content", "")
        elif tag == "link": self.links.append(a)
        elif tag == "script" and a.get("type") == "application/ld+json": self._in = "ld"; self._buf = ""
        elif tag in ("script", "style"): self._in = "skip"
    def handle_endtag(self, tag):
        if tag == "title" and self._in == "title": self._in = None
        elif tag == "script" and self._in == "ld": self.ld.append(self._buf); self._in = None
        elif tag in ("script", "style") and self._in == "skip": self._in = None
    def handle_data(self, d):
        if self._in == "title": self.title += d
        elif self._in == "ld": self._buf += d
        elif self._in is None: self.text.append(d)


class Report:
    def __init__(self): self.err = []; self.warn = []; self.ok = 0
    def e(self, where, msg): self.err.append((where, msg))
    def w(self, where, msg): self.warn.append((where, msg))


def url_to_file(root, url):
    if not url.startswith(BASE): return None
    p = url[len(BASE):].split("#")[0].split("?")[0]
    if p == "" or p.endswith("/"): p += "index.html"
    return os.path.join(root, p)


def file_to_url(root, path):
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    if rel.endswith("index.html"): rel = rel[: -len("index.html")]
    return BASE + rel


def walk_graph(obj):
    if isinstance(obj, dict):
        if "@graph" in obj:
            for x in obj["@graph"]: yield from walk_graph(x)
        else:
            yield obj
    elif isinstance(obj, list):
        for x in obj: yield from walk_graph(x)


def taipei_today():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date()


# ---------------------------------------------------------------
def check(root):
    R = Report()
    today = taipei_today()
    pages = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("_source", "assets", "site", "preview")]
        for f in fn:
            if f.endswith(".html"):
                p = os.path.join(dp, f); pg = Page()
                pg.feed(open(p, encoding="utf-8").read()); pages[p] = pg
    if not pages:
        R.e(root, "找不到任何 HTML 頁面"); return R

    titles = {}
    for path, pg in sorted(pages.items()):
        rel = os.path.relpath(path, root)
        url = file_to_url(root, path)
        is_404 = rel == "404.html"
        noindex = "noindex" in pg.meta.get("robots", "")
        text = html.unescape(" ".join(pg.text))

        # 1. 舊資訊、未填標記（所有頁面，含不收錄的頁面）
        for pat, msg in BAD_TEXT:
            if "_template" in rel and "待填" in pat: continue
            m = re.search(pat, text)
            if m: R.e(rel, f"{msg}：「{m.group(0)}」")
        check_stray_hours(R, rel, text)
        if is_404 or noindex:
            continue

        # 2. 基本標籤
        lang_dir = rel.split(os.sep)[0] if rel.split(os.sep)[0] in ("en", "ja", "ko") else "zh"
        if pg.lang != HTML_LANG[lang_dir]:
            R.e(rel, f"<html lang> 是 {pg.lang}，應為 {HTML_LANG[lang_dir]}")
        if not pg.title.strip(): R.e(rel, "沒有 <title>")
        else: titles.setdefault(pg.title.strip(), []).append(rel)
        desc = pg.meta.get("description", "")
        if not desc: R.e(rel, "沒有 meta description")
        elif len(desc) < 25: R.w(rel, f"meta description 太短（{len(desc)} 字）")
        for k in ("og:title", "og:description", "og:image", "og:url"):
            if not pg.meta.get(k): R.e(rel, f"沒有 {k}")
        if pg.meta.get("google-site-verification") != STORE["gsc"]:
            R.e(rel, "Google Search Console 驗證碼不見了或不一致")

        # 3. canonical 與 hreflang
        canon = [l.get("href") for l in pg.links if l.get("rel") == "canonical"]
        if len(canon) != 1: R.e(rel, f"canonical 應該剛好一個，現在有 {len(canon)} 個")
        elif canon[0] != url: R.e(rel, f"canonical 指向 {canon[0]}，不是這一頁自己（{url}）")
        alts = {l.get("hreflang"): l.get("href") for l in pg.links if l.get("rel") == "alternate" and l.get("hreflang")}
        if alts:
            if "x-default" not in alts: R.w(rel, "hreflang 沒有 x-default")
            if alts.get(HTML_LANG[lang_dir]) != url: R.e(rel, "hreflang 沒有指回自己這一頁")
            for hl, href in alts.items():
                f = url_to_file(root, href)
                if not f or not os.path.exists(f):
                    R.e(rel, f"hreflang {hl} 指向不存在的頁面 {href}"); continue
                if hl == "x-default": continue
                back = pages.get(f)
                if back is not None:
                    back_alts = {l.get("hreflang"): l.get("href") for l in back.links if l.get("rel") == "alternate"}
                    if back_alts.get(HTML_LANG[lang_dir]) != url:
                        R.e(rel, f"hreflang 沒有互相對應：{os.path.relpath(f, root)} 沒有連回這一頁")
        elif rel != "faq/index.html":
            R.w(rel, "這一頁沒有 hreflang 各語版本")

        # 4. 結構化資料
        if not pg.ld: R.e(rel, "沒有結構化資料（JSON-LD）")
        for block in pg.ld:
            try:
                data = json.loads(block)
            except json.JSONDecodeError as ex:
                R.e(rel, f"結構化資料不是合法的 JSON：{ex}"); continue
            for node in walk_graph(data):
                t = node.get("@type")
                types = t if isinstance(t, list) else [t]
                if "BarOrPub" in types and "openingHoursSpecification" in node:
                    check_bar(R, rel, node, lang_dir)
                if "Event" in types:
                    check_event(R, rel, node, pg, today)
                if "FAQPage" in types:
                    qs = node.get("mainEntity", [])
                    if not qs: R.e(rel, "FAQPage 沒有任何問題")
                    for q in qs:
                        ans = q.get("acceptedAnswer", {}).get("text", "")
                        if not q.get("name") or not ans: R.e(rel, "FAQPage 有空白的問題或答案")
                        for pat, msg in BAD_TEXT:
                            if re.search(pat, ans): R.e(rel, f"FAQ 答案：{msg}")

        # 5. 各語首頁的來店資訊
        for lg, hp in HOME_PATH.items():
            if rel.replace(os.sep, "/") == hp + "index.html":
                for s in HOME_MUST[lg]:
                    if s not in text: R.e(rel, f"來店資訊裡看不到「{s}」")
                types_here = {n.get("@type") for b in pg.ld for n in walk_graph(json.loads(b))} if pg.ld else set()
                if "BarOrPub" not in types_here: R.e(rel, "首頁沒有 BarOrPub 結構化資料")

    for t, rels in titles.items():
        if len(rels) > 1: R.w(", ".join(rels), f"這幾頁的 <title> 一模一樣：{t}")

    check_sitemap(R, root, pages)
    check_robots(R, root)
    check_llms(R, root, pages, today)
    R.ok = len(pages)
    return R


_opens = sorted({o for o, _ in STORE["hours"].values()})
def check_stray_hours(R, where, text):
    """頁面上寫的營業時間要和結構化資料一致（只看以開店時間開頭的時段，避開品酒會時間）"""
    for o, c in set(re.findall(r"(\d{2}:\d{2})\s*[–-]\s*(\d{2}:\d{2})", text)):
        if o in _opens and f"{o}–{c}" not in _times:
            R.e(where, f"寫了營業時間 {o}–{c}，和結構化資料的營業時間（{'、'.join(_times)}）不一致")


def check_bar(R, rel, n, lang):
    if n.get("name") != STORE["name"]: R.e(rel, f"BarOrPub 店名是「{n.get('name')}」")
    alt = n.get("alternateName", [])
    for nm in [STORE["name_zh"]] + STORE["old_names"]:
        if nm not in alt: R.w(rel, f"BarOrPub alternateName 少了「{nm}」（AI 靠這個把舊名和新店連起來）")
    if n.get("telephone") != STORE["tel"]: R.e(rel, f"BarOrPub 電話是 {n.get('telephone')}，應為 {STORE['tel']}")
    a = n.get("address", {})
    street = STORE["street_zh"] if lang == "zh" else STORE["street_en"]
    if a.get("streetAddress") != street: R.e(rel, f"BarOrPub 地址是「{a.get('streetAddress')}」，應為「{street}」")
    if a.get("postalCode") != STORE["postal"] or a.get("addressCountry") != "TW":
        R.e(rel, "BarOrPub 郵遞區號或國家不正確")
    got = {}
    for spec in n.get("openingHoursSpecification", []):
        days = spec.get("dayOfWeek"); days = days if isinstance(days, list) else [days]
        for d in days:
            d = d.rsplit("/", 1)[-1]
            if d in got: R.e(rel, f"BarOrPub 營業時間 {d} 重複出現")
            got[d] = (spec.get("opens"), spec.get("closes"))
    if got != STORE["hours"]:
        diff = sorted(set(got) ^ set(STORE["hours"])) or [d for d in got if got[d] != STORE["hours"].get(d)]
        R.e(rel, f"BarOrPub 營業時間和正確資料不同（{', '.join(diff)}）")
    if sorted(n.get("sameAs", [])) != sorted(STORE["socials"]):
        R.e(rel, f"BarOrPub sameAs 社群連結不一致：{n.get('sameAs')}")
    for k in ("image", "url"):
        if not n.get(k): R.e(rel, f"BarOrPub 沒有 {k}")
    if "geo" not in n and not getattr(R, "_geo_warned", False):
        R._geo_warned = True
        R.w("BarOrPub", "所有頁面都沒有 geo 經緯度（有的話地圖類 AI 比較好定位；座標需由店家從 Google 地圖確認）")


def check_event(R, rel, n, pg, today):
    name = n.get("name", "?")
    for k in ("name", "startDate", "location", "description"):
        if not n.get(k): R.e(rel, f"Event「{name}」缺少 {k}")
    try:
        start = datetime.datetime.fromisoformat(n.get("startDate", "")).date()
        end = datetime.datetime.fromisoformat(n.get("endDate") or n.get("startDate")).date()
    except ValueError:
        R.e(rel, f"Event「{name}」日期格式錯誤：{n.get('startDate')}"); return
    if end < today:
        R.e(rel, f"Event「{name}」{start} 已經結束，還留在結構化資料裡（要移到過往活動，並在 build.py 加 past=True）")
    if not n.get("startDate", "").endswith("+08:00"):
        R.w(rel, f"Event「{name}」時間沒有標 +08:00 時區")
    off = n.get("offers", {})
    if off and "#" in off.get("url", ""):
        anchor = off["url"].split("#", 1)[1]
        if anchor not in pg.ids: R.e(rel, f"Event「{name}」報名連結 #{anchor} 在頁面上找不到")
    loc = n.get("location", {}).get("address", {})
    if loc and loc.get("streetAddress") not in (STORE["street_zh"], STORE["street_en"]):
        R.e(rel, f"Event「{name}」地點地址不一致")


def check_sitemap(R, root, pages):
    sm = os.path.join(root, "sitemap.xml")
    if not os.path.exists(sm): R.e("sitemap.xml", "沒有 sitemap.xml"); return
    xml = open(sm, encoding="utf-8").read()
    locs = re.findall(r"<loc>(.*?)</loc>", xml)
    if len(locs) != len(set(locs)): R.e("sitemap.xml", "有重複的網址")
    for u in locs:
        f = url_to_file(root, u)
        if not f or not os.path.exists(f): R.e("sitemap.xml", f"列了不存在的頁面 {u}")
        elif "noindex" in pages.get(f, Page()).meta.get("robots", ""): R.e("sitemap.xml", f"列了 noindex 的頁面 {u}")
    for path, pg in pages.items():
        rel = os.path.relpath(path, root)
        if rel == "404.html" or "noindex" in pg.meta.get("robots", ""): continue
        if file_to_url(root, path) not in locs: R.e("sitemap.xml", f"漏掉 {file_to_url(root, path)}")
    for lm in re.findall(r"<lastmod>(.*?)</lastmod>", xml):
        try:
            if datetime.date.fromisoformat(lm) > taipei_today(): R.w("sitemap.xml", f"lastmod {lm} 是未來的日期")
        except ValueError:
            R.e("sitemap.xml", f"lastmod 格式錯誤：{lm}")
    st = os.path.join(root, "sitemap.txt")
    if os.path.exists(st):
        txt = [x for x in open(st, encoding="utf-8").read().split() if x]
        if sorted(txt) != sorted(locs): R.e("sitemap.txt", "和 sitemap.xml 的網址不一致")


def check_robots(R, root):
    p = os.path.join(root, "robots.txt")
    if not os.path.exists(p): R.e("robots.txt", "沒有 robots.txt"); return
    t = open(p, encoding="utf-8").read()
    for b in AI_BOTS:
        if f"User-agent: {b}" not in t: R.w("robots.txt", f"沒有明確開放 {b}")
    for blk in re.split(r"\n\s*\n", t):
        if re.search(r"^Disallow:\s*/\s*$", blk, re.M): R.e("robots.txt", f"有區塊整站禁止爬取：{blk.splitlines()[0]}")
    if f"Sitemap: {BASE}sitemap.xml" not in t: R.e("robots.txt", "沒有指向 sitemap.xml")


def check_llms(R, root, pages, today):
    p = os.path.join(root, "llms.txt")
    if not os.path.exists(p): R.e("llms.txt", "沒有 llms.txt"); return
    t = open(p, encoding="utf-8").read()
    must = [(STORE["addr_zh"], "中文地址"), (STORE["addr_en"], "英文地址"), ("-".join(_tel_tail), "電話"),
            ("Highlander Inn Takao", "舊名")] + [(t, "營業時間") for t in _times]
    must += [(_CLOSED["zh"](i), "公休日") for i, d in enumerate(_WEEK) if d not in STORE["hours"]]
    check_stray_hours(R, "llms.txt", t)
    for s, label in must:
        if s not in t: R.e("llms.txt", f"看不到{label}「{s}」")
    for pat, msg in BAD_TEXT:
        m = re.search(pat, t)
        if m: R.e("llms.txt", f"{msg}：「{m.group(0)}」")
    # 「即將舉辦」段落裡的日期不能已經過了
    up = re.search(r"## 即將舉辦的品酒會\n(.*?)(?=\n## )", t, re.S)
    if up:
        for y, mo, d in re.findall(r"^- (\d{4})/(\d{2})/(\d{2})", up.group(1), re.M):
            if datetime.date(int(y), int(mo), int(d)) < today:
                R.e("llms.txt", f"{y}/{mo}/{d} 的品酒會已經結束，還列在「即將舉辦」")
    # 連結都要存在
    for u in set(re.findall(r"\((https://nova-whisky-bar\.github\.io/[^)\s]*)\)", t)):
        f = url_to_file(root, u)
        if not f or not os.path.exists(f): R.e("llms.txt", f"連結到不存在的頁面 {u}")
    # 每篇中文文章都要出現在 llms.txt
    for path in pages:
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if rel.startswith("journal/") and rel.count("/") == 2 and "_template" not in rel:
            if file_to_url(root, path) not in t: R.e("llms.txt", f"文章沒有列進來：{file_to_url(root, path)}")


# ---------------------------------------------------------------
def print_report(R, root):
    print(f"\nGEO 健檢：{os.path.abspath(root)}（{R.ok} 頁，台北日期 {taipei_today()}）")
    if R.err:
        print(f"\n錯誤 {len(R.err)} 項（要修正）")
        for where, msg in R.err: print(f"  ✗ {where}：{msg}")
    if R.warn:
        print(f"\n提醒 {len(R.warn)} 項")
        for where, msg in R.warn: print(f"  ! {where}：{msg}")
    if not R.err and not R.warn: print("全部通過。")
    elif not R.err: print("\n沒有錯誤，可以推送。")
    return 1 if R.err else 0


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
    sys.exit(print_report(check(root), root))
