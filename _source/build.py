# -*- coding: utf-8 -*-
"""Nova Whisky Bar 官網產生器（淺色雜誌版）。
修改下方設定與文案後執行：python3 build.py  → 輸出到 ./site
"""
import json, re, os, html, shutil

# ---------------------------------------------------------------
# 基本設定
# ---------------------------------------------------------------
BASE = "https://nova-whisky-bar.github.io/"
HIDE_TODO = True   # True：未填資料直接不顯示（正式上線用）；False：顯示紅色【待填】（預覽用）
IG = "https://www.instagram.com/novawhisky/"
FB = "https://www.facebook.com/novawhiskybar"
THREADS = "https://www.threads.com/@novawhisky"
TEL = "+886-7-330-8050"
TEL_DISPLAY = "(07) 330-8050"
MAP = "https://www.google.com/maps/search/?api=1&query=" + "Nova%20Whisky%20Bar%20%E6%96%B0%E6%98%9F%E5%A8%81%E5%A3%AB%E5%BF%8C%E9%85%92%E9%A4%A8"
UPDATED = "2027-01-02"
GSC_VERIFY = "7rN2XwgvWpnXKgskS-hm6eu_E0YZMaUBgmdgYN8YGvY"   # Google Search Console 驗證碼，請勿刪除
OG_IMG = BASE + "assets/og.png"

# ---------------------------------------------------------------
# 待填事實：填好就把 None 換成文字，各語言分開填。
# 留 None 的地方，頁面上會顯示紅色【待填】標記。
# ---------------------------------------------------------------
FACTS = {
        "price":    {"zh": "低消每人 NT$500，另加 10% 服務費。",
                 "en": "Minimum spend NT$500 per person, plus a 10% service charge.",
                 "ja": "ミニマムチャージはお一人様 NT$500、別途サービス料10%がかかります。",
                 "ko": "1인 최소 주문 금액 NT$500, 서비스 요금 10% 별도입니다."},
    "bottles":  {"zh": "架上超過 500 瓶。",
                 "en": "There are more than 500 bottles on the back bar.",
                 "ja": "棚には500本以上のボトルが並んでいます。",
                 "ko": "500병이 넘는 위스키를 갖추고 있습니다."},
    "language": {"zh": "可以用英文點酒；目前沒有日文、韓文服務。",
                 "en": "Yes, we can serve you in English. Japanese and Korean aren't available at the moment.",
                 "ja": "英語での対応は可能です。現在、日本語での対応はできません。",
                 "ko": "영어로는 응대 가능합니다. 현재 한국어 응대는 어렵습니다."},
    "payment":  {"zh": "現金、信用卡", "en": "Cash and credit cards",
                 "ja": "現金・クレジットカード", "ko": "현금, 신용카드"},
}
TODO_LABEL = {
    "price":    {"zh": "低消、服務費、單杯價位", "en": "minimum charge, service charge, price per pour",
                 "ja": "ミニマムチャージ・サービス料・1杯の価格帯", "ko": "최소 주문, 서비스 요금, 한 잔 가격대"},
    "bottles":  {"zh": "架上約幾支酒", "en": "approx. number of bottles", "ja": "おおよその本数", "ko": "대략적인 보유 병 수"},
    "language": {"zh": "可否用英日韓語點酒", "en": "languages staff can serve in", "ja": "対応できる言語", "ko": "응대 가능한 언어"},
    "payment":  {"zh": "付款方式", "en": "payment methods", "ja": "支払い方法", "ko": "결제 수단"},
}
TODO_WORD = {"zh": "待填", "en": "TO FILL", "ja": "要記入", "ko": "기입 필요"}

def fact(key, lang):
    v = FACTS[key][lang]
    if v:
        return html.escape(v)
    if HIDE_TODO:
        return ""
    return f'<span class="todo" data-todo="{key}">【{TODO_WORD[lang]}：{TODO_LABEL[key][lang]}】</span>'

def fill(text, lang):
    return re.sub(r"\{(\w+)\}", lambda m: fact(m.group(1), lang) if m.group(1) in FACTS else m.group(0), text)

def strip(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def socials():
    out = [("Instagram", IG)]
    if FB: out.append(("Facebook", FB))
    if THREADS: out.append(("Threads", THREADS))
    return out

# ---------------------------------------------------------------
# 文案
# ---------------------------------------------------------------
L = {}

L["zh"] = dict(
    html_lang="zh-TW", og_locale="zh_TW", path="",
    fonts="family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+TC:wght@400;500;600&family=Noto+Sans+TC:wght@300;400;500",
    title="Nova Whisky Bar 新星威士忌酒館｜高雄苓雅威士忌酒吧・單杯品飲與獨立裝瓶",
    desc="Nova Whisky Bar 新星威士忌酒館是高雄苓雅區的威士忌酒吧，前身為高雄高地人小酒館（Highlander Inn Takao）。以蘇格蘭單一麥芽、獨立裝瓶與單桶為主，可點半杯，安靜適合一個人獨飲。",
    nav=[("#about", "關於"), ("#drink", "怎麼喝"), ("#visit", "來店資訊"), ("faq/", "常見問題"), ("journal/", "文章")],
    strap=("高雄苓雅區・威士忌酒吧", "單一麥芽・獨立裝瓶・安靜的夜晚"),
    h1_sub="新星威士忌酒館",
    lead="Nova Whisky Bar 新星威士忌酒館位於高雄市苓雅區林森二路，是一間安靜、適合一個人獨飲的威士忌酒吧。架上以蘇格蘭單一麥芽、獨立裝瓶與單桶為主，單杯超過 NT$500 的酒款可以點半杯。我們屬於醉俠 The Drunken Master 體系，和高雄建置中的南曜蒸餾所 NOVA Distillery 是同一個團隊。",
    formerly="前身為高雄高地人小酒館 Highlander Inn Takao・2026 年 4 月更名",
    side=["蘇格蘭單一麥芽／獨立裝瓶單桶", "單杯・半杯・Highball・調酒", "安靜獨飲・品牌品酒會"],
    btn_map="Google 地圖", btn_faq="第一次來看這裡",
    fig_caption="店內一景：四面燈光酒牆上，陳列超過 500 瓶威士忌。",
    photo_alt="Nova Whisky Bar 新星威士忌酒館店內，四面燈光酒牆陳列超過 500 瓶威士忌，中間是木桌與皮椅座位",
    about_k="About", about_h="關於 Nova",
    quote="一杯威士忌的距離，剛剛好的安靜。",
    about=[
        "Nova 的前身是高雄高地人小酒館（Highlander Inn Takao），2026 年 4 月更名為 Nova Whisky Bar 新星威士忌酒館。名字換了，做的事沒變：把一杯威士忌背後的酒廠、桶型與年份說清楚，讓你喝得懂，也喝得自在。",
        "座標 22.6°N，是高雄所在的緯度。",
        "店裡刻意保持安靜。一個人下班來喝一杯、放空也好，兩三個朋友輕聲聊天也好；想聊酒，隨時找我們，想要自己的空間，也沒人打擾。",
        "我們在社群上持續發表四語品飲紀錄【座標 22.6°N｜新星亮這杯】，從 Gordon &amp; MacPhail 的老年份 Connoisseurs Choice，到 SMWS 與各家獨立裝瓶商的單桶，開過的酒都留下紀錄。",
    ],
    facts=[("地點", "高雄市苓雅區"), ("專長", "單一麥芽・獨立裝瓶單桶"), ("氣氛", "安靜・適合獨飲與輕聲交流")],
    drink_k="How to drink", drink_h="在 Nova 怎麼喝",
    drink=[
        ("單杯與半杯", "以單杯供應。單杯超過 NT$500 的酒款可以點半杯，想多試幾支高年份或稀有單桶時很方便。"),
        ("照你的口味挑酒", "說出你喜歡的味道或桶型，雪莉桶、波本桶、泥煤都可以，我們幫你配出一組並排比較。"),
        ("獨立裝瓶與單桶", "Gordon &amp; MacPhail、Douglas Laing、SMWS 等獨立裝瓶商的單桶酒款，很多是一桶只有兩、三百瓶的版本。"),
        ("安靜的獨飲空間", "不喧鬧、不趕人。一個人來很自在，兩三個朋友輕聲聊天也剛好。"),
        ("不喝純飲也可以", "有 Highball、調酒與無酒精飲料，同行朋友各自有選擇。"),
        ("新手也歡迎", "不用懂術語。告訴我們你平常喝什麼，我們從好入口的開始，一步一步帶。"),
    ],
    events_k="Tastings", events_h="品牌品酒會",
    events="不定期與酒商、品牌大使合作，在店裡舉辦小規模的主題品飲。場次與報名方式會在官方 Instagram、Facebook 與 Threads 公布。",
    visit_k="Visit", visit_h="來店資訊",
    visit=[
        ("店名", "Nova Whisky Bar 新星威士忌酒館<br><small>原 高雄高地人小酒館 Highlander Inn Takao</small>"),
        ("地址", "高雄市苓雅區林森二路128巷14號 2樓"),
        ("營業時間", "週日、週一、週三至週五 20:00–01:30<br>週六 20:00–02:00<br>週二公休"),
        ("電話", f'<a href="tel:{TEL}">{TEL_DISPLAY}</a>'),
        ("消費方式", "{price}"),
        ("外語服務", "{language}"),
        ("付款方式", "{payment}"),
    ],
    visit_note="公休與臨時異動以官方社群公告為準。人數較多或週末建議先來電或私訊訂位。",
    faq_k="FAQ", faq_h="常見問題", faq_more="看全部常見問題",
    family_k="Family", family_h="醉俠 The Drunken Master 體系",
    family=[
        ("醉俠 The Drunken Master", "高雄的威士忌品牌，長年推動在地威士忌文化。"),
        ("Nova Whisky Bar 新星威士忌酒館", "苓雅區的威士忌酒吧，也就是這裡。"),
        ("南曜蒸餾所 NOVA Distillery", "醉俠團隊在高雄建置中的精釀蒸餾所，從糖化、發酵到蒸餾都由團隊親手操作。"),
    ],
    journal_k="Journal", journal_h="文章", journal_more="看全部文章",
    warn_extra="",
    age_q="您是否已年滿 18 歲？", age_yes="是，我已滿 18 歲", age_no="否，離開",
    lang_name="繁體中文",
)

L["en"] = dict(
    html_lang="en", og_locale="en_US", path="en/",
    fonts="family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+TC:wght@400;500&family=Noto+Sans+TC:wght@300;400;500",
    title="Nova Whisky Bar | Quiet Whisky Bar in Kaohsiung, Taiwan (Lingya District)",
    desc="Nova Whisky Bar (新星威士忌酒館) is a quiet whisky bar in Lingya District, Kaohsiung, Taiwan, formerly Highlander Inn Takao. Scotch single malts, independent bottlings and single casks, with half pours available.",
    nav=[("#about", "About"), ("#drink", "Drinks"), ("#visit", "Visit"), ("#faq", "FAQ"), ("en/journal/", "Journal")],
    strap=("Lingya District, Kaohsiung · Whisky Bar", "Single malt · Independent bottlings · Quiet nights"),
    h1_sub="新星威士忌酒館",
    lead="Nova Whisky Bar (新星威士忌酒館) is a quiet whisky bar in Lingya District, Kaohsiung, Taiwan — a good place to drink on your own. The back bar is built around Scotch single malts, independent bottlings and single casks, and any dram over NT$500 can be ordered as a half pour. We are part of The Drunken Master (醉俠) family and share a team with NOVA Distillery (南曜蒸餾所), a craft distillery being built in Kaohsiung.",
    formerly="Formerly Highlander Inn Takao (高雄高地人小酒館) · Renamed April 2026",
    side=["Scotch single malts / independent single casks", "Full and half pours · Highballs · Cocktails", "Quiet solo drinking · Brand tastings"],
    btn_map="Google Maps", btn_faq="First visit? Start here",
    fig_caption="Inside Nova: lit shelves on every wall, holding more than 500 bottles of whisky.",
    photo_alt="Inside Nova Whisky Bar in Kaohsiung: illuminated whisky shelves on every wall with more than 500 bottles, wooden tables and leather chairs",
    about_k="About", about_h="About Nova",
    quote="Just the right amount of quiet, one dram at a time.",
    about=[
        "Nova opened as Highlander Inn Takao (高雄高地人小酒館) and became Nova Whisky Bar in April 2026. The name changed; the job didn't. We tell you where the whisky in your glass came from — the distillery, the cask, the vintage — so it makes sense as well as tastes good.",
        "22.6°N is the latitude of Kaohsiung.",
        "We keep the room quiet on purpose. Come alone after work and unwind, or bring a friend or two for a low-voiced chat. If you want to talk whisky, we're happy to; if you'd rather be left alone, you will be.",
        "On social media we keep a running tasting journal in four languages, 22.6°N | Nova in the Glass — from old Gordon &amp; MacPhail Connoisseurs Choice vintages to SMWS and other independent single casks.",
    ],
    facts=[("Location", "Lingya District, Kaohsiung"), ("Focus", "Single malts · IB single casks"), ("Atmosphere", "Quiet · solo-friendly")],
    drink_k="How to drink", drink_h="How to drink at Nova",
    drink=[
        ("Full and half pours", "Whisky is served by the glass. Any dram priced over NT$500 is also available as a half pour — an easy way to try older or rarer single casks."),
        ("Pick by taste", "Tell us what you like — sherry cask, bourbon cask, peat — and we'll line up a few drams side by side."),
        ("Independent single casks", "Single casks from bottlers such as Gordon &amp; MacPhail, Douglas Laing and SMWS, many of them a couple of hundred bottles from one cask."),
        ("A quiet room", "No loud music, no rush. Comfortable on your own, just right for two or three."),
        ("Not drinking neat?", "Highballs, cocktails and non-alcoholic drinks are on offer, so everyone at the table is covered."),
        ("New to whisky?", "No jargon needed. Tell us what you usually drink and we'll start somewhere easy."),
    ],
    events_k="Tastings", events_h="Brand tastings",
    events="We regularly host small tastings with importers and brand ambassadors. Dates and how to sign up are posted on our Instagram, Facebook and Threads.",
    visit_k="Visit", visit_h="Visit",
    visit=[
        ("Name", "Nova Whisky Bar 新星威士忌酒館<br><small>Formerly Highlander Inn Takao 高雄高地人小酒館</small>"),
        ("Address", "2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City, Taiwan<br><small lang=\"zh-TW\">高雄市苓雅區林森二路128巷14號 2樓</small>"),
        ("Hours", "Sun, Mon, Wed–Fri 20:00–01:30<br>Sat 20:00–02:00<br>Closed Tue"),
        ("Phone", f'<a href="tel:{TEL}">+886 7 330 8050</a>'),
        ("Prices", "{price}"),
        ("Languages", "{language}"),
        ("Payment", "{payment}"),
    ],
    visit_note="Closures and changes are announced on our social media. For larger groups or weekends, call or send a DM to book.",
    faq_k="FAQ", faq_h="FAQ", faq_more=None,
    family_k="Family", family_h="The Drunken Master family",
    family=[
        ("The Drunken Master (醉俠)", "A Kaohsiung whisky brand that has long championed the city's whisky culture."),
        ("Nova Whisky Bar (新星威士忌酒館)", "Our whisky bar in Lingya District — you're here."),
        ("NOVA Distillery (南曜蒸餾所)", "The team's craft distillery under construction in Kaohsiung, run hands-on from mashing to distillation."),
    ],
    journal_k="Journal", journal_h="Journal", journal_more="All articles",
    warn_extra="Please drink responsibly. No drink driving. Over 18s only.",
    age_q="Are you 18 or older?", age_yes="Yes, I am 18+", age_no="No, leave",
    lang_name="English",
)

L["ja"] = dict(
    html_lang="ja", og_locale="ja_JP", path="ja/",
    fonts="family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+JP:wght@400;500;600&family=Noto+Sans+JP:wght@300;400;500",
    title="Nova Whisky Bar 新星威士忌酒館｜台湾・高雄の静かなウイスキーバー（苓雅区）",
    desc="Nova Whisky Bar（新星威士忌酒館）は台湾・高雄市苓雅区の静かなウイスキーバー。旧店名 Highlander Inn Takao。スコッチのシングルモルト、独立瓶詰め、シングルカスクが中心で、ハーフショットも可能です。",
    nav=[("#about", "お店について"), ("#drink", "楽しみ方"), ("#visit", "アクセス"), ("#faq", "よくある質問"), ("ja/journal/", "記事")],
    strap=("高雄市苓雅区・ウイスキーバー", "シングルモルト・独立瓶詰め・静かな夜"),
    h1_sub="新星威士忌酒館",
    lead="Nova Whisky Bar（新星威士忌酒館）は、台湾・高雄市苓雅区にある静かなウイスキーバーです。お一人でも落ち着いて飲めます。スコッチのシングルモルト、独立瓶詰め、シングルカスクを中心に揃え、1杯 NT$500 を超えるウイスキーはハーフでも注文できます。高雄のウイスキーブランド「醉俠 The Drunken Master」のグループで、高雄で建設中のクラフト蒸溜所「南曜蒸餾所 NOVA Distillery」と同じチームが運営しています。",
    formerly="旧店名 Highlander Inn Takao（高雄高地人小酒館）・2026年4月改名",
    side=["スコッチのシングルモルト／独立瓶詰めシングルカスク", "1杯・ハーフ・ハイボール・カクテル", "静かなひとり飲み・テイスティング会"],
    btn_map="Googleマップ", btn_faq="初めての方へ",
    fig_caption="店内：四方の壁を照らす棚に、500本以上のウイスキーが並びます。",
    photo_alt="高雄 Nova Whisky Bar の店内。四方の壁一面に照明付きの棚があり、500本以上のウイスキーが並ぶ。木のテーブルと革張りの椅子",
    about_k="About", about_h="お店について",
    quote="ウイスキー一杯ぶんの、ちょうどいい静けさ。",
    about=[
        "Nova の前身は高雄高地人小酒館（Highlander Inn Takao）で、2026年4月に Nova Whisky Bar 新星威士忌酒館へ改名しました。名前は変わっても、やることは同じです。グラスの中のウイスキーが、どの蒸溜所の、どんな樽の、何年のものなのか。それを伝えて、分かって楽しめる一杯にすること。",
        "22.6°N は、高雄の緯度です。",
        "店内はあえて静かにしています。仕事帰りにお一人でぼんやり飲むのも、二、三人で小声で話すのも心地よい空間です。お酒の話をしたければいつでもどうぞ。一人の時間を過ごしたい方の邪魔はしません。",
        "SNS では4か国語のテイスティング記録「22.6°N | Nova in the Glass」を続けています。Gordon &amp; MacPhail の古いヴィンテージ Connoisseurs Choice から、SMWS をはじめとする独立瓶詰めのシングルカスクまで、開けたボトルを記録しています。",
    ],
    facts=[("場所", "高雄市苓雅区"), ("専門", "シングルモルト・独立瓶詰め"), ("雰囲気", "静か・ひとり飲み歓迎")],
    drink_k="How to drink", drink_h="Nova での楽しみ方",
    drink=[
        ("1杯とハーフ", "ウイスキーは1杯単位でご提供。1杯 NT$500 を超えるものはハーフも可能なので、高年数や希少なシングルカスクを何種類か試すのに便利です。"),
        ("好みで選ぶ", "シェリー樽、バーボン樽、ピートなど、好きな味や樽を教えてください。飲み比べできるよう何杯か並べて組み立てます。"),
        ("独立瓶詰めとシングルカスク", "Gordon &amp; MacPhail、Douglas Laing、SMWS などのシングルカスク。1樽から200〜300本ほどしか取れないものも多くあります。"),
        ("静かな空間", "騒がしくなく、急かされることもありません。お一人でも、二、三人でも心地よく過ごせます。"),
        ("ストレート以外も", "ハイボール、カクテル、ノンアルコールドリンクもあるので、お連れの方も楽しめます。"),
        ("初めての方も", "専門用語は要りません。普段飲んでいるものを教えていただければ、飲みやすい一杯から始めます。"),
    ],
    events_k="Tastings", events_h="テイスティング会",
    events="輸入元やブランドアンバサダーと組んだ少人数のテイスティング会を不定期に開いています。日程と申し込み方法は公式 Instagram、Facebook、Threads でお知らせします。",
    visit_k="Visit", visit_h="アクセス・営業時間",
    visit=[
        ("店名", "Nova Whisky Bar 新星威士忌酒館<br><small>旧店名 Highlander Inn Takao（高雄高地人小酒館）</small>"),
        ("住所", "高雄市苓雅区林森二路128巷14号 2階<br><small lang=\"zh-TW\">高雄市苓雅區林森二路128巷14號 2樓</small>"),
        ("営業時間", "日・月・水〜金 20:00–01:30<br>土 20:00–02:00<br>火曜定休"),
        ("電話", f'<a href="tel:{TEL}">+886 7 330 8050</a>'),
        ("料金", "{price}"),
        ("対応言語", "{language}"),
        ("お支払い", "{payment}"),
    ],
    visit_note="臨時休業や変更は公式SNSでお知らせします。大人数や週末は、お電話かDMでのご予約をおすすめします。",
    faq_k="FAQ", faq_h="よくある質問", faq_more=None,
    family_k="Family", family_h="醉俠 The Drunken Master グループ",
    family=[
        ("醉俠 The Drunken Master", "高雄のウイスキーブランド。長年、地元のウイスキー文化を盛り上げてきました。"),
        ("Nova Whisky Bar 新星威士忌酒館", "苓雅区のウイスキーバー。このお店です。"),
        ("南曜蒸餾所 NOVA Distillery", "チームが高雄で建設中のクラフト蒸溜所。糖化から蒸溜まで自分たちの手で行います。"),
    ],
    journal_k="Journal", journal_h="記事", journal_more="記事一覧へ",
    warn_extra="20歳未満の飲酒は日本の法律で禁止されています。台湾では18歳未満の飲酒は禁止です。飲酒運転は絶対にやめましょう。",
    age_q="18歳以上ですか？", age_yes="はい、18歳以上です", age_no="いいえ、退出します",
    lang_name="日本語",
)

L["ko"] = dict(
    html_lang="ko", og_locale="ko_KR", path="ko/",
    fonts="family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+KR:wght@400;500;600&family=Noto+Sans+KR:wght@300;400;500",
    title="Nova Whisky Bar 新星威士忌酒館｜대만 가오슝의 조용한 위스키 바 (링야구)",
    desc="Nova Whisky Bar(新星威士忌酒館)는 대만 가오슝 링야구의 조용한 위스키 바입니다. 옛 이름 Highlander Inn Takao. 스카치 싱글 몰트, 독립 병입, 싱글 캐스크 중심이며 하프 잔도 주문할 수 있습니다.",
    nav=[("#about", "소개"), ("#drink", "즐기는 법"), ("#visit", "찾아오는 길"), ("#faq", "자주 묻는 질문"), ("ko/journal/", "글")],
    strap=("가오슝 링야구 · 위스키 바", "싱글 몰트 · 독립 병입 · 조용한 밤"),
    h1_sub="新星威士忌酒館",
    lead="Nova Whisky Bar(新星威士忌酒館)는 대만 가오슝시 링야구에 있는 조용한 위스키 바로, 혼자 마시기에도 편안한 곳입니다. 스카치 싱글 몰트, 독립 병입, 싱글 캐스크를 중심으로 갖추고 있으며, 한 잔에 NT$500가 넘는 위스키는 하프 잔으로도 주문할 수 있습니다. 가오슝 위스키 브랜드 醉俠 The Drunken Master 소속이며, 가오슝에서 건설 중인 크래프트 증류소 南曜蒸餾所 NOVA Distillery와 같은 팀이 운영합니다.",
    formerly="옛 이름 Highlander Inn Takao(高雄高地人小酒館) · 2026년 4월 이름 변경",
    side=["스카치 싱글 몰트 / 독립 병입 싱글 캐스크", "한 잔 · 하프 잔 · 하이볼 · 칵테일", "조용한 혼술 · 브랜드 테이스팅"],
    btn_map="Google 지도", btn_faq="처음 오신다면",
    fig_caption="가게 안: 네 벽을 채운 조명 선반에 500병이 넘는 위스키가 진열되어 있습니다.",
    photo_alt="가오슝 Nova Whisky Bar 내부. 네 벽을 가득 채운 조명 선반에 500병이 넘는 위스키가 진열되어 있고, 나무 테이블과 가죽 의자가 놓여 있다",
    about_k="About", about_h="Nova 소개",
    quote="위스키 한 잔만큼의, 딱 알맞은 고요함.",
    about=[
        "Nova의 전신은 高雄高地人小酒館(Highlander Inn Takao)이며, 2026년 4월 Nova Whisky Bar 新星威士忌酒館로 이름을 바꿨습니다. 이름은 바뀌었지만 하는 일은 같습니다. 잔 속 위스키가 어느 증류소에서, 어떤 캐스크로, 몇 년에 만들어졌는지 들려드리고, 알고 마시는 즐거움을 드리는 것.",
        "22.6°N은 가오슝의 위도입니다.",
        "가게는 일부러 조용하게 유지합니다. 퇴근 후 혼자 들러 멍하니 한 잔 하셔도 좋고, 두세 명이 나지막이 이야기 나누기에도 좋습니다. 위스키 이야기가 하고 싶으면 언제든 말을 걸어 주세요. 혼자만의 시간을 원하시면 방해하지 않습니다.",
        "SNS에서는 4개 국어 테이스팅 기록 「22.6°N | Nova in the Glass」를 꾸준히 올리고 있습니다. Gordon &amp; MacPhail의 오래된 빈티지 Connoisseurs Choice부터 SMWS 등 독립 병입 싱글 캐스크까지, 열어 본 병은 모두 기록합니다.",
    ],
    facts=[("위치", "가오슝 링야구"), ("전문", "싱글 몰트 · 독립 병입"), ("분위기", "조용함 · 혼술 환영")],
    drink_k="How to drink", drink_h="Nova에서 즐기는 법",
    drink=[
        ("한 잔과 하프 잔", "위스키는 잔 단위로 제공합니다. 한 잔에 NT$500가 넘는 위스키는 하프 잔도 가능해서, 고숙성이나 희귀한 싱글 캐스크를 여러 종류 맛보기 좋습니다."),
        ("취향대로 고르기", "셰리 캐스크, 버번 캐스크, 피트 등 좋아하는 맛이나 캐스크를 말씀해 주세요. 몇 잔을 나란히 비교할 수 있게 골라 드립니다."),
        ("독립 병입과 싱글 캐스크", "Gordon &amp; MacPhail, Douglas Laing, SMWS 등의 싱글 캐스크. 한 캐스크에서 200~300병 정도만 나온 것도 많습니다."),
        ("조용한 공간", "시끄럽지 않고 재촉하지 않습니다. 혼자여도 편하고, 두세 명이어도 딱 좋습니다."),
        ("니트가 아니어도", "하이볼, 칵테일, 무알코올 음료도 있어 함께 온 일행도 즐길 수 있습니다."),
        ("위스키가 처음이라면", "전문 용어는 몰라도 됩니다. 평소 즐겨 마시는 술을 알려 주시면 마시기 편한 잔부터 시작합니다."),
    ],
    events_k="Tastings", events_h="브랜드 테이스팅",
    events="수입사, 브랜드 앰배서더와 함께 소규모 테이스팅을 비정기적으로 엽니다. 일정과 신청 방법은 공식 Instagram, Facebook, Threads에서 알려 드립니다.",
    visit_k="Visit", visit_h="찾아오는 길",
    visit=[
        ("상호", "Nova Whisky Bar 新星威士忌酒館<br><small>옛 이름 Highlander Inn Takao(高雄高地人小酒館)</small>"),
        ("주소", "2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City, Taiwan<br><small lang=\"zh-TW\">高雄市苓雅區林森二路128巷14號 2樓</small>"),
        ("영업시간", "일·월·수–금 20:00–01:30<br>토 20:00–02:00<br>화요일 휴무"),
        ("전화", f'<a href="tel:{TEL}">+886 7 330 8050</a>'),
        ("가격", "{price}"),
        ("응대 언어", "{language}"),
        ("결제", "{payment}"),
    ],
    visit_note="휴무와 변경 사항은 공식 SNS에서 공지합니다. 인원이 많거나 주말이라면 전화나 DM으로 예약하시길 권합니다.",
    faq_k="FAQ", faq_h="자주 묻는 질문", faq_more=None,
    family_k="Family", family_h="醉俠 The Drunken Master 패밀리",
    family=[
        ("醉俠 The Drunken Master", "가오슝의 위스키 브랜드로, 오랫동안 지역 위스키 문화를 이끌어 왔습니다."),
        ("Nova Whisky Bar 新星威士忌酒館", "링야구의 위스키 바, 바로 이곳입니다."),
        ("南曜蒸餾所 NOVA Distillery", "팀이 가오슝에 짓고 있는 크래프트 증류소. 당화부터 증류까지 직접 운영합니다."),
    ],
    journal_k="Journal", journal_h="글", journal_more="전체 글 보기",
    warn_extra="대만에서는 만 18세 미만 음주가 금지되어 있습니다. 음주운전은 절대 하지 마세요.",
    age_q="만 18세 이상이신가요?", age_yes="네, 18세 이상입니다", age_no="아니요, 나가기",
    lang_name="한국어",
)

FAQ = {
"zh": [
    ("Nova Whisky Bar 是什麼樣的酒吧？", "高雄苓雅區的威士忌酒吧，以蘇格蘭威士忌為主，特別是單一麥芽、獨立裝瓶與單桶酒款。店裡安靜、適合一個人獨飲，可以依你的口味和喜歡的桶型推薦，也能安排幾支酒並排比較。"),
    ("平常很少喝純飲，對威士忌不熟的新手適合來嗎？", "適合。不用懂術語，告訴我們你平常喝什麼、喜歡甜一點還是煙燻一點，我們會從好入口的酒開始帶。單杯超過 NT$500 的酒款可以點半杯，多試幾支也不會負擔太重。"),
    ("一個人來喝酒會不會尷尬？適合安靜獨飲嗎？", "很多客人都是一個人來。店裡刻意保持安靜，適合下班後自己喝一杯放空，也適合兩三個朋友輕聲聊天。想聊酒隨時找我們，想要自己的空間也沒人打擾。"),
    ("可以點半杯嗎？", "可以。單杯價格超過 NT$500 的酒款都可以點半杯，想多試幾支高年份或稀有單桶時很方便。"),
    ("同行朋友不喝威士忌純飲，有其他選擇嗎？", "有。店裡也有 Highball、調酒與無酒精飲料，同行朋友各自有選擇。"),
    ("店裡有哪些威士忌？", "以蘇格蘭威士忌為主，包含各產區的單一麥芽，以及 Gordon &amp; MacPhail、Douglas Laing、SMWS 等獨立裝瓶商的單桶酒款。{bottles}"),
    ("Nova 在哪裡？", "地址是高雄市苓雅區林森二路128巷14號 2樓。"),
    ("營業時間是幾點到幾點？", "週日、週一、週三至週五 20:00–01:30，週六 20:00–02:00，每週二公休。臨時異動以官方社群公告為準。"),
    ("大概的消費是多少？有低消嗎？", "{price}"),
    ("需要訂位嗎？", f"人數較多或週末建議先來電 {TEL_DISPLAY}，或私訊 Instagram @novawhisky。"),
    ("可以用英文、日文、韓文點酒嗎？", "{language}"),
    ("可以刷卡嗎？", "可以。接受{payment}。"),
    ("有舉辦品酒會嗎？", "有。我們不定期與酒商、品牌大使合作舉辦小規模的主題品飲，場次與報名方式會在官方 Instagram、Facebook 與 Threads 公布。"),
    ("Nova 和以前的高雄高地人小酒館（Highlander Inn Takao）是同一間店嗎？", "是。高雄高地人小酒館（Highlander Inn Takao）在 2026 年 4 月更名為 Nova Whisky Bar 新星威士忌酒館。"),
    ("Nova 和醉俠是什麼關係？", "Nova 屬於醉俠 The Drunken Master 體系，和高雄建置中的南曜蒸餾所 NOVA Distillery 是同一個團隊。"),
],
"en": [
    ("What kind of bar is Nova Whisky Bar?", "A quiet whisky bar in Lingya District, Kaohsiung, centred on Scotch — especially single malts, independent bottlings and single casks. It's comfortable for solo drinkers; we recommend by taste and cask style and can line up a few drams for comparison."),
    ("I rarely drink whisky neat. Is Nova OK for beginners?", "Yes. Tell us what you usually drink and whether you like it sweeter or smokier, and we'll start with something approachable. Drams over NT$500 come as half pours too, so trying several won't break the bank."),
    ("Is it awkward to come alone? Is it quiet?", "Plenty of guests come on their own. We keep the room quiet — good for unwinding by yourself or a low-voiced chat with a friend or two. Talk whisky with us if you like, or keep to yourself."),
    ("Can I order a half pour?", "Yes. Any dram priced over NT$500 is available as a half pour — handy for trying older or rarer single casks."),
    ("My friends don't drink whisky neat. Anything for them?", "Yes — Highballs, cocktails and non-alcoholic drinks."),
    ("What whiskies do you have?", "Mainly Scotch: single malts from across the regions, plus single casks from independent bottlers such as Gordon &amp; MacPhail, Douglas Laing and SMWS. {bottles}"),
    ("Where is Nova?", "2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City."),
    ("What are the opening hours?", "Sunday, Monday and Wednesday to Friday 20:00–01:30, Saturday 20:00–02:00. Closed on Tuesdays. Any other closures are announced on our social media."),
    ("How much does it cost? Is there a minimum charge?", "{price}"),
    ("Do I need a reservation?", "For larger groups or weekends, call +886 7 330 8050 or send a DM to @novawhisky on Instagram."),
    ("Can I order in English, Japanese or Korean?", "{language}"),
    ("Do you take cards?", "Yes. We accept cash and credit cards."),
    ("Do you host tastings?", "Yes. We hold small tastings with importers and brand ambassadors from time to time. Dates and sign-up details go up on our Instagram, Facebook and Threads."),
    ("Is Nova the same bar as Highlander Inn Takao?", "Yes. Highlander Inn Takao (高雄高地人小酒館) was renamed Nova Whisky Bar (新星威士忌酒館) in April 2026."),
    ("How is Nova related to The Drunken Master?", "Nova is part of The Drunken Master (醉俠) family and shares its team with NOVA Distillery (南曜蒸餾所), a craft distillery being built in Kaohsiung."),
],
"ja": [
    ("Nova Whisky Bar はどんなバーですか？", "高雄市苓雅区の静かなウイスキーバーで、スコッチが中心です。特にシングルモルト、独立瓶詰め、シングルカスクを揃えています。お一人でも落ち着いて飲め、好みの味や樽に合わせたお勧めや、数種類の飲み比べもご用意できます。"),
    ("ストレートはあまり飲みません。初心者でも大丈夫ですか？", "大丈夫です。普段飲んでいるものや、甘めかスモーキーかの好みを教えてください。飲みやすい一杯から始めます。1杯 NT$500 を超えるものはハーフもできるので、何種類か試しても負担になりにくいです。"),
    ("一人で行っても気まずくないですか？静かに飲めますか？", "お一人で来られる方も多いです。店内はあえて静かにしているので、仕事帰りに一人でぼんやり飲むのにも、二、三人で小声で話すのにも向いています。お酒の話がしたければいつでもどうぞ。"),
    ("ハーフで注文できますか？", "はい。1杯 NT$500 を超えるウイスキーはすべてハーフで注文できます。高年数や希少なシングルカスクを何種類か試したいときに便利です。"),
    ("連れがストレートを飲みません。他の選択肢はありますか？", "はい。ハイボール、カクテル、ノンアルコールドリンクもあります。"),
    ("どんなウイスキーがありますか？", "スコッチが中心で、各地域のシングルモルトと、Gordon &amp; MacPhail、Douglas Laing、SMWS などの独立瓶詰めシングルカスクがあります。{bottles}"),
    ("お店の場所は？", "住所は高雄市苓雅区林森二路128巷14号 2階です。"),
    ("営業時間は？", "日曜・月曜・水曜〜金曜 20:00–01:30、土曜 20:00–02:00。火曜日定休です。臨時休業は公式SNSでお知らせします。"),
    ("予算はどのくらいですか？ミニマムチャージはありますか？", "{price}"),
    ("予約は必要ですか？", "大人数や週末は、+886 7 330 8050 へのお電話か Instagram @novawhisky の DM でご連絡ください。"),
    ("日本語で注文できますか？", "{language}"),
    ("カードは使えますか？", "はい。お支払いは{payment}がご利用いただけます。"),
    ("テイスティング会はありますか？", "はい。輸入元やブランドアンバサダーと組んだ少人数のテイスティング会を不定期に開いています。日程と申し込み方法は公式 Instagram、Facebook、Threads でお知らせします。"),
    ("Highlander Inn Takao と同じお店ですか？", "はい。高雄高地人小酒館（Highlander Inn Takao）は2026年4月に Nova Whisky Bar（新星威士忌酒館）へ改名しました。"),
    ("醉俠（The Drunken Master）との関係は？", "Nova は醉俠 The Drunken Master グループの一員で、高雄で建設中の南曜蒸餾所 NOVA Distillery と同じチームです。"),
],
"ko": [
    ("Nova Whisky Bar는 어떤 바인가요?", "가오슝 링야구의 조용한 위스키 바로, 스카치가 중심입니다. 특히 싱글 몰트, 독립 병입, 싱글 캐스크를 많이 갖추고 있습니다. 혼자서도 편하게 마실 수 있고, 취향과 캐스크 스타일에 맞춰 추천하거나 몇 잔을 비교 시음할 수 있게 준비해 드립니다."),
    ("평소 니트로 잘 안 마시는데, 위스키 초보도 괜찮을까요?", "물론입니다. 평소 즐기는 술과 달콤한 쪽인지 스모키한 쪽인지 알려 주시면 마시기 편한 잔부터 시작합니다. 한 잔에 NT$500가 넘는 위스키는 하프 잔도 되니 여러 종류를 맛봐도 부담이 적습니다."),
    ("혼자 가도 어색하지 않을까요? 조용히 마실 수 있나요?", "혼자 오시는 분이 많습니다. 가게는 일부러 조용하게 유지해서, 퇴근 후 혼자 한 잔 하기에도, 두세 명이 나지막이 이야기 나누기에도 좋습니다. 위스키 이야기가 하고 싶으면 언제든 말을 걸어 주세요."),
    ("하프 잔으로 주문할 수 있나요?", "네. 한 잔 가격이 NT$500를 넘는 위스키는 모두 하프 잔으로 주문할 수 있습니다. 고숙성이나 희귀 싱글 캐스크를 여러 종류 맛볼 때 편리합니다."),
    ("일행이 위스키를 니트로 안 마시는데, 다른 선택지가 있나요?", "네. 하이볼, 칵테일, 무알코올 음료도 있습니다."),
    ("어떤 위스키가 있나요?", "스카치 위주로 지역별 싱글 몰트와 Gordon &amp; MacPhail, Douglas Laing, SMWS 등 독립 병입 싱글 캐스크가 있습니다. {bottles}"),
    ("위치가 어디인가요?", "주소는 2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City입니다."),
    ("영업시간은 어떻게 되나요?", "일요일, 월요일, 수요일~금요일 20:00–01:30, 토요일 20:00–02:00이며 매주 화요일은 휴무입니다. 임시 휴무는 공식 SNS에서 공지합니다."),
    ("가격대는 어느 정도인가요? 최소 주문이 있나요?", "{price}"),
    ("예약이 필요한가요?", "인원이 많거나 주말이라면 +886 7 330 8050으로 전화하시거나 Instagram @novawhisky로 DM 주세요."),
    ("한국어로 주문할 수 있나요?", "{language}"),
    ("카드 결제가 되나요?", "네. {payment} 모두 가능합니다."),
    ("테이스팅 행사가 있나요?", "네. 수입사, 브랜드 앰배서더와 함께 소규모 테이스팅을 비정기적으로 엽니다. 일정과 신청 방법은 공식 Instagram, Facebook, Threads에서 알려 드립니다."),
    ("Highlander Inn Takao와 같은 가게인가요?", "네. 高雄高地人小酒館(Highlander Inn Takao)는 2026년 4월 Nova Whisky Bar(新星威士忌酒館)로 이름을 바꿨습니다."),
    ("醉俠(The Drunken Master)와는 어떤 관계인가요?", "Nova는 醉俠 The Drunken Master 패밀리에 속하며, 가오슝에서 건설 중인 南曜蒸餾所 NOVA Distillery와 같은 팀입니다."),
],
}

# 文章清單（之後每篇品飲紀錄新增一筆）
ARTICLES = [
    dict(url="https://zerg1129.github.io/nova-GM-Old-Connoisseurs-Choice-/",
         title="Gordon & MacPhail Connoisseurs Choice 老年份四支：Dallas Dhu、Glen Albyn、Ardbeg、Port Ellen",
         summary="四支 Connoisseurs Choice 老年份單一麥芽，搭配各自酒廠的歷史與品飲紀錄。"),
    dict(url="https://zerg1129.github.io/nova-knowledge/",
         title="一篇看懂橡木桶如何改變威士忌",
         summary="美洲橡木、歐洲橡木、風乾與烘烤，如何一路影響杯中的風味。新手友善的入門指南。"),
]

# 站內品飲紀錄（四語，新的放最上面）。網址：journal/SLUG/、en/journal/SLUG/、ja/journal/SLUG/、ko/journal/SLUG/
# img：assets/ 裡的照片檔名前綴，需有 -720 與 -1080 的 .jpg／.webp（直式 1080×1350）
SERIES = {"zh": "座標 22.6°N｜新星亮這杯", "en": "22.6°N | Nova in the Glass",
          "ja": "22.6°N | Nova in the Glass", "ko": "22.6°N | Nova in the Glass"}
POST_UI = {
    "zh": dict(crumb="文章", by="醉郭", notes_h="品飲紀錄",
               closing="這杯在高雄苓雅的 Nova Whisky Bar 新星威士忌酒館喝得到，數量有限，以現場為準。"),
    "en": dict(crumb="Journal", by="Drunken Kuo", notes_h="Tasting notes",
               closing="You can drink this one at Nova Whisky Bar in Lingya District, Kaohsiung. Stock is limited — ask at the bar."),
    "ja": dict(crumb="記事", by="醉郭（Drunken Kuo）", notes_h="テイスティングノート",
               closing="このウイスキーは高雄・苓雅区の Nova Whisky Bar でお飲みいただけます。数量限定のため、在庫は店頭でご確認ください。"),
    "ko": dict(crumb="글", by="醉郭 (Drunken Kuo)", notes_h="테이스팅 노트",
               closing="이 위스키는 가오슝 링야구의 Nova Whisky Bar에서 맛보실 수 있습니다. 수량이 한정되어 있으니 재고는 매장에서 확인해 주세요."),
}
POSTS = [dict(
    slug="deanston-15-burgundy-cask-finish", date="2027-01-02", img="deanston-15-burgundy",
    about="Deanston 15 Years Old, finished in Burgundy red wine casks, Highland Single Malt Scotch Whisky",
    text={
        "zh": dict(
            title="Deanston 15 年 Burgundy Cask Finish（勃根地紅酒桶）",
            lead="換上格紋新包裝的汀士頓 15 年，波本桶熟成後，再以勃根地紅酒桶過桶最長三年。",
            desc="Deanston 汀士頓 15 年勃根地紅酒桶：高地單一麥芽蘇格蘭威士忌，波本桶熟成後再以勃根地紅酒桶過桶最長三年，2026 年 12 月台灣首發，700ml，40%。在高雄 Nova Whisky Bar 喝得到。",
            summary="前身是 1785 年棉紡織廠的高地酒廠，2026 年滿 60 週年。波本桶熟成後再以勃根地紅酒桶過桶最長三年，2026 年 12 月台灣首發，40%。",
            alt="Deanston 汀士頓 15 年勃根地紅酒桶威士忌，放在木桌上，背景是 Nova Whisky Bar 的酒櫃",
            fig="新包裝酒標，紅、藍、橘交錯的格紋色帶。",
            info=[("酒廠", "Deanston Distillery 汀士頓（蘇格蘭高地）"),
                  ("類型", "Highland Single Malt Scotch Whisky（高地單一麥芽蘇格蘭威士忌）"),
                  ("酒齡", "15 年"),
                  ("上市", "2026 年 12 月，台灣首發"),
                  ("桶型", "波本桶熟成，再以勃根地紅酒桶過桶（最長三年）"),
                  ("容量", "700ml"),
                  ("酒精度", "40%")],
            body=["新的一年，又是全新的開始。",
                  "就用這瓶新包裝的 Deanston 汀士頓 15 年開始吧！",
                  "新酒標換上紅、藍、橘交錯的格紋色帶，而汀士頓的前身，正是一間成立於 1785 年的棉紡織廠，直到 1966 年才改建成威士忌酒廠。",
                  "2026 年剛滿 60 週年的汀士頓，在 12 月推出了這瓶 15 年勃根地紅酒桶威士忌，先在波本桶熟成，再過桶最長三年。",
                  "聞起來是輕盈甜美的柑橘、李子與瓜果香氣，覆盆子、櫻桃和紫色花香點綴其中，伴隨柔和的奶油、堅果與辛香料氣息，明亮又耐聞。",
                  "入口輕柔乾淨，帶點梅李蜜餞的鹹甜與莓果的酸甜，熟悉的柑橘、蜂蜜與奶油依然是主角。有趣的是，在嘴裡多含一下，尾韻還能感受到汀士頓招牌的蠟質感。",
                  "換了新包裝，裡頭還是那個熟悉的汀士頓。",
                  "如果你想試試紅酒桶威士忌，又不喜歡太重的木質與單寧感，這杯很適合你。",
                  "新的一年，跟熟悉的老朋友們來 Nova 認識新朋友吧！"],
            notes=[("酒色", "橘黃色"),
                   ("香氣", "輕盈甜美的柑橘、李子和瓜果甜香先散發出來，接著是覆盆子、櫻桃和紅色莓果的果酸甜香，中段是滑順的奶油感、紫色花香、堅果和些微香草，後段是木質、些微肉桂、豆蔻與辛香料"),
                   ("口感", "輕柔。剛入口有梅李蜜餞鹹甜感、莓果果酸甜味、柑橘、李子、奶油、花蜜、堅果、木質、皮革與胡椒"),
                   ("尾韻", "中等。覆盆子、櫻桃、柑橘、李子、蜂蜜、堅果、木質、些微草本、蠟質感與辛香料")]),
        "en": dict(
            title="Deanston 15 Years Old Burgundy Cask Finish",
            lead="Deanston 15 in its new tartan look: matured in bourbon casks, then finished for up to three years in Burgundy red wine casks.",
            desc="Deanston 15 Years Old Burgundy Cask Finish: a Highland single malt matured in bourbon casks and finished for up to three years in Burgundy red wine casks. Launched first in Taiwan in December 2026. 700ml, 40% ABV. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="From a Highland distillery that began as a cotton mill in 1785 and turned 60 in 2026. Matured in bourbon casks, finished for up to three years in Burgundy red wine casks, launched first in Taiwan, 40%.",
            alt="A bottle of Deanston 15 Years Old Burgundy Cask Finish on a wooden table, with the back bar of Nova Whisky Bar behind it",
            fig="The new label, with crossing bands of red, blue and orange tartan.",
            info=[("Distillery", "Deanston Distillery (Highlands, Scotland)"),
                  ("Type", "Highland Single Malt Scotch Whisky"),
                  ("Age", "15 years"),
                  ("Released", "December 2026, launched first in Taiwan"),
                  ("Cask", "Bourbon casks, finished in Burgundy red wine casks (up to three years)"),
                  ("Volume", "700ml"),
                  ("ABV", "40%")],
            body=["A new year, and a fresh start.",
                  "Let's begin it with Deanston 15 in its new look.",
                  "The new label wears crossing bands of red, blue and orange tartan. That suits Deanston, which began in 1785 as a cotton mill and only became a whisky distillery in 1966.",
                  "Deanston turned 60 in 2026, and that December it released this 15 Years Old: matured in bourbon casks, then finished for up to three years in Burgundy red wine casks.",
                  "The nose is light and sweet with citrus, plum and melon, dotted with raspberry, cherry and purple flowers. Soft butter, nuts and spices sit alongside. It's bright, and easy to keep going back to.",
                  "On the palate it's soft and clean, with savoury-sweet preserved plum and the tart sweetness of berries, while the familiar citrus, honey and butter still lead. Hold it in your mouth a little longer and Deanston's signature waxiness comes through on the finish.",
                  "The label is new. What's inside is still the Deanston we know.",
                  "If you're curious about red wine casks but don't enjoy heavy oak and tannin, this one is for you.",
                  "This year, bring your old friends to Nova and meet a new one!"],
            notes=[("Colour", "Orange-yellow"),
                   ("Nose", "Opens with light, sweet citrus, plum and melon, then the tart sweetness of raspberry, cherry and red berries. Smooth butter, purple flowers, nuts and a little vanilla in the middle, with wood, a hint of cinnamon, cardamom and spices towards the end"),
                   ("Palate", "Soft. Savoury-sweet preserved plum, tart-sweet berries, citrus, plum, butter, floral honey, nuts, wood, leather and pepper"),
                   ("Finish", "Medium. Raspberry, cherry, citrus, plum, honey, nuts, wood, light herbs, waxiness and spices")]),
        "ja": dict(
            title="Deanston 15年 Burgundy Cask Finish",
            lead="タータン柄の新パッケージをまとったDeanston 15年。バーボン樽で熟成後、Burgundyの赤ワイン樽で最長3年フィニッシュしています。",
            desc="Deanston（ディーンストン）15年 Burgundy Cask Finish。バーボン樽で熟成後、Burgundyの赤ワイン樽で最長3年フィニッシュしたハイランドのシングルモルト。2026年12月に台湾で先行発売。700ml、40%。高雄の Nova Whisky Bar で味わえます。",
            summary="1785年創業の綿紡績工場を前身とし、2026年に60周年を迎えたハイランドの蒸溜所。バーボン樽で熟成後、Burgundyの赤ワイン樽で最長3年フィニッシュ。2026年12月に台湾で先行発売、40%。",
            alt="木のテーブルに置かれたDeanston 15年 Burgundy Cask Finish。背景はNova Whisky Barのボトル棚",
            fig="赤・青・オレンジのタータン柄が交差する新ラベル。",
            info=[("蒸溜所", "Deanston Distillery（ディーンストン、スコットランド・ハイランド）"),
                  ("タイプ", "Highland Single Malt Scotch Whisky（ハイランド シングルモルト スコッチウイスキー）"),
                  ("熟成年数", "15年"),
                  ("発売", "2026年12月、台湾で先行発売"),
                  ("樽", "バーボン樽で熟成後、Burgundyの赤ワイン樽でフィニッシュ（最長3年）"),
                  ("容量", "700ml"),
                  ("アルコール度数", "40%")],
            body=["新しい年、また新しい始まりです。",
                  "最初の一杯は、新パッケージのDeanston 15年にしませんか。",
                  "新ラベルには、赤・青・オレンジのタータン柄が交差しています。Deanstonの前身は、1785年創業の綿紡績工場。ウイスキーの蒸溜所に生まれ変わったのは、1966年のことでした。",
                  "2026年に60周年を迎えたDeanstonが、その12月に発売したのがこの15年です。バーボン樽で熟成した後、Burgundyの赤ワイン樽で最長3年フィニッシュしています。",
                  "香りは、軽やかで甘い柑橘、プラム、メロン。そこにラズベリー、チェリー、紫の花が彩りを添え、やわらかなバター、ナッツ、スパイスが続きます。明るく、いつまでも嗅いでいたくなる香りです。",
                  "口当たりはやさしく、すっきり。干し梅のような甘じょっぱさとベリーの甘酸っぱさがありつつ、主役はやはり、おなじみの柑橘と蜂蜜、バターです。少し長めに口に含むと、余韻にDeanstonらしいワックス感も現れます。",
                  "装いは新しくなっても、中身はおなじみのDeanstonです。",
                  "赤ワイン樽のウイスキーを試してみたいけれど、強い木質感やタンニンは苦手。そんな方にぴったりの一杯です。",
                  "今年は、気心の知れた友人と一緒に、Novaで新しい友人に出会いませんか。"],
            notes=[("色", "オレンジがかった黄色"),
                   ("香り", "まず、軽やかで甘い柑橘、プラム、メロン。続いてラズベリー、チェリー、赤いベリーの甘酸っぱい香り。中盤になめらかなバター、紫の花、ナッツ、かすかなバニラ。後半にウッディさ、ほのかなシナモン、カルダモン、スパイス"),
                   ("味わい", "やさしい口当たり。干し梅のような甘じょっぱさ、ベリーの甘酸っぱさ、柑橘、プラム、バター、花の蜜、ナッツ、ウッディさ、レザー、胡椒"),
                   ("余韻", "中程度。ラズベリー、チェリー、柑橘、プラム、蜂蜜、ナッツ、ウッディさ、かすかなハーブ、ワックス感、スパイス")]),
        "ko": dict(
            title="Deanston 15년 Burgundy Cask Finish",
            lead="타탄 무늬의 새 패키지로 돌아온 Deanston 15년. 버번 캐스크 숙성 후 Burgundy 레드 와인 캐스크에서 최장 3년간 피니시했습니다.",
            desc="Deanston(딘스톤) 15년 Burgundy Cask Finish. 버번 캐스크에서 숙성한 뒤 Burgundy 레드 와인 캐스크에서 최장 3년간 피니시한 하이랜드 싱글몰트 스카치위스키로, 2026년 12월 대만에서 처음 출시되었습니다. 700ml, 40%. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="1785년 면방직 공장에서 출발해 2026년에 60주년을 맞은 하이랜드 증류소. 버번 캐스크 숙성 후 Burgundy 레드 와인 캐스크에서 최장 3년간 피니시, 2026년 12월 대만 최초 출시, 40%.",
            alt="나무 테이블 위에 놓인 Deanston 15년 Burgundy Cask Finish, 뒤로 보이는 Nova Whisky Bar의 위스키 선반",
            fig="빨강, 파랑, 주황의 타탄 띠가 교차하는 새 라벨.",
            info=[("증류소", "Deanston Distillery (딘스톤, 스코틀랜드 하이랜드)"),
                  ("유형", "Highland Single Malt Scotch Whisky (하이랜드 싱글몰트 스카치위스키)"),
                  ("숙성", "15년"),
                  ("출시", "2026년 12월, 대만 최초 출시"),
                  ("캐스크", "버번 캐스크 숙성 후 Burgundy 레드 와인 캐스크 피니시 (최장 3년)"),
                  ("용량", "700ml"),
                  ("도수", "40%")],
            body=["새해, 다시 새로운 시작입니다.",
                  "그 첫 잔은 새 패키지의 Deanston 15년으로 시작해 볼까요?",
                  "새 라벨에는 빨강, 파랑, 주황의 타탄 띠가 교차합니다. Deanston의 전신은 1785년에 세워진 면방직 공장으로, 1966년에 이르러서야 위스키 증류소로 탈바꿈했습니다.",
                  "2026년에 60주년을 맞은 Deanston은 그해 12월 이 15년을 선보였습니다. 버번 캐스크에서 숙성한 뒤 Burgundy 레드 와인 캐스크에서 최장 3년간 피니시한 위스키입니다.",
                  "향은 가볍고 달콤한 시트러스와 자두, 멜론으로 시작해 라즈베리와 체리, 보랏빛 꽃향기가 사이사이를 수놓습니다. 부드러운 버터와 견과류, 향신료가 어우러져 밝으면서도 자꾸 맡고 싶어지는 향입니다.",
                  "입안에서는 부드럽고 깔끔합니다. 매실 절임의 달콤짭짤함과 베리의 새콤달콤함이 스치지만, 주인공은 여전히 친숙한 시트러스와 꿀, 버터입니다. 입안에 조금 더 머금고 있으면 피니시에서 Deanston 특유의 왁시함도 느껴집니다.",
                  "패키지는 달라졌지만, 속은 익숙한 그 Deanston입니다.",
                  "레드 와인 캐스크 위스키가 궁금하지만 무거운 나무 향과 타닌은 부담스러우셨다면, 이 한 잔이 잘 맞을 거예요.",
                  "새해에는 오랜 친구와 함께 Nova에서 새 친구를 만나보세요!"],
            notes=[("색", "주황빛이 도는 노란색"),
                   ("향", "처음에는 가볍고 달콤한 시트러스, 자두, 멜론, 이어서 라즈베리, 체리, 붉은 베리의 새콤달콤한 향. 중반에는 매끄러운 버터, 보랏빛 꽃, 견과류, 약간의 바닐라. 후반에는 나무, 은은한 시나몬, 카다멈, 향신료"),
                   ("맛", "부드러움. 매실 절임의 달콤짭짤함, 베리의 새콤달콤함, 시트러스, 자두, 버터, 꽃꿀, 견과류, 나무, 가죽, 후추"),
                   ("피니시", "중간 길이. 라즈베리, 체리, 시트러스, 자두, 꿀, 견과류, 나무, 약간의 허브, 왁시함, 향신료")]),
    },
), dict(
    slug="ballantines-30-very-old-1980s", date="2026-12-31", img="ballantines-30-1980s",
    about="Ballantine's 30 Years Old Very Old Scotch Whisky, 1980s bottling, Italian import (Spirit S.p.A., Genova), Blended Scotch Whisky by George Ballantine & Son",
    text={
        "zh": dict(
            title="Ballantine's 30 年 Very Old Scotch Whisky（1980 年代舊版）",
            lead="大約 1980 年代初期裝瓶的百齡罈 30 年，酒標上寫著「全人類的朋友」。",
            desc="Ballantine's 百齡罈 30 年 Very Old Scotch Whisky 舊版：約 1980 年代初期裝瓶（推估）的調和式蘇格蘭威士忌，義大利進口版（Spirit S.p.A., Genova），750ml，43%。Ballantine's 將在 2027 年迎向品牌 200 週年。在高雄 Nova Whisky Bar 喝得到。",
            summary="2027 年迎向品牌 200 週年的百齡罈。約 1980 年代初期裝瓶的 30 年調和式蘇格蘭威士忌，綠瓶舊版、義大利進口，43%。",
            alt="Ballantine's 百齡罈 30 年舊版綠色酒瓶，米白色酒標上有彩色紋章與紅字 30 Years Old，放在木桌上，背景是 Nova Whisky Bar 的酒架",
            fig="綠瓶舊版，義大利進口。",
            info=[("品牌", "Ballantine's 百齡罈（George Ballantine & Son）"),
                  ("類型", "Blended Scotch Whisky（調和式蘇格蘭威士忌）"),
                  ("酒齡", "30 年"),
                  ("裝瓶", "約 1980 年代初期（推估）"),
                  ("裝瓶地", "Dumbarton, Scotland"),
                  ("版本", "義大利進口版（Spirit S.p.A., Genova）"),
                  ("容量", "750ml"),
                  ("酒精度", "43%")],
            body=["上次聊到 Glentauchers 在 2027 年滿 130 週年，大家熟悉的 Ballantine's 百齡罈，同一年則要迎向品牌 200 週年。",
                  "2026 年最後一天喝這瓶很應景。紋章下寫著「Amicus Humani Generis」，意思是「全人類的朋友」，很適合找朋友一起喝。",
                  "一個人跨年也沒關係，台灣品牌大使常笑稱它台語諧音叫「包你賺」，來 Nova 點一杯，祝福自己新的一年賺大錢。",
                  "這瓶百齡罈 30 年大約是 1980 年代初期裝瓶，至今已經四十多年。",
                  "聞起來先是淡淡的燻烤氣息與鹹甜蜜餞，接著是杏桃、莓果與西洋梨，然後帶出麥芽、花蜜、奶油和香草的甜美香氣。",
                  "入口柔順，深色莓果和李子裡帶點鹹奶油、薄荷與茶香，中等偏長的尾韻留下細緻的煙燻烏梅、蜜糖和堅果。",
                  "2026 年的最後一個夜晚，無論是與朋友相聚，還是享受一個人的時光，都希望大家能為這一年畫下美好的句點。",
                  "先預祝大家 2027 新年快樂，新的一年「包你賺」！"],
            notes=[("酒色", "琥珀色"),
                   ("香氣", "前段先散發些許燻烤氣息和蜜餞鹹甜香，接著是杏桃、莓果、柑橘和西洋梨，中段是麥芽、花蜜、奶油和香草，後段是木質、豆蔻、椰子與胡椒"),
                   ("口感", "柔順。剛入口有些微煙燻、深色莓果、柑橘、李子、麥芽、鹹奶油、薄荷和茶香"),
                   ("尾韻", "中等偏長。細緻的煙燻烏梅、莓果、柑橘、李子、麥芽、蜜糖糖漿、堅果、甜薄荷和辛香料")]),
        "en": dict(
            title="Ballantine's 30 Years Old Very Old Scotch Whisky (1980s bottling)",
            lead="A Ballantine's 30 from around the early 1980s, with \"a friend to all mankind\" written on its label.",
            desc="An older bottling of Ballantine's 30 Years Old Very Old Scotch Whisky: a blended Scotch bottled around the early 1980s (estimated) and imported to Italy by Spirit S.p.A., Genova. 750ml, 43% ABV. Ballantine's turns 200 in 2027. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="Ballantine's turns 200 in 2027. This 30-year-old blended Scotch is an older green-glass bottling from around the early 1980s, imported to Italy, 43%.",
            alt="Older green-glass bottle of Ballantine's 30 Years Old with a cream label, a coloured coat of arms and red lettering, on a wooden table in front of the shelves at Nova Whisky Bar",
            fig="An older green-glass bottling, imported to Italy.",
            info=[("Brand", "Ballantine's (George Ballantine & Son)"),
                  ("Type", "Blended Scotch Whisky"),
                  ("Age", "30 years"),
                  ("Bottled", "Around the early 1980s (estimated)"),
                  ("Bottled at", "Dumbarton, Scotland"),
                  ("Version", "Italian import (Spirit S.p.A., Genova)"),
                  ("Volume", "750ml"),
                  ("ABV", "43%")],
            body=["Last time, we talked about Glentauchers turning 130 in 2027. The familiar Ballantine's has an even bigger birthday that year: the brand turns 200.",
                  "It's a fitting bottle for the last day of 2026. Beneath the coat of arms on the label are the words \"Amicus Humani Generis\", a friend to all mankind, so it's a good one to share with friends.",
                  "Seeing in the new year on your own is fine too. Taiwan's brand ambassador likes to joke that the name sounds like \"包你賺\", Taiwanese for \"you're sure to make money\". Come to Nova, order a glass and wish yourself a prosperous year.",
                  "This Ballantine's 30 Years Old was bottled around the early 1980s, more than forty years ago.",
                  "The nose opens with light toasted smoke and savoury-sweet preserved fruit, followed by apricot, berries and pear, then the sweetness of malt, floral honey, butter and vanilla.",
                  "It's smooth on the palate, with a touch of salted butter, mint and tea among the dark berries and plum. The medium-long finish leaves delicate smoked plum, honey and nuts.",
                  "Whether you spend the last night of 2026 with friends or enjoy some time to yourself, we hope it brings your year to a lovely close.",
                  "Happy New Year, and may 2027 be sure to make you money!"],
            notes=[("Colour", "Amber"),
                   ("Nose", "Opens with light toasted smoke and savoury-sweet preserved fruit, then apricot, berries, citrus and pear. Malt, floral honey, butter and vanilla in the middle, with wood, cardamom, coconut and pepper towards the end"),
                   ("Palate", "Smooth. Light smoke, dark berries, citrus, plum, malt, salted butter, mint and tea"),
                   ("Finish", "Medium-long. Delicate smoked plum, berries, citrus, plum, malt, honey syrup, nuts, sweet mint and spices")]),
        "ja": dict(
            title="Ballantine's 30年 Very Old Scotch Whisky（1980年代の旧ボトル）",
            lead="1980年代初頭の瓶詰めと思われるBallantine's 30年。ラベルには「全人類の友」と記されています。",
            desc="Ballantine's（バランタイン）30年 Very Old Scotch Whiskyの旧ボトル。1980年代初頭の瓶詰め（推定）のブレンデッドスコッチで、イタリア輸入品（Spirit S.p.A., Genova）、750ml、43%。Ballantine'sは2027年にブランド200周年を迎えます。高雄の Nova Whisky Bar で味わえます。",
            summary="2027年にブランド200周年を迎えるBallantine's。1980年代初頭の瓶詰めと思われる30年のブレンデッドスコッチ、グリーンボトルの旧ボトル、イタリア輸入品、43%。",
            alt="Ballantine's 30年の旧ボトル。緑色の瓶に、彩色の紋章と赤い 30 Years Old の文字が入った生成りのラベル。木のテーブルの上、背景は Nova Whisky Bar のボトル棚",
            fig="グリーンボトルの旧ボトル、イタリア輸入品。",
            info=[("ブランド", "Ballantine's（バランタイン、George Ballantine & Son）"),
                  ("タイプ", "Blended Scotch Whisky（ブレンデッド スコッチウイスキー）"),
                  ("熟成年数", "30年"),
                  ("瓶詰め", "1980年代初頭（推定）"),
                  ("瓶詰め地", "Dumbarton, Scotland"),
                  ("仕様", "イタリア輸入品（Spirit S.p.A., Genova）"),
                  ("容量", "750ml"),
                  ("アルコール度数", "43%")],
            body=["前回は、2027年に130周年を迎えるGlentauchersの話をしました。おなじみのBallantine'sは、同じ年にブランド200周年を迎えます。",
                  "2026年最後の日にふさわしい一本です。ラベルの紋章の下には、ラテン語で「Amicus Humani Generis」、「全人類の友」と記されています。友人と一緒に飲むのにぴったりです。",
                  "ひとりの年越しも大丈夫。台湾のブランドアンバサダーは、名前が台湾語の「包你賺（必ず儲かる）」に聞こえるとよく冗談を言います。Novaで一杯頼んで、新しい年の金運を願ってみてください。",
                  "このBallantine's 30年は1980年代初頭の瓶詰めと思われ、それからもう40年以上が経ちました。",
                  "香りはまず、ほのかな燻香と甘じょっぱい蜜漬け果実。続いて杏、ベリー、洋梨、そしてモルト、花の蜜、バター、バニラの甘い香りが広がります。",
                  "口当たりはなめらか。濃い色のベリーとプラムの中に、塩バター、ミント、お茶がほのかに香ります。やや長めの余韻には、繊細な燻した梅、蜂蜜、ナッツが残ります。",
                  "2026年最後の夜、友人と過ごす方も、ひとりの時間を楽しむ方も、よい一年の締めくくりとなりますように。",
                  "どうぞよいお年を。2027年は「包你賺」！"],
            notes=[("色", "琥珀色"),
                   ("香り", "まず、ほのかな燻香と甘じょっぱい蜜漬け果実。続いて杏、ベリー、柑橘、洋梨。中盤にモルト、花の蜜、バター、バニラ。後半にウッディさ、カルダモン、ココナッツ、胡椒"),
                   ("味わい", "なめらか。かすかなスモーク、濃い色のベリー、柑橘、プラム、モルト、塩バター、ミント、お茶"),
                   ("余韻", "やや長め。繊細な燻した梅、ベリー、柑橘、プラム、モルト、蜂蜜シロップ、ナッツ、甘いミント、スパイス")]),
        "ko": dict(
            title="Ballantine's 30년 Very Old Scotch Whisky (1980년대 구형)",
            lead="1980년대 초에 병입된 것으로 보이는 Ballantine's 30년. 라벨에는 '온 인류의 친구'라는 말이 적혀 있습니다.",
            desc="Ballantine's(발렌타인) 30년 Very Old Scotch Whisky 구형 보틀. 1980년대 초에 병입된 것으로 추정되는 블렌디드 스카치위스키로, 이탈리아 수입판(Spirit S.p.A., Genova), 750ml, 43%입니다. Ballantine's는 2027년에 브랜드 200주년을 맞습니다. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="2027년에 브랜드 200주년을 맞는 Ballantine's. 1980년대 초에 병입된 것으로 보이는 30년 블렌디드 스카치위스키, 그린 보틀 구형, 이탈리아 수입판, 43%.",
            alt="Ballantine's 30년 구형 그린 보틀. 채색 문장과 빨간색 30 Years Old 글자가 있는 미색 라벨, 나무 테이블 위에 놓여 있고 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="그린 보틀 구형, 이탈리아 수입판.",
            info=[("브랜드", "Ballantine's (발렌타인, George Ballantine & Son)"),
                  ("유형", "Blended Scotch Whisky (블렌디드 스카치위스키)"),
                  ("숙성", "30년"),
                  ("병입", "1980년대 초 (추정)"),
                  ("병입지", "Dumbarton, Scotland"),
                  ("버전", "이탈리아 수입판 (Spirit S.p.A., Genova)"),
                  ("용량", "750ml"),
                  ("도수", "43%")],
            body=["지난번에는 2027년에 130주년을 맞는 Glentauchers 이야기를 했는데요, 우리에게 친숙한 Ballantine's는 같은 해에 브랜드 200주년을 맞습니다.",
                  "2026년의 마지막 날에 참 잘 어울리는 한 병입니다. 라벨의 문장(紋章) 아래에는 'Amicus Humani Generis', '온 인류의 친구'라는 뜻의 라틴어가 적혀 있어 친구와 함께 마시기 좋습니다.",
                  "혼자 새해를 맞아도 괜찮습니다. 대만의 브랜드 앰배서더는 이 이름이 대만어 '包你賺(꼭 돈 번다)'처럼 들린다고 농담하곤 해요. Nova에서 한 잔 주문하고, 새해에는 돈 많이 벌라고 스스로에게 빌어 주세요.",
                  "이 Ballantine's 30년은 1980년대 초에 병입된 것으로 보이며, 그로부터 벌써 40년이 넘게 흘렀습니다.",
                  "처음에는 은은한 훈연 향과 달콤짭짤한 절임 과일, 이어서 살구와 베리, 서양배가 느껴지고, 몰트와 꽃꿀, 버터, 바닐라의 달콤한 향이 뒤따릅니다.",
                  "입안에서는 부드럽습니다. 짙은 베리와 자두 사이로 가염 버터, 민트, 차의 향이 살짝 스치고, 중간보다 조금 긴 피니시에는 섬세한 훈제 매실과 꿀, 견과류가 남습니다.",
                  "2026년의 마지막 밤, 친구와 함께하든 혼자만의 시간을 즐기든, 한 해를 아름답게 마무리하시길 바랍니다.",
                  "2027년 새해 복 많이 받으세요. 새해에는 '包你賺'!"],
            notes=[("색", "호박색"),
                   ("향", "처음에는 은은한 훈연 향과 달콤짭짤한 절임 과일, 이어서 살구, 베리, 시트러스, 서양배. 중반에는 몰트, 꽃꿀, 버터, 바닐라. 후반에는 나무, 카다멈, 코코넛, 후추"),
                   ("맛", "부드러움. 옅은 스모크, 짙은 베리, 시트러스, 자두, 몰트, 가염 버터, 민트, 차"),
                   ("피니시", "중간보다 조금 긴 편. 섬세한 훈제 매실, 베리, 시트러스, 자두, 몰트, 꿀 시럽, 견과류, 달콤한 민트, 향신료")]),
    },
), dict(
    slug="glentauchers-1993-27-gordon-macphail-2635", date="2026-12-26", img="glentauchers-1993-2635",
    about="Gordon & MacPhail Connoisseurs Choice Cask Strength Glentauchers 1993 27 Years Old, First Fill Sherry Puncheon #2635, Speyside Single Malt Scotch Whisky",
    text={
        "zh": dict(
            title="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27 年",
            lead="酒廠復產隔年蒸餾的 Glentauchers，在首次裝填雪莉桶裡度過了 27 年。",
            desc="Gordon & MacPhail Connoisseurs Choice Glentauchers 27 年：1993 年蒸餾、2021 年 2 月 22 日裝瓶的斯佩賽單一麥芽單桶，First Fill Sherry Puncheon #2635，600 瓶，原酒強度 54.3%。Glentauchers 創立於 1897 年，是 Ballantine's 百齡罈的原酒之一。在高雄 Nova Whisky Bar 喝得到。",
            summary="1897 年創立、藏身在百齡罈裡的斯佩賽酒廠。復產隔年 1993 年蒸餾，首次裝填雪莉桶 #2635 熟成 27 年，54.3%，600 瓶。",
            alt="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27 年酒瓶，白色酒標與金色雄鹿圓徽，放在木桌上，背景是 Nova Whisky Bar 的酒架",
            fig="Connoisseurs Choice 原酒強度系列，First Fill Sherry Puncheon，Cask No. 2635。",
            info=[("酒廠", "Glentauchers Distillery（蘇格蘭斯佩賽）"), ("類型", "Single Malt Scotch Whisky（單一麥芽蘇格蘭威士忌）"), ("裝瓶商", "Gordon & MacPhail（獨立裝瓶）"),
                  ("系列", "Connoisseurs Choice Cask Strength"), ("酒齡", "27 年"), ("蒸餾", "1993"),
                  ("裝瓶", "2021/02/22"), ("桶型", "First Fill Sherry Puncheon（首次裝填雪莉桶）"), ("桶號", "#2635"),
                  ("瓶數", "600 瓶"), ("容量", "700ml"), ("酒精度", "54.3%"),
                  ("其他", "Non-chill Filtered（非冷凝過濾）、Natural Colour（自然酒色）")],
            body=["再過幾天就要迎接 2027 年，有好幾間蘇格蘭酒廠也即將迎來 130 週年。",
                  "1897 年正好是維多利亞女王登基 60 週年，當時法國葡萄園早已遭根瘤蚜蟲害重創、白蘭地短缺，蘇格蘭威士忌迎來建廠狂潮；沒想到隔年就爆發「帕蒂森危機（Pattison Crisis）」，讓不少新酒廠陷入困境。",
                  "Glentauchers 酒廠在 1897 年由 James Buchanan 與 W.P. Lowrie 共同創立，以供應調和威士忌原酒為主，也順利度過了這場危機。",
                  "如今大家熟悉的 Ballantine's 百齡罈裡，就有它的身影。它本身帶有輕盈明亮的果香，但官方單一麥芽並不多見，大多在獨立裝瓶商（IB）的作品中遇見。",
                  "這座酒廠曾在 1985 年一度停產，直到 1992 年才恢復生產。而這瓶由 Gordon & MacPhail 裝瓶的單桶，正是復廠隔年 1993 年蒸餾的原酒，在首次裝填雪莉桶中度過了 27 年。",
                  "柔和的莓果與柑橘交織太妃糖、榛果巧克力與淡淡的皮革氣息，入口圓潤鹹甜；尾韻帶著無花果乾、菸草與溫潤辛香料，是非常舒服的老雪莉桶果甜與木質感。",
                  "這幾天高雄天氣轉冷了，正適合這樣甜美溫潤的老雪莉桶。不妨趁著 2026 年倒數，找一晚來 Nova 喝一杯 Glentauchers 吧！"],
            notes=[("品飲日期", "2026/12/26 21:21"),
                   ("酒色", "深琥珀色"),
                   ("香氣", "柔和的櫻桃和黑醋栗這類莓果果香、柑橘和些微瓜果甜香，接著是甜美的太妃糖、榛果巧克力、核桃和香草，後段是木質、丁香、皮革、些微雪茄葉和辛香料"),
                   ("口感", "柔順口感。剛入口有柑橘、莓果、深色漿果、果乾、鹹甜感、太妃糖、巧克力、咖啡、香草、木質、豆蔻與辛香料，整體圓潤甜美有層次"),
                   ("尾韻", "中等細長尾韻。莓果、覆盆子、無花果乾、巧克力、核桃、木質、丁香、菸草與胡椒，是很舒服的老雪莉桶果香甜味與木質感")]),
        "en": dict(
            title="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27 Years Old",
            lead="Distilled the year after Glentauchers came back to life, then left for 27 years in a first-fill sherry puncheon.",
            desc="Gordon & MacPhail Connoisseurs Choice Glentauchers 27 Years Old: a Speyside single malt distilled in 1993 and bottled on 22 February 2021 from first-fill sherry puncheon #2635. 600 bottles, cask strength 54.3% ABV. Founded in 1897, Glentauchers is one of the malts behind Ballantine's. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="A Speyside distillery founded in 1897 and best known through Ballantine's. Distilled in 1993, 27 years in first-fill sherry puncheon #2635, 54.3%, 600 bottles.",
            alt="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27 Years Old bottle with a white label and gold stag medallion, on a wooden table in front of the shelves at Nova Whisky Bar",
            fig="Connoisseurs Choice Cask Strength: First Fill Sherry Puncheon, Cask No. 2635.",
            info=[("Distillery", "Glentauchers Distillery (Speyside, Scotland)"), ("Type", "Single Malt Scotch Whisky"), ("Bottler", "Gordon & MacPhail (independent bottler)"),
                  ("Series", "Connoisseurs Choice Cask Strength"), ("Age", "27 years"), ("Distilled", "1993"),
                  ("Bottled", "22 February 2021"), ("Cask type", "First Fill Sherry Puncheon"), ("Cask number", "#2635"),
                  ("Bottles", "600"), ("Volume", "700ml"), ("ABV", "54.3%"),
                  ("Notes", "Non-chill filtered, natural colour")],
            body=["With 2027 just around the corner, several Scottish whisky distilleries are also preparing to celebrate their 130th anniversaries.",
                  "The year 1897 marked Queen Victoria's Diamond Jubilee, celebrating 60 years on the throne. By then, French vineyards had already been devastated by phylloxera, resulting in a shortage of brandy and helping fuel a remarkable distillery-building boom in Scotland. Yet just one year later, the Pattison Crisis struck, leaving many newly established distilleries in financial difficulty.",
                  "Glentauchers was founded in 1897 by James Buchanan and W.P. Lowrie. Established primarily to produce malt whisky for blending, the distillery successfully weathered the crisis.",
                  "Today, Glentauchers remains a component of the familiar Ballantine's blended Scotch whisky. Its distillery character is known for its light, bright fruitiness, yet official single malt releases are relatively uncommon. Independent bottlings remain one of the best ways to explore its individual character.",
                  "The distillery ceased production in 1985 and resumed operations in 1992. This single cask bottled by Gordon & MacPhail was distilled in 1993, just one year after production resumed, and spent 27 years maturing in a first-fill sherry puncheon.",
                  "Gentle berry and citrus aromas mingle with toffee, hazelnut chocolate and subtle hints of leather. The palate is rounded, with a lovely balance of sweetness and savoury notes. Dried figs, tobacco and warming spices linger on the finish, accompanied by the comforting fruit sweetness and mature oak character of a well-aged sherry cask whisky.",
                  "The evenings in Kaohsiung have grown noticeably cooler lately, and a sweet, mellow, well-aged sherried whisky feels particularly suited to this time of year.",
                  "As the final days of 2026 slip by, why not spend an evening at Nova with a glass of Glentauchers?"],
            notes=[("Tasted", "2026/12/26 21:21"),
                   ("Colour", "Deep amber"),
                   ("Nose", "Gentle aromas of cherries, blackcurrants and other berries, accompanied by citrus and a subtle sweetness reminiscent of melon. Sweet toffee, hazelnut chocolate, walnuts and vanilla gradually emerge, followed by oak, cloves, leather, hints of cigar leaves and spices."),
                   ("Palate", "Smooth in texture. The opening brings citrus, berries, dark berries and dried fruits, complemented by a pleasant interplay of sweet and savoury notes. Toffee, chocolate, coffee and vanilla follow, with oak, cardamom and spices adding further depth. Rounded, sweet and beautifully layered."),
                   ("Finish", "Medium in length, with a delicate, lingering character. Berries, raspberries, dried figs, chocolate, walnuts, oak, cloves, tobacco and pepper gradually unfold, leaving a particularly comforting combination of mature sherry-cask fruit sweetness and oak.")]),
        "ja": dict(
            title="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27年",
            lead="操業再開の翌年に蒸溜され、ファーストフィルのシェリーパンチョンで27年を過ごしたGlentauchers。",
            desc="Gordon & MacPhail Connoisseurs Choice Glentauchers 27年。1993年蒸溜、2021年2月22日瓶詰のスペイサイド シングルモルト。First Fill Sherry Puncheon #2635、600本、カスクストレングス54.3%。Glentauchersは1897年創業、Ballantine'sを支えるモルト原酒のひとつです。高雄の Nova Whisky Bar で味わえます。",
            summary="1897年創業、Ballantine'sを支えるスペイサイドの蒸溜所。操業再開の翌年1993年に蒸溜、ファーストフィル・シェリーパンチョン #2635 で27年熟成、54.3%、600本。",
            alt="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27年のボトル。白いラベルと金色の牡鹿のメダル。木のテーブルの上、背景は Nova Whisky Bar のボトル棚",
            fig="Connoisseurs Choice Cask Strength。First Fill Sherry Puncheon、Cask No. 2635。",
            info=[("蒸溜所", "Glentauchers Distillery（スコットランド・スペイサイド）"), ("タイプ", "Single Malt Scotch Whisky（シングルモルト スコッチウイスキー）"), ("ボトラー", "Gordon & MacPhail（インディペンデントボトラー）"),
                  ("シリーズ", "Connoisseurs Choice Cask Strength"), ("熟成年数", "27年"), ("蒸溜", "1993年"),
                  ("瓶詰め", "2021年2月22日"), ("樽", "First Fill Sherry Puncheon（ファーストフィル シェリーパンチョン）"), ("樽番号", "#2635"),
                  ("本数", "600本"), ("容量", "700ml"), ("アルコール度数", "54.3%"),
                  ("その他", "Non-chill Filtered（ノンチルフィルター）、Natural Colour（ノンカラー）")],
            body=["まもなく2027年を迎えます。スコットランドでは、創業130周年を迎えるウイスキー蒸溜所がいくつもあります。",
                  "1897年は、ヴィクトリア女王の即位60周年にあたる年でした。当時、フランスのブドウ畑はすでにフィロキセラ（ブドウネアブラムシ）の被害によって大きな打撃を受けており、ブランデーの供給不足を背景に、スコットランドではウイスキー蒸溜所の建設ブームが起こりました。",
                  "しかし、その翌年には「パティソン危機（Pattison Crisis）」が発生し、多くの新しい蒸溜所が経営難に陥りました。",
                  "Glentauchersは1897年、James BuchananとW.P. Lowrieによって共同設立された蒸溜所です。主にブレンデッドウイスキー向けのモルト原酒を生産し、この危機を乗り越えました。",
                  "現在でも、私たちに馴染み深いBallantine's（バランタイン）には、Glentauchersのモルト原酒が使われています。軽やかで明るいフルーティーな酒質が特徴ですが、オフィシャルのシングルモルトはあまり多くなく、主にインディペンデントボトラー（独立系瓶詰業者）のボトルを通して、その個性を楽しむことができます。",
                  "この蒸溜所は1985年に一度生産を休止し、1992年に操業を再開しました。今回ご紹介するGordon & MacPhailのシングルカスクは、その翌年の1993年に蒸溜された原酒を、ファーストフィルのシェリーパンチョンで27年間熟成させた一本です。",
                  "やわらかなベリーと柑橘の香りに、トフィー、ヘーゼルナッツチョコレート、ほのかなレザーのニュアンスが重なります。口当たりはまろやかで、甘みとほのかな塩気が心地よく調和します。",
                  "余韻にはドライイチジク、タバコの葉、温かみのあるスパイスが広がり、長期熟成のシェリー樽ならではの果実の甘みと落ち着いたオークの風味が続きます。",
                  "ここ数日、高雄もすっかり肌寒くなってきました。このような甘くまろやかな長期熟成のシェリーカスクウイスキーがよく似合う季節です。",
                  "2026年も残りわずか。年の瀬のひと晩を、NovaでGlentauchersの一杯とともに過ごしてみませんか。"],
            notes=[("テイスティング日", "2026/12/26 21:21"),
                   ("色", "濃い琥珀色"),
                   ("香り", "チェリーやカシスなどのやわらかなベリー系の果実香に、柑橘とほのかに甘いメロンのような香りが重なります。続いて甘いトフィー、ヘーゼルナッツチョコレート、クルミ、バニラが現れ、後半にはオーク、クローブ、レザー、ほのかな葉巻の葉とスパイスの香りが広がります。"),
                   ("味わい", "なめらかな口当たり。柑橘、ベリー類、黒系ベリー、ドライフルーツから始まり、甘みとほのかな塩気が心地よく調和します。続いてトフィー、チョコレート、コーヒー、バニラが広がり、オーク、カルダモン、スパイスが味わいに奥行きを与えます。全体的にまろやかで甘く、豊かな層を感じさせます。"),
                   ("余韻", "中程度の長さで、繊細に続く余韻。ベリー類、ラズベリー、ドライイチジク、チョコレート、クルミ、オーク、クローブ、タバコの葉、ペッパーが残ります。長期熟成のシェリー樽ならではの果実の甘みと、落ち着いたオークの風味が心地よく続きます。")]),
        "ko": dict(
            title="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27년",
            lead="생산을 재개한 이듬해에 증류해 퍼스트 필 셰리 펀천에서 27년을 보낸 Glentauchers.",
            desc="Gordon & MacPhail Connoisseurs Choice Glentauchers 27년. 1993년에 증류하고 2021년 2월 22일에 병입한 스페이사이드 싱글 몰트로, First Fill Sherry Puncheon #2635, 600병, 캐스크 스트렝스 54.3%입니다. 1897년에 설립된 Glentauchers는 Ballantine's를 이루는 몰트 원액 중 하나입니다. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="1897년에 설립되어 Ballantine's의 원액을 만들어 온 스페이사이드 증류소. 생산 재개 이듬해인 1993년 증류, 퍼스트 필 셰리 펀천 #2635에서 27년 숙성, 54.3%, 600병.",
            alt="Gordon & MacPhail Connoisseurs Choice Glentauchers 1993 27년 보틀. 흰색 라벨과 금색 수사슴 메달, 나무 테이블 위에 놓여 있고 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="Connoisseurs Choice Cask Strength. First Fill Sherry Puncheon, Cask No. 2635.",
            info=[("증류소", "Glentauchers Distillery (스코틀랜드 스페이사이드)"), ("유형", "Single Malt Scotch Whisky (싱글 몰트 스카치위스키)"), ("병입업체", "Gordon & MacPhail (독립 병입업체)"),
                  ("시리즈", "Connoisseurs Choice Cask Strength"), ("숙성", "27년"), ("증류", "1993년"),
                  ("병입", "2021년 2월 22일"), ("캐스크", "First Fill Sherry Puncheon (퍼스트 필 셰리 펀천)"), ("캐스크 번호", "#2635"),
                  ("병 수", "600병"), ("용량", "700ml"), ("도수", "54.3%"),
                  ("기타", "Non-chill Filtered (비냉각 여과), Natural Colour (무색소)")],
            body=["며칠 후면 2027년입니다. 스코틀랜드의 여러 위스키 증류소도 곧 창립 130주년을 맞이합니다.",
                  "1897년은 빅토리아 여왕 즉위 60주년이 되는 해였습니다. 당시 프랑스의 포도밭은 이미 필록세라(포도뿌리진디)의 피해로 큰 타격을 입었고, 브랜디 공급이 부족해지면서 스코틀랜드에서는 위스키 증류소 건설 붐이 일었습니다. 그러나 바로 이듬해 ‘패티슨 위기(Pattison Crisis)’가 발생하면서 많은 신생 증류소가 경영난에 빠졌습니다.",
                  "Glentauchers는 1897년 James Buchanan과 W.P. Lowrie가 공동으로 설립한 증류소입니다. 주로 블렌디드 위스키에 사용되는 원액을 생산하며 이 위기를 무사히 넘겼습니다.",
                  "오늘날 우리에게 익숙한 Ballantine's에도 Glentauchers의 몰트 위스키 원액이 사용됩니다. 증류소 특유의 가볍고 산뜻한 과일 향이 매력적이지만, 공식 싱글 몰트 제품은 많지 않아 주로 독립 병입업체(IB)의 제품을 통해 만나볼 수 있습니다.",
                  "Glentauchers는 1985년 한때 생산을 중단했다가 1992년에 다시 가동을 시작했습니다. 이번에 소개하는 Gordon & MacPhail의 싱글 캐스크는 생산 재개 이듬해인 1993년에 증류한 원액으로, 퍼스트 필 셰리 펀천에서 무려 27년을 보냈습니다.",
                  "부드러운 베리와 시트러스 향에 토피, 헤이즐넛 초콜릿, 은은한 가죽 향이 어우러집니다. 입안에서는 달콤함과 짭짤함이 조화를 이루며 부드럽고 둥글게 펼쳐집니다. 말린 무화과, 담뱃잎, 따스한 향신료의 여운과 함께 오랜 셰리 캐스크 숙성에서 오는 과일의 달콤함과 깊이 있는 오크 풍미가 편안하게 이어집니다.",
                  "요 며칠 가오슝의 날씨가 제법 쌀쌀해졌습니다. 이렇게 달콤하고 부드러운 장기 숙성 셰리 캐스크 위스키가 잘 어울리는 계절입니다.",
                  "2026년이 저물기 전, Nova에서 Glentauchers 한 잔과 함께 연말의 밤을 보내보시는 건 어떨까요?"],
            notes=[("테이스팅 일시", "2026/12/26 21:21"),
                   ("색", "짙은 호박색"),
                   ("향", "부드러운 체리와 블랙커런트 등 베리류의 과일 향으로 시작해 시트러스와 은은하게 달콤한 멜론 계열의 향이 이어집니다. 이후 달콤한 토피, 헤이즐넛 초콜릿, 호두와 바닐라가 나타나며, 후반부에는 오크, 정향, 가죽, 은은한 시가 잎과 향신료의 향이 더해집니다."),
                   ("맛", "부드러운 질감. 첫 모금에서는 시트러스, 베리류, 짙은 색의 베리와 말린 과일이 느껴지며, 달콤함과 짭짤함이 어우러집니다. 이어 토피, 초콜릿, 커피, 바닐라가 펼쳐지고, 오크와 카다멈, 향신료가 풍미에 깊이를 더합니다. 전체적으로 둥글고 달콤하며 풍부한 층위를 보여줍니다."),
                   ("피니시", "중간 정도의 길이로 섬세하게 이어지는 여운. 베리류, 라즈베리, 말린 무화과, 초콜릿, 호두, 오크, 정향, 담뱃잎과 후추가 남습니다. 오랜 셰리 캐스크 숙성에서 오는 편안한 과일의 달콤함과 성숙한 오크 풍미가 인상적입니다.")]),
    },
), dict(
    slug="octomore-oba-redux-feis-ile-2026", date="2026-12-19", img="octomore-oba-redux",
    about="Octomore OBA Redux (Rock'ndaal 05.2), Fèis Ìle 2026, Super Heavily Peated Islay Single Malt Scotch Whisky by Bruichladdich Distillery",
    text={
        "zh": dict(
            title="Octomore OBA Redux（Fèis Ìle 2026 艾雷島節限定）",
            lead="不公開年份、桶型與泥煤酚值的 Octomore，喝起來像晨露被陽光曬乾後的瑞穗牧場。",
            desc="Octomore OBA Redux（Rock'ndaal 05.2）：Bruichladdich 布萊迪酒廠 Fèis Ìle 2026 限定的超重泥煤艾雷島單一麥芽，首席調酒師 Adam Hannett 重新詮釋自己十年前的實驗酒款。熟成年數、桶型與泥煤酚值均未公開，54.2%，限量 2,500 瓶。在高雄 Nova Whisky Bar 喝得到。",
            summary="蘇格蘭資訊最透明的酒廠之一，這次卻留了一手：Adam Hannett 重新詮釋自己十年前的實驗酒款，年份、桶型、PPM 均未公開，54.2%，限量 2,500 瓶。",
            alt="Octomore OBA Redux 酒瓶，霧面黑色瓶身配橘色 OBA 字樣，兩側是紅、橘、黃色的筆觸圖案，背景是 Nova Whisky Bar 的酒架",
            fig="Octomore OBA Redux，酒標上的年份與 PPM 都只寫著 Undisclosed。",
            info=[("酒廠", "Bruichladdich Distillery（布萊迪，蘇格蘭艾雷島）"), ("類型", "Islay Single Malt Scotch Whisky（艾雷島單一麥芽蘇格蘭威士忌），Super Heavily Peated（超重泥煤）"),
                  ("發行", "Fèis Ìle 2026（Rock'ndaal 05.2）限定版"), ("酒齡", "未公開"), ("桶型", "未公開"), ("泥煤酚值", "未公開"),
                  ("瓶數", "限量 2,500 瓶"), ("容量", "700ml"), ("酒精度", "54.2%"), ("其他", "Un-chill Filtered（非冷凝過濾）")],
            body=["要怎麼一秒就到瑞穗牧場？來喝一杯 Octomore OBA Redux 吧！",
                  "前幾天才說 Bruichladdich 是蘇格蘭資訊最透明的酒廠之一，這瓶 OBA Redux 卻不公開年份、桶型與泥煤酚值（PPM）。首席調酒師 Adam Hannett 說：「有時候，有些事還是留點神祕感比較好。」",
                  "昨天介紹的 PC5 Redux 是他致敬師父 Jim McEwan 的作品，OBA Redux 則是重新詮釋自己十年前的實驗酒款。",
                  "聞起來是明亮泥煤、莓果果醬與烤杏仁，帶點起司鹹香與土壤氣息。濃度達 54.2%，入口卻相當柔和，有著輕盈鹹味、煙燻與果香，接著是太妃糖、乾草與薄荷，尾韻中等偏長。",
                  "難怪朋友說喝起來像晨露被陽光曬乾後的瑞穗牧場，讓人拍手叫好！畢竟，喝威士忌沒有標準答案。",
                  "有人喝到艾雷島，有人喝到瑞穗牧場，今晚換你來 Nova，看看會跑到哪裡去吧！"],
            notes=[("香氣", "明亮的泥煤、泥炭、柑橘、李子、鹹味、莓果果醬、麥芽、起司、堅果、烤杏仁、豆蔻、草本、土壤與辛香料"),
                   ("口感", "柔和口感。輕盈鹹味、泥煤、煙燻、莓果、蘋果、太妃糖、核桃、堅果、香草、草本、薄荷、乾草、椰子與辛香料"),
                   ("尾韻", "中等偏長尾韻。鹹味、煙燻、莓果、柑橘、果乾、太妃糖、起司、焦糖、核桃、甘草、乾草、豆蔻與胡椒")]),
        "en": dict(
            title="Octomore OBA Redux (Fèis Ìle 2026)",
            lead="An Octomore that keeps its age, casks and PPM to itself, and tastes like a Taiwanese ranch after the morning dew has dried in the sun.",
            desc="Octomore OBA Redux (Rock'ndaal 05.2): Bruichladdich's super heavily peated Islay single malt for Fèis Ìle 2026, Master Blender Adam Hannett's reinterpretation of his own experiment from a decade ago. Age, casks and PPM undisclosed, 54.2% ABV, 2,500 bottles. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="One of Scotland's most transparent distilleries keeps quiet this time: Adam Hannett revisits his own experiment from a decade ago. Age, casks and PPM undisclosed, 54.2%, 2,500 bottles.",
            alt="Octomore OBA Redux bottle in matte black with orange OBA lettering and red, orange and yellow brushstrokes down both sides, in front of the shelves at Nova Whisky Bar",
            fig="Octomore OBA Redux. Age and PPM are both marked “Undisclosed” on the label.",
            info=[("Distillery", "Bruichladdich Distillery (Islay, Scotland)"), ("Type", "Islay Single Malt Scotch Whisky, super heavily peated"),
                  ("Bottling", "Fèis Ìle 2026 (Rock'ndaal 05.2) Limited Release"), ("Age", "Undisclosed"), ("Cask type", "Undisclosed"), ("Peat level", "Undisclosed"),
                  ("Bottles", "2,500"), ("Volume", "700ml"), ("ABV", "54.2%"), ("Notes", "Un-chill filtered")],
            body=["How do you get to Ruisui Ranch in Hualien, Taiwan, in just one second? With a dram of Octomore OBA Redux!",
                  "A few days ago, we mentioned that Bruichladdich is one of Scotland's most transparent distilleries. Yet with OBA Redux, the distillery has chosen to keep its age, cask composition and even Octomore's signature peat phenol level (PPM) undisclosed.",
                  "As Master Blender Adam Hannett puts it:",
                  "“Sometimes, things are better left a mystery.”",
                  "While yesterday's PC5 Redux paid tribute to the work of his mentor, Jim McEwan, OBA Redux is Hannett's reinterpretation of his own experimental creation from a decade ago.",
                  "On the nose, bright peat, berry jam and toasted almonds mingle with savoury cheese notes and earthy undertones.",
                  "Despite its strength of 54.2% ABV, the whisky is remarkably gentle on the palate. Light salinity, smoke and fruit lead into toffee, hay and mint, followed by a medium to long finish.",
                  "When a friend described this whisky as reminding him of Ruisui Ranch after the morning dew had dried in the sunshine, I couldn't help but applaud the description.",
                  "After all, there is no single right answer when it comes to tasting whisky.",
                  "Some find themselves on Scotland's Isle of Islay, while others are transported to Ruisui Ranch in Hualien, Taiwan.",
                  "Where will your senses take you tonight at Nova?"],
            notes=[("Nose", "Bright peat, peat turf, citrus, plum, salinity, berry jam, malt, cheese, nuts, toasted almonds, cardamom, herbs, earthy notes and spices."),
                   ("Palate", "Soft texture. Light salinity, peat, smoke, berries, apple, toffee, walnuts, nuts, vanilla, herbs, mint, hay, coconut and spices."),
                   ("Finish", "Medium to long. Salinity, smoke, berries, citrus, dried fruit, toffee, cheese, caramel, walnuts, liquorice, hay, cardamom and pepper.")]),
        "ja": dict(
            title="Octomore OBA Redux（Fèis Ìle 2026 限定）",
            lead="熟成年数も樽もPPMも非公開のOctomore。その味わいは、朝露が陽の光で乾いたあとの瑞穂牧場のよう。",
            desc="Octomore OBA Redux（Rock'ndaal 05.2）。Bruichladdich 蒸溜所が Fèis Ìle 2026 に向けてリリースしたスーパーヘビリーピーテッドのアイラ シングルモルト。マスターブレンダーの Adam Hannett が、10年前に自ら手がけた実験的な作品を再解釈。熟成年数・使用樽・PPMは非公開、54.2%、限定2,500本。高雄の Nova Whisky Bar で味わえます。",
            summary="情報公開に積極的な蒸溜所が、今回はあえて多くを語らない。Adam Hannett が10年前の自作を再解釈した一本。熟成年数・樽・PPM非公開、54.2%、限定2,500本。",
            alt="Octomore OBA Redux のボトル。マットな黒いボトルにオレンジ色の OBA の文字、両側に赤・オレンジ・黄色の筆致の模様。背景は Nova Whisky Bar のボトル棚",
            fig="Octomore OBA Redux。ラベルの熟成年数とPPMの欄には、どちらも「Undisclosed」の文字。",
            info=[("蒸溜所", "Bruichladdich Distillery（スコットランド・アイラ島）"), ("タイプ", "Islay Single Malt Scotch Whisky（アイラ シングルモルト スコッチウイスキー）、Super Heavily Peated（スーパーヘビリーピーテッド）"),
                  ("ボトリング", "Fèis Ìle 2026（Rock'ndaal 05.2）限定品"), ("熟成年数", "非公開"), ("樽", "非公開"), ("フェノール値", "非公開"),
                  ("本数", "限定2,500本"), ("容量", "700ml"), ("アルコール度数", "54.2%"), ("その他", "Un-chill Filtered（ノンチルフィルター）")],
            body=["たった一秒で台湾・花蓮の瑞穂牧場へ行く方法をご存じですか？それは、Octomore OBA Reduxを一杯味わうことです！",
                  "数日前、Bruichladdichはスコットランドでも特に情報公開に積極的な蒸溜所のひとつだとご紹介しました。",
                  "ところが、今回のOBA Reduxは熟成年数も使用した樽も、さらにはOctomoreを象徴するフェノール値（PPM）までもが非公開です。",
                  "マスターブレンダーのAdam Hannettは、こう語っています。",
                  "「時には、謎のままにしておいたほうがいいこともあります。」",
                  "昨日ご紹介したPC5 Reduxが師匠であるJim McEwanの作品へのオマージュならば、今回のOBA ReduxはAdam Hannett自身が10年前に手がけた実験的な作品を、新たに解釈した一本です。",
                  "華やかなピート香、ベリージャム、ローストアーモンドの香ばしさに、チーズの塩気や土の香りが重なります。",
                  "アルコール度数54.2%ながら、口当たりは驚くほど柔らか。ほのかな塩味、スモーキーさ、フルーティーな風味に続き、トフィー、干し草、ミントが感じられ、余韻はやや長めです。",
                  "友人がこのウイスキーを味わい、「朝露が陽の光で乾いたあとの瑞穂牧場みたいだ」と表現したとき、思わず心の中で拍手を送りました！",
                  "ウイスキーの味わい方に、正解はありませんからね。",
                  "スコットランドのアイラ島を思い浮かべる人もいれば、台湾・花蓮の瑞穂牧場を思い浮かべる人もいます。",
                  "今夜、Novaでは皆さんの感覚がどんな場所へと旅をするのでしょうか？"],
            notes=[("香り", "華やかなピート香、泥炭、柑橘類、プラム、塩気、ベリージャム、麦芽、チーズ、ナッツ、ローストアーモンド、カルダモン、ハーブ、土の香り、スパイス"),
                   ("味わい", "柔らかな口当たり。ほのかな塩味、ピート、スモーク、ベリー類、リンゴ、トフィー、クルミ、ナッツ、バニラ、ハーブ、ミント、干し草、ココナッツ、スパイス"),
                   ("余韻", "中程度からやや長めの余韻。塩味、スモーク、ベリー類、柑橘類、ドライフルーツ、トフィー、チーズ、キャラメル、クルミ、リコリス、干し草、カルダモン、胡椒")]),
        "ko": dict(
            title="Octomore OBA Redux (Fèis Ìle 2026 한정판)",
            lead="숙성 연수도, 캐스크도, PPM도 공개하지 않은 Octomore. 햇볕에 아침 이슬이 마른 루이쑤이 목장을 떠올리게 합니다.",
            desc="Octomore OBA Redux (Rock'ndaal 05.2). Bruichladdich 증류소가 Fèis Ìle 2026을 위해 선보인 슈퍼 헤비 피트 아일라 싱글 몰트로, 마스터 블렌더 Adam Hannett이 10년 전 자신의 실험작을 새롭게 해석했습니다. 숙성 연수, 캐스크, PPM 비공개, 54.2%, 2,500병 한정입니다. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="스코틀랜드에서 가장 투명한 증류소 중 하나가 이번에는 말을 아꼈습니다. Adam Hannett이 10년 전 자신의 실험작을 새롭게 해석한 위스키. 숙성 연수·캐스크·PPM 비공개, 54.2%, 2,500병.",
            alt="Octomore OBA Redux 보틀. 무광 검은색 병에 주황색 OBA 글자, 양옆으로 빨강·주황·노랑 붓 터치 무늬. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="Octomore OBA Redux. 라벨의 숙성 연수와 PPM 칸에는 모두 ‘Undisclosed’라고만 적혀 있습니다.",
            info=[("증류소", "Bruichladdich Distillery (스코틀랜드 아일라)"), ("유형", "Islay Single Malt Scotch Whisky (아일라 싱글 몰트 스카치위스키), Super Heavily Peated (슈퍼 헤비 피트)"),
                  ("보틀링", "Fèis Ìle 2026 (Rock'ndaal 05.2) 한정판"), ("숙성", "비공개"), ("캐스크", "비공개"), ("페놀 수치", "비공개"),
                  ("병 수", "2,500병 한정"), ("용량", "700ml"), ("도수", "54.2%"), ("기타", "Un-chill Filtered (비냉각 여과)")],
            body=["단 1초 만에 대만 화롄의 루이쑤이 목장으로 떠나는 방법이 있을까요? 바로 Octomore OBA Redux 한 잔입니다!",
                  "며칠 전 Bruichladdich가 스코틀랜드에서 가장 투명하게 정보를 공개하는 증류소 중 하나라고 소개했는데요. 이번 OBA Redux는 숙성 연수와 캐스크는 물론, Octomore를 대표하는 피트 페놀 수치(PPM)까지 공개하지 않습니다.",
                  "마스터 블렌더 Adam Hannett은 이렇게 말합니다.",
                  "“때로는 어떤 것들을 미스터리로 남겨두는 편이 더 좋습니다.”",
                  "어제 소개한 PC5 Redux가 스승인 Jim McEwan의 작품에 대한 오마주였다면, 이번 OBA Redux는 Adam Hannett이 10년 전 자신의 실험작을 새롭게 해석한 위스키입니다.",
                  "화사한 피트 향과 베리 잼, 구운 아몬드의 고소함에 치즈의 짭조름한 풍미와 흙내음이 어우러집니다.",
                  "54.2%라는 높은 도수에도 불구하고 입안에서는 상당히 부드럽습니다. 은은한 짠맛과 스모키한 풍미, 과일 향에 이어 토피, 건초, 민트가 느껴지며 여운은 중간에서 긴 편입니다.",
                  "친구가 이 위스키를 마시고 햇볕에 아침 이슬이 마른 루이쑤이 목장에 온 것 같다고 했을 때, 저도 모르게 마음속으로 박수를 쳤습니다!",
                  "결국 위스키를 즐기는 데에는 정답이 없으니까요.",
                  "누군가는 스코틀랜드의 아일라섬을, 또 누군가는 대만 화롄의 루이쑤이 목장을 떠올립니다.",
                  "오늘 밤 Nova에서는 여러분의 감각이 어떤 곳으로 향하게 될까요?"],
            notes=[("향", "화사한 피트 향, 이탄, 시트러스, 자두, 짭조름한 향, 베리 잼, 몰트, 치즈, 견과류, 구운 아몬드, 카다멈, 허브, 흙내음과 향신료."),
                   ("맛", "부드러운 질감. 은은한 짠맛, 피트, 스모크, 베리류, 사과, 토피, 호두, 견과류, 바닐라, 허브, 민트, 건초, 코코넛과 향신료."),
                   ("피니시", "중간에서 긴 여운. 짠맛, 스모크, 베리류, 시트러스, 말린 과일, 토피, 치즈, 캐러멜, 호두, 감초, 건초, 카다멈과 후추.")]),
    },
), dict(
    slug="port-charlotte-pc5-redux-feis-ile-2026", date="2026-12-18", img="port-charlotte-pc5-redux",
    about="Port Charlotte PC5 Redux (Rock'ndaal 05.1), Fèis Ìle 2026, Islay Single Malt Scotch Whisky by Bruichladdich Distillery",
    text={
        "zh": dict(
            title="Port Charlotte PC5 Redux 5 年（Fèis Ìle 2026 艾雷島節限定）",
            lead="2006 年初代 PC5 的酒標上是 Jim McEwan；20 年後的 Redux，換成當年的學徒、現任首席調酒師 Adam Hannett。",
            desc="Port Charlotte PC5 Redux（Rock'ndaal 05.1）：Bruichladdich 布萊迪酒廠為 Fèis Ìle 2026 與復廠 25 週年推出的重泥煤艾雷島單一麥芽，5 年，40 PPM，首次裝填波本桶、Oloroso 與 PX 雪莉桶及重新燒烤的自家威士忌桶，原酒強度 63.5%，全球 2,500 瓶。在高雄 Nova Whisky Bar 喝得到。",
            summary="布萊迪復廠 25 週年的艾雷島節限定版，由當年的學徒 Adam Hannett 重新演繹初代 PC5：5 年、40 PPM、63.5%，全球 2,500 瓶。",
            alt="Port Charlotte PC5 Redux 酒瓶，綠色玻璃瓶身配黑色酒標，酒標上是雙手抱胸的 Adam Hannett 人像與黃綠色線條，橘色 PC5 字樣，背景是 Nova Whisky Bar 的酒架",
            fig="Port Charlotte PC5 Redux，酒標上的人像是現任首席調酒師 Adam Hannett。",
            info=[("酒廠", "Bruichladdich Distillery（布萊迪，蘇格蘭艾雷島）"), ("類型", "Islay Single Malt Scotch Whisky（艾雷島單一麥芽蘇格蘭威士忌），Heavily Peated（重泥煤）"),
                  ("發行", "Fèis Ìle 2026（Rock'ndaal 05.1）暨酒廠復廠 25 週年限量版"), ("酒齡", "5 年（100% 艾雷島熟成）"), ("裝瓶", "2026"),
                  ("大麥", "100% 蘇格蘭大麥（蘇格蘭本島及艾雷島 14 座合作農場）"), ("泥煤酚值", "40 PPM"),
                  ("桶型", "First-fill Bourbon Barrels（首次裝填波本桶）、Oloroso Hogsheads（Oloroso 雪莉豬頭桶）、Pedro Ximénez Hogsheads（PX 雪莉豬頭桶）、Recharred Bruichladdich Whisky Barrels（重新燒烤的 Bruichladdich 威士忌桶）"),
                  ("瓶數", "全球 2,500 瓶"), ("容量", "700ml"), ("酒精度", "63.5%"),
                  ("其他", "Cask Strength（原酒強度）、Non Chill-filtered（非冷凝過濾）、Natural Colour（自然酒色）")],
            body=["昨天我們提到 Bruichladdich 布萊迪是蘇格蘭資訊最透明的酒廠之一。除此之外，他們也很重視酒廠裡的每一位員工。",
                  "很少有酒廠會把自家員工放上酒標，布萊迪甚至連合作的農民都曾經放上去呢！",
                  "像這瓶 Port Charlotte PC5 Redux，是 2026 年艾雷島節限定版，也是紀念酒廠復廠 25 週年的作品。",
                  "2006 年，初代 PC5 的酒標上是 Jim McEwan；隔年推出的 PC6，酒標上的員工合照裡就有年輕的 Adam Hannett。",
                  "20 年後，由現任首席調酒師 Adam Hannett 重新演繹 PC5，當年的學徒，親手重寫了師父 Jim McEwan 的第一頁。",
                  "這次酒廠同樣清楚公開了大麥與酒桶的資訊，使用來自蘇格蘭本島及艾雷島上 14 座農場的大麥，搭配 4 種酒桶，並保留了當年 5 年的酒齡與 63.5% 的酒精濃度。",
                  "週二那晚的品酒會結束後，有位客人說，這瓶酒讓他想起在牛排館吃過的一道前菜：",
                  "「厚切炙烤培根佐果醬。」",
                  "當下聽到覺得這個形容也太貼切了吧！煙燻的鹹香裡帶著熟果般的甜，真的很像。",
                  "一樣是 5 歲，卻多了一段師徒傳承的故事。",
                  "想知道厚切炙烤培根佐果醬喝起來是什麼感覺嗎？",
                  "今晚，不妨來 Nova Whisky Bar 點一杯試試看吧！"],
            notes=[("酒色", "酒黃色"),
                   ("香氣", "前段由甜美的煙燻果香主導，帶出柑橘、烤鳳梨、李子、莓果與鹹味葡萄乾；接著浮現 BBQ 烤肉甜香、麥芽、燒稻草、太妃糖、海水鹹味與烤核桃；後段收出灰燼感、礦物感、荳蔻、薄荷涼感與胡椒"),
                   ("口感", "油潤飽滿。入口展現甜美煙燻果香與鮮明鹹味，依序帶出柑橘、李子、莓果、太妃糖，中後段轉為肉感、巧克力、香草與胡椒辛香"),
                   ("尾韻", "中等偏長。些許鹹味、煙燻、柑橘、葡萄乾、黑巧克力、核桃、木質與甘草，最後留下灰燼感、薄荷涼感與胡椒餘韻")]),
        "en": dict(
            title="Port Charlotte PC5 Redux 5 Years Old (Fèis Ìle 2026)",
            lead="In 2006 the first PC5 carried Jim McEwan on its label. Twenty years on, the Redux carries his former apprentice, today's Master Blender Adam Hannett.",
            desc="Port Charlotte PC5 Redux (Rock'ndaal 05.1): Bruichladdich's heavily peated Islay single malt for Fèis Ìle 2026 and the distillery's 25th reopening anniversary. 5 years old, 40 PPM, first-fill bourbon barrels, Oloroso and PX hogsheads and recharred Bruichladdich whisky barrels, cask strength 63.5%, 2,500 bottles. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="Bruichladdich's Fèis Ìle 2026 release for its 25th reopening anniversary: former apprentice Adam Hannett reimagines the first PC5. 5 years, 40 PPM, 63.5%, 2,500 bottles.",
            alt="Port Charlotte PC5 Redux bottle in green glass with a black label showing Adam Hannett, arms folded, among yellow and green streaks, with an orange PC5, in front of the shelves at Nova Whisky Bar",
            fig="Port Charlotte PC5 Redux. The figure on the label is Master Blender Adam Hannett.",
            info=[("Distillery", "Bruichladdich Distillery (Islay, Scotland)"), ("Type", "Islay Single Malt Scotch Whisky, heavily peated"),
                  ("Bottling", "Fèis Ìle 2026 (Rock'ndaal 05.1) / 25th Reopening Anniversary Limited Release"), ("Age", "5 years (100% matured on Islay)"), ("Bottled", "2026"),
                  ("Barley", "100% Scottish barley (Scottish mainland & 14 Islay farms)"), ("Peat level", "40 PPM"),
                  ("Cask type", "First-fill Bourbon Barrels, Oloroso Hogsheads, Pedro Ximénez Hogsheads, Recharred Bruichladdich Whisky Barrels"),
                  ("Bottles", "2,500"), ("Volume", "700ml"), ("ABV", "63.5%"),
                  ("Notes", "Cask strength, non chill-filtered, natural colour")],
            body=["Yesterday we mentioned that Bruichladdich is one of the most transparent distilleries in Scotland. Beyond that, they genuinely value every single person on their team.",
                  "Few distilleries ever put their own staff on bottle labels—Bruichladdich has even featured their farming partners!",
                  "Take this Port Charlotte PC5 Redux: a Fèis Ìle 2026 limited release celebrating 25 years since the distillery reopened.",
                  "Back in 2006, Jim McEwan appeared on the original PC5 label; the following year, a young Adam Hannett stood among the team photo on PC6.",
                  "Twenty years later, now Master Blender, Adam Hannett reimagines PC5—the apprentice rewriting his mentor Jim McEwan's opening chapter with his own hands.",
                  "True to form, the distillery openly shares its barley and cask recipe: barley from mainland Scotland and 14 Islay farms, matured in four cask types, while keeping the original 5-year age statement and 63.5% ABV.",
                  "After Tuesday night's tasting, a guest mentioned that this dram reminded them of a classic steakhouse appetizer:",
                  "“Thick-cut roasted bacon with fruit jam.”",
                  "The moment I heard it, I thought—how spot on is that! Savory smoke carrying ripe-fruit sweetness; it really nails the flavour.",
                  "Still five years old, now carrying a story passed from mentor to apprentice.",
                  "Curious what thick-cut roasted bacon with fruit jam tastes like in a glass?",
                  "Drop by Nova Whisky Bar tonight and try a dram!"],
            notes=[("Colour", "Golden yellow"),
                   ("Nose", "Sweet smoky fruit leads, with citrus, grilled pineapple, plum, berries and salted raisins, followed by sweet BBQ smoke, malt, burnt straw, toffee, sea salt and roasted walnut. Later, ash, minerality, nutmeg, cooling mint and pepper."),
                   ("Palate", "Oily, full mouthfeel. Sweet smoky fruit and bright salinity, then citrus, plum, berries and toffee, turning to savoury meatiness, chocolate, vanilla and pepper."),
                   ("Finish", "Medium to long. Light salinity, smoke, citrus, raisins, dark chocolate, walnut, oak and liquorice, ending with ash, cooling mint and pepper.")]),
        "ja": dict(
            title="Port Charlotte PC5 Redux 5年（Fèis Ìle 2026 限定）",
            lead="2006年の初代PC5のラベルにはJim McEwan。20年後のReduxには、当時の弟子であり現マスターブレンダーのAdam Hannettが登場します。",
            desc="Port Charlotte PC5 Redux（Rock'ndaal 05.1）。Bruichladdich 蒸溜所が Fèis Ìle 2026 と操業再開25周年を記念してリリースしたヘビリーピーテッドのアイラ シングルモルト。5年熟成、40 PPM、ファーストフィル・バーボンバレル、オロロソとPXのホグスヘッド、リチャーした自社ウイスキーバレルを使用、カスクストレングス63.5%、2,500本。高雄の Nova Whisky Bar で味わえます。",
            summary="Bruichladdich 操業再開25周年のアイラ・フェスティバル限定ボトル。かつての弟子 Adam Hannett が初代PC5を再解釈。5年、40 PPM、63.5%、2,500本。",
            alt="Port Charlotte PC5 Redux のボトル。緑のガラス瓶に黒いラベル、腕を組んだ Adam Hannett の肖像と黄色や緑のライン、オレンジ色の PC5 の文字。背景は Nova Whisky Bar のボトル棚",
            fig="Port Charlotte PC5 Redux。ラベルの人物は現マスターブレンダーの Adam Hannett。",
            info=[("蒸溜所", "Bruichladdich Distillery（スコットランド・アイラ島）"), ("タイプ", "Islay Single Malt Scotch Whisky（アイラ シングルモルト スコッチウイスキー）、Heavily Peated（ヘビリーピーテッド）"),
                  ("ボトリング", "Fèis Ìle 2026（Rock'ndaal 05.1）・蒸溜所操業再開25周年記念限定品"), ("熟成年数", "5年（100%アイラ島熟成）"), ("瓶詰め", "2026年"),
                  ("大麦", "100%スコットランド産大麦（スコットランド本土とアイラ島内14の農園）"), ("フェノール値", "40 PPM"),
                  ("樽", "First-fill Bourbon Barrels（ファーストフィル・バーボンバレル）、Oloroso Hogsheads（オロロソ・ホグスヘッド）、Pedro Ximénez Hogsheads（ペドロ・ヒメネス・ホグスヘッド）、Recharred Bruichladdich Whisky Barrels（リチャーした Bruichladdich ウイスキーバレル）"),
                  ("本数", "2,500本"), ("容量", "700ml"), ("アルコール度数", "63.5%"),
                  ("その他", "Cask Strength（カスクストレングス）、Non Chill-filtered（ノンチルフィルター）、Natural Colour（ノンカラー）")],
            body=["昨日、Bruichladdichはスコットランドで最も情報公開に透明性のある蒸溜所のひとつだとお話ししました。それだけでなく、蒸溜所で働くスタッフ一人ひとりをとても大切にする蒸溜所でもあります。",
                  "自社の従業員をラベルに登場させる蒸溜所はめったにありませんが、Bruichladdichはなんと契約農家の方まで載せたことがあるほどです。",
                  "こちらのPort Charlotte PC5 Reduxは、2026年のアイラ・フェスティバル（Fèis Ìle）限定ボトルであり、蒸溜所の操業再開25周年を記念する一本です。",
                  "2006年の初代PC5のラベルにはJim McEwanが写っており、翌年発売されたPC6のスタッフ集合写真には若き日のAdam Hannettの姿がありました。",
                  "20年の時を経て、現マスターブレンダーとなったAdam HannettがPC5を再解釈。当時の弟子が、師匠Jim McEwanの最初の1ページを自らの手で描き直した作品です。",
                  "今回も蒸溜所は大麦と樽の情報を惜しみなく公開しています。スコットランド本土とアイラ島内14の農園の大麦、4種類の樽を使用し、当時と同じ熟成年数5年とアルコール度数63.5%を受け継ぎました。",
                  "火曜夜のテイスティング会のあと、あるお客様から「ステーキハウスの前菜を思い出した」という感想をいただきました。",
                  "「厚切りグリルベーコンのフルーツジャム添え。」",
                  "その瞬間、あまりにも言い得て妙だと思いました。スモーキーな塩気の中に熟した果実のような甘みがあって、本当にそっくりなのです。",
                  "同じ5年熟成でありながら、師弟の受け継ぎの物語が重なった一本。",
                  "「厚切りグリルベーコンのフルーツジャム添え」を飲む感覚、気になりませんか？",
                  "今夜ぜひNova Whisky Barで一杯味わってみてください。"],
            notes=[("色", "ゴールデンイエロー"),
                   ("香り", "前半は甘くスモーキーなフルーツ香が主導し、柑橘、焼きパイナップル、プラム、ベリー、塩気のあるレーズン。続いて甘いBBQスモーク、モルト、焼いた藁、トフィー、潮の塩気、ローストしたクルミ。後半は灰、ミネラル感、ナツメグ、ミントの清涼感とペッパー"),
                   ("味わい", "オイリーで厚みのある口当たり。甘くスモーキーなフルーツと鮮やかな塩気に続いて、柑橘、プラム、ベリー、トフィー。中盤から後半は肉の旨み、チョコレート、バニラ、ペッパーのスパイス"),
                   ("余韻", "中程度からやや長め。ほのかな塩気、スモーク、柑橘、レーズン、ダークチョコレート、クルミ、ウッディさ、リコリス。最後に灰、ミントの清涼感とペッパーが残る")]),
        "ko": dict(
            title="Port Charlotte PC5 Redux 5년 (Fèis Ìle 2026 한정판)",
            lead="2006년 초대 PC5의 라벨에는 Jim McEwan이 있었습니다. 20년 뒤 Redux의 라벨에는 당시의 제자이자 현 마스터 블렌더 Adam Hannett이 담겼습니다.",
            desc="Port Charlotte PC5 Redux (Rock'ndaal 05.1). Bruichladdich 증류소가 Fèis Ìle 2026과 재가동 25주년을 기념해 선보인 헤비 피트 아일라 싱글 몰트로, 5년 숙성, 40 PPM, 퍼스트 필 버번 배럴, 올로로소와 PX 혹스헤드, 재차링한 자사 위스키 배럴을 사용했고 캐스크 스트렝스 63.5%, 2,500병 한정입니다. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="Bruichladdich 재가동 25주년 아일라 페스티벌 한정판. 당시의 제자 Adam Hannett이 초대 PC5를 새롭게 풀어냈습니다. 5년, 40 PPM, 63.5%, 2,500병.",
            alt="Port Charlotte PC5 Redux 보틀. 초록색 유리병에 검은 라벨, 팔짱을 낀 Adam Hannett의 초상과 노란색·초록색 선, 주황색 PC5 글자. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="Port Charlotte PC5 Redux. 라벨 속 인물은 현 마스터 블렌더 Adam Hannett입니다.",
            info=[("증류소", "Bruichladdich Distillery (스코틀랜드 아일라)"), ("유형", "Islay Single Malt Scotch Whisky (아일라 싱글 몰트 스카치위스키), Heavily Peated (헤비 피트)"),
                  ("보틀링", "Fèis Ìle 2026 (Rock'ndaal 05.1) · 증류소 재가동 25주년 기념 한정판"), ("숙성", "5년 (100% 아일라 숙성)"), ("병입", "2026년"),
                  ("보리", "100% 스코틀랜드산 보리 (스코틀랜드 본토와 아일라섬 내 14개 농장)"), ("페놀 수치", "40 PPM"),
                  ("캐스크", "First-fill Bourbon Barrels (퍼스트 필 버번 배럴), Oloroso Hogsheads (올로로소 혹스헤드), Pedro Ximénez Hogsheads (페드로 히메네스 혹스헤드), Recharred Bruichladdich Whisky Barrels (재차링한 Bruichladdich 위스키 배럴)"),
                  ("병 수", "2,500병"), ("용량", "700ml"), ("도수", "63.5%"),
                  ("기타", "Cask Strength (캐스크 스트렝스), Non Chill-filtered (비냉각 여과), Natural Colour (무색소)")],
            body=["어제 Bruichladdich가 스코틀랜드에서 정보를 가장 투명하게 공개하는 증류소 중 하나라고 말씀드렸는데요. 그뿐만 아니라 증류소의 직원 한 사람 한 사람을 참 소중히 여깁니다.",
                  "자사 직원을 라벨에 담는 증류소는 흔치 않은데, Bruichladdich는 함께하는 농부들까지 라벨에 올린 적이 있을 정도랍니다.",
                  "이 Port Charlotte PC5 Redux는 2026년 아일라 페스티벌(Fèis Ìle) 한정판이자, 증류소 재가동 25주년을 기념하는 작품입니다.",
                  "2006년 초대 PC5 라벨에는 Jim McEwan이 담겼고, 이듬해 출시된 PC6 라벨의 직원 단체 사진 속에는 젊은 시절의 Adam Hannett이 함께했습니다.",
                  "20년이 지난 지금, 현 마스터 블렌더 Adam Hannett이 PC5를 새롭게 풀어냈습니다. 당시의 제자가 스승 Jim McEwan이 열었던 첫 페이지를 자신의 손으로 다시 쓴 것이죠.",
                  "이번에도 증류소는 보리와 캐스크 정보를 투명하게 공개했습니다. 스코틀랜드 본토와 아일라섬 내 14개 농장의 보리, 4가지 캐스크를 사용했고, 오리지널과 같은 5년 숙성과 63.5% 도수를 그대로 유지했습니다.",
                  "화요일 밤 테이스팅이 끝난 뒤, 한 손님께서 스테이크하우스에서 먹어본 전채 요리가 떠오른다고 하시더군요.",
                  "‘두툼하게 구운 베이컨과 과일잼.’",
                  "듣는 순간 정말 딱 맞는 표현이라 감탄했습니다! 스모키한 짭짤함 속에 잘 익은 과일 같은 달콤함이 어우러져 정말 꼭 닮았습니다.",
                  "똑같은 5살이지만, 그 안에는 스승과 제자의 이야기가 더해졌습니다.",
                  "두툼하게 구운 베이컨과 과일잼을 마시는 기분이 어떤지 궁금하지 않으신가요?",
                  "오늘 밤, Nova Whisky Bar에 들러 한 잔 맛보러 오세요!"],
            notes=[("색", "골든 옐로"),
                   ("향", "달콤한 스모키 과일 향이 앞서며 시트러스, 구운 파인애플, 자두, 베리, 짭조름한 건포도. 이어서 달콤한 바비큐 스모크, 몰트, 그을린 짚, 토피, 바다 소금, 구운 호두. 후반부에는 재, 미네랄, 넛멕, 민트의 청량감과 후추."),
                   ("맛", "오일리하고 풍성한 질감. 달콤한 스모키 과일 향과 선명한 짠맛에 이어 시트러스, 자두, 베리, 토피. 중후반에는 고기의 감칠맛, 초콜릿, 바닐라와 후추."),
                   ("피니시", "중간에서 긴 여운. 은은한 짠맛, 스모크, 시트러스, 건포도, 다크 초콜릿, 호두, 우디함, 감초. 마지막에 재, 민트의 청량감과 후추가 남는다.")]),
    },
), dict(
    slug="bruichladdich-laddie-15-batch-26-035", date="2026-12-17", img="bruichladdich-laddie-15-26035",
    about="Bruichladdich The Laddie Fifteen, Batch 26/035, Islay Single Malt Scotch Whisky",
    text={
        "zh": dict(
            title="Bruichladdich The Laddie Fifteen 15 年（批次 26/035）",
            lead="上官網輸入五位數批次碼，就能查到這瓶酒用了幾桶、哪幾種桶、哪一年蒸餾，連大麥來自哪座農場都有公開。",
            desc="Bruichladdich The Laddie Fifteen（批次 26/035）：艾雷島布萊迪酒廠的無泥煤 15 年單一麥芽，由 54 桶、2 個蒸餾年份、2 種大麥與 7 種桶型調和，30 桶為首次裝填波本桶，另有法國橡木桶與波爾多紅酒桶，46%。在高雄 Nova Whisky Bar 喝得到。",
            summary="布萊迪無泥煤 15 年，批次 26/035：54 桶、7 種桶型調和，其中 30 桶是首次裝填波本桶，46%。輸入批次碼就查得到它的身世。",
            alt="Bruichladdich The Laddie Fifteen 酒瓶，霧面湖水藍瓶身印著深色 BRUICHLADDICH 字樣，背景是 Nova Whisky Bar 的酒架",
            fig="Bruichladdich The Laddie Fifteen，批次 26/035。",
            info=[("酒廠", "Bruichladdich Distillery（布萊迪，蘇格蘭艾雷島）"), ("類型", "Islay Single Malt Scotch Whisky（艾雷島單一麥芽蘇格蘭威士忌），無泥煤"),
                  ("批次", "26/035"), ("酒齡", "15 年"),
                  ("組成", "54 桶、2 個蒸餾年份、2 種大麥、7 種桶型（54 桶中 46 桶為 2009 年蒸餾）"),
                  ("桶型", "First Fill Bourbon Casks（首次裝填波本桶，30 桶）、French Oak Casks（法國橡木桶）、Bordeaux Red Wine Casks（波爾多紅酒桶）等"),
                  ("大麥", "蘇格蘭本島大麥，加上少量有機 Golden Promise"),
                  ("容量", "700ml"), ("酒精度", "46%"), ("其他", "Non Chill-filtered（非冷凝過濾）")],
            body=["Bruichladdich 布萊迪是蘇格蘭資訊最透明的酒廠之一，上官網輸入五位數批次碼，就能一窺這瓶酒的身世。",
                  "像這瓶無泥煤的 The Laddie Fifteen（批次 26/035），由 54 桶、2 個蒸餾年份、2 種大麥與 7 種桶型調和而成，採用蘇格蘭本島大麥與少量有機 Golden Promise，連農場名稱和紅酒桶的葡萄品種都有公開。",
                  "你看，是不是很詳細？",
                  "這也是 2001 年復廠後第三個主要的 15 年版本，54 桶裡就有 46 桶是 2009 年蒸餾。",
                  "為了凸顯酒廠風格，54 桶中有 30 桶是首次裝填波本桶，帶出明亮清甜的果香；搭配法國橡木桶與波爾多紅酒桶，添上莓果、無花果乾和熟李子的氣息。46% 的濃度在口中細細咀嚼，依然充滿層次。",
                  "想邊看威士忌的履歷邊喝嗎？來 Nova Whisky Bar 坐坐吧！我們直接帶你用批次碼，看看它背後藏了多少細節。"],
            notes=[("香氣", "柔和甜美的柑橘、李子、莓果、蘋果、無花果乾和淡淡的鹹香，接著是麥芽、太妃糖、花香、蜂蜜、奶油和香草，後段是木質、豆蔻與辛香料"),
                   ("口感", "柔順口感。剛入口可以感受到莓果、葡萄乾、柑橘、李子、桂圓、鹹香、太妃糖、巧克力、堅果、木質、薄荷與香料"),
                   ("尾韻", "中等尾韻。莓果、柑橘、李子、蘋果、麥芽、花香、香草草本、木質、豆蔻、椰子與辛香料")]),
        "en": dict(
            title="Bruichladdich The Laddie Fifteen (Batch 26/035)",
            lead="Enter the five-digit batch code on Bruichladdich's website and you'll see how many casks went in, which types, which years they were distilled, and even the farms the barley came from.",
            desc="Bruichladdich The Laddie Fifteen (Batch 26/035): an unpeated 15-year-old Islay single malt vatted from 54 casks, 2 vintages, 2 barley types and 7 cask types, with 30 first fill bourbon casks alongside French oak and Bordeaux red wine casks, 46%. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="Unpeated 15-year-old Bruichladdich, Batch 26/035: 54 casks of 7 types, 30 of them first fill bourbon, 46%. Its full story is a batch code away.",
            alt="Bruichladdich The Laddie Fifteen bottle, matte turquoise with dark BRUICHLADDICH lettering, in front of the shelves at Nova Whisky Bar",
            fig="Bruichladdich The Laddie Fifteen, Batch 26/035.",
            info=[("Distillery", "Bruichladdich Distillery (Islay, Scotland)"), ("Type", "Islay Single Malt Scotch Whisky, unpeated"),
                  ("Batch", "26/035"), ("Age", "15 years"),
                  ("Make-up", "54 casks, 2 vintages, 2 barley types, 7 cask types (46 of the 54 casks distilled in 2009)"),
                  ("Cask type", "First Fill Bourbon Casks (30 casks), French Oak Casks, Bordeaux Red Wine Casks and more"),
                  ("Barley", "Scottish mainland barley with a small portion of organic Golden Promise"),
                  ("Volume", "700ml"), ("ABV", "46%"), ("Notes", "Non chill-filtered")],
            body=["Bruichladdich is one of the most transparent distilleries in Scotland. Enter the five-digit batch code on its website, and you can trace the full story behind your bottle.",
                  "Take this unpeated bottling of The Laddie Fifteen (Batch 26/035). It was vatted from 54 casks, 2 vintages, 2 barley types and 7 cask types, using Scottish mainland barley with a small portion of organic Golden Promise. The distillery even discloses the name of the farm and the grape varieties behind its red wine casks.",
                  "Pretty detailed, right?",
                  "This is also the third major 15-year-old release since the distillery's 2001 revival, and 46 of its 54 casks were distilled in 2009.",
                  "To bring out the house style, 30 of the 54 casks are first fill bourbon, lending bright, fresh fruit, while French oak and Bordeaux red wine casks add notes of berries, dried figs and ripe plum. At 46%, it keeps revealing new layers as you let it linger on the palate.",
                  "Fancy reading a whisky's résumé while you sip it? Come and sit with us at Nova Whisky Bar. We'll show you how to use the batch code to uncover just how much detail is hidden behind this bottle."],
            notes=[("Nose", "Soft, sweet citrus, plum, berries, apple, dried figs and subtle salinity, followed by malt, toffee, floral notes, honey, butter and vanilla. Later, woody notes, cardamom and spices."),
                   ("Palate", "Smooth mouthfeel. Berries, raisins, citrus, plum, dried longan, salinity, toffee, chocolate, nuts, woody notes, mint and spices."),
                   ("Finish", "Medium in length. Berries, citrus, plum, apple, malt, floral notes, vanilla, herbs, oak, cardamom, coconut and spices.")]),
        "ja": dict(
            title="Bruichladdich The Laddie Fifteen 15年（バッチ26/035）",
            lead="公式サイトで5桁のバッチコードを入力すれば、樽の数と種類、蒸溜年、そして大麦を育てた農場の名前までわかります。",
            desc="Bruichladdich The Laddie Fifteen（バッチ26/035）。アイラ島 Bruichladdich 蒸溜所のノンピート15年シングルモルト。54樽・2つの蒸溜年・2種類の大麦・7種類の樽をヴァッティングし、うち30樽が First Fill Bourbon 樽、さらに French Oak 樽と Bordeaux Red Wine 樽を使用、46%。高雄の Nova Whisky Bar で味わえます。",
            summary="Bruichladdich のノンピート15年、バッチ26/035。7種類・54樽のヴァッティングで、うち30樽が First Fill Bourbon 樽、46%。バッチコードでその素性がわかります。",
            alt="Bruichladdich The Laddie Fifteen のボトル。マットなターコイズのボトルに濃い色の BRUICHLADDICH の文字。背景は Nova Whisky Bar のボトル棚",
            fig="Bruichladdich The Laddie Fifteen、バッチ26/035。",
            info=[("蒸溜所", "Bruichladdich Distillery（スコットランド・アイラ島）"), ("タイプ", "Islay Single Malt Scotch Whisky（アイラ シングルモルト スコッチウイスキー）、ノンピート"),
                  ("バッチ", "26/035"), ("熟成年数", "15年"),
                  ("構成", "54樽・2つの蒸溜年・2種類の大麦・7種類の樽（54樽中46樽が2009年蒸溜）"),
                  ("樽", "First Fill Bourbon Casks（ファーストフィル・バーボン樽、30樽）、French Oak Casks（フレンチオーク樽）、Bordeaux Red Wine Casks（ボルドー赤ワイン樽）ほか"),
                  ("大麦", "スコットランド本土産の大麦と少量の有機栽培 Golden Promise"),
                  ("容量", "700ml"), ("アルコール度数", "46%"), ("その他", "Non Chill-filtered（ノンチルフィルター）")],
            body=["Bruichladdichは、スコッチの中でも情報公開に最も積極的な蒸溜所のひとつ。公式サイトで5桁のバッチコードを入力すれば、そのボトルの素性をのぞくことができます。",
                  "たとえば今回のノンピート、The Laddie Fifteen（バッチ26/035）は、54樽・2つの蒸溜年・2種類の大麦・7種類の樽をヴァッティングしたもの。スコットランド本土産の大麦に少量の有機栽培Golden Promiseを使い、農場名や赤ワイン樽のブドウ品種まで公開されています。",
                  "どうです、かなり詳しいでしょう？",
                  "2001年の再稼働以降、3作目となる主要な15年でもあり、54樽のうち46樽が2009年蒸溜の原酒です。",
                  "蒸溜所らしさを引き立てるため、54樽中30樽にFirst Fill Bourbon樽を使用し、明るく爽やかな果実味を引き出しています。そこにFrench Oak樽とBordeaux Red Wine樽が、ベリーやドライフィグ、熟したプラムの香りを添えます。46%の度数で、口の中でじっくり味わっても、層の厚さは変わりません。",
                  "ウイスキーの履歴書を眺めながら飲んでみませんか？ぜひNova Whisky Barへお越しください。バッチコードを使って、このボトルにどれだけのディテールが隠れているのか、一緒にひも解いていきましょう。"],
            notes=[("香り", "柔らかく甘い柑橘、プラム、ベリー、リンゴ、ドライフィグ、ほのかな塩気。続いてモルト、トフィー、フローラル、蜂蜜、バター、バニラ。後半はウッディさ、カルダモンとスパイス"),
                   ("味わい", "なめらかな口当たり。ベリー、レーズン、柑橘、プラム、ドライロンガン、塩気、トフィー、チョコレート、ナッツ、ウッディさ、ミントとスパイス"),
                   ("余韻", "中程度の余韻。ベリー、柑橘、プラム、リンゴ、モルト、フローラル、バニラ、ハーブ、オーク、カルダモン、ココナッツとスパイス")]),
        "ko": dict(
            title="Bruichladdich The Laddie Fifteen 15년 (배치 26/035)",
            lead="공식 홈페이지에 다섯 자리 배치 코드를 입력하면 몇 개의 캐스크가 쓰였는지, 어떤 캐스크인지, 언제 증류했는지, 보리를 키운 농장 이름까지 확인할 수 있습니다.",
            desc="Bruichladdich The Laddie Fifteen (배치 26/035). 아일라 Bruichladdich 증류소의 논피트 15년 싱글 몰트로, 54개 캐스크, 2개 증류 연도, 2종의 보리, 7종의 캐스크 타입을 블렌딩했습니다. 그중 30개가 First Fill Bourbon 캐스크이며 French Oak 캐스크와 Bordeaux Red Wine 캐스크를 더했고, 46%입니다. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="Bruichladdich 논피트 15년, 배치 26/035. 7종 54개 캐스크를 블렌딩했고 그중 30개가 First Fill Bourbon 캐스크, 46%. 배치 코드로 이력을 확인할 수 있습니다.",
            alt="Bruichladdich The Laddie Fifteen 보틀. 매트한 청록색 병에 짙은 색 BRUICHLADDICH 글자. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="Bruichladdich The Laddie Fifteen, 배치 26/035.",
            info=[("증류소", "Bruichladdich Distillery (스코틀랜드 아일라)"), ("유형", "Islay Single Malt Scotch Whisky (아일라 싱글 몰트 스카치위스키), 논피트"),
                  ("배치", "26/035"), ("숙성", "15년"),
                  ("구성", "54개 캐스크, 2개 증류 연도, 2종의 보리, 7종의 캐스크 (54개 중 46개가 2009년 증류)"),
                  ("캐스크", "First Fill Bourbon Casks (퍼스트 필 버번 캐스크, 30개), French Oak Casks (프렌치 오크 캐스크), Bordeaux Red Wine Casks (보르도 레드 와인 캐스크) 등"),
                  ("보리", "스코틀랜드 본토산 보리와 소량의 유기농 Golden Promise"),
                  ("용량", "700ml"), ("도수", "46%"), ("기타", "Non Chill-filtered (비냉각 여과)")],
            body=["Bruichladdich는 스카치 위스키 증류소 중에서도 정보 공개가 가장 투명한 곳 중 하나입니다. 공식 홈페이지에 다섯 자리 배치 코드를 입력하면, 그 병의 이력을 한눈에 들여다볼 수 있죠.",
                  "이번에 소개하는 논피트 The Laddie Fifteen(배치 26/035)은 54개 캐스크, 2개 증류 연도, 2종의 보리, 7종의 캐스크 타입을 블렌딩해 완성했습니다. 스코틀랜드 본토산 보리에 소량의 유기농 Golden Promise를 더했고, 농장 이름과 레드 와인 캐스크의 포도 품종까지 모두 공개되어 있습니다.",
                  "어때요, 정말 자세하죠?",
                  "2001년 재가동 이후 선보인 세 번째 주요 15년 버전이기도 하며, 54개 캐스크 중 46개가 2009년에 증류된 원액입니다.",
                  "증류소 고유의 스타일을 살리기 위해 54개 중 30개는 First Fill Bourbon 캐스크를 사용해 밝고 산뜻한 과일 향을 끌어냈고, French Oak 캐스크와 Bordeaux Red Wine 캐스크가 베리, 말린 무화과, 잘 익은 자두의 향을 더합니다. 46%의 도수로, 입안에서 천천히 음미해도 여전히 풍부한 층위가 느껴집니다.",
                  "위스키의 이력서를 보면서 한잔 즐겨 보고 싶지 않으세요? Nova Whisky Bar에 들러 주세요! 배치 코드로 이 한 병에 얼마나 많은 이야기가 숨어 있는지 함께 찾아봐요."],
            notes=[("향", "부드럽고 달콤한 시트러스, 자두, 베리, 사과, 말린 무화과와 은은한 짠 내음. 이어서 몰트, 토피, 꽃향기, 꿀, 버터와 바닐라. 후반부에는 우디함, 카다멈과 향신료."),
                   ("맛", "부드러운 질감. 베리, 건포도, 시트러스, 자두, 말린 용안, 짭조름함, 토피, 초콜릿, 견과류, 우디함, 민트와 향신료."),
                   ("피니시", "중간 길이의 여운. 베리, 시트러스, 자두, 사과, 몰트, 꽃향기, 바닐라, 허브, 오크, 카다멈, 코코넛과 향신료.")]),
    },
), dict(
    slug="ardnahoe-5-inaugural-release", date="2026-12-14", img="ardnahoe-5-inaugural",
    about="Ardnahoe 5 Years Old – Inaugural Release, Islay Single Malt Scotch Whisky",
    text={
        "zh": dict(
            title="Ardnahoe 5 年 Inaugural Release（酒廠第一支酒）",
            lead="從 Bowmore 的製桶學徒、Bruichladdich 的復廠功臣，到退休後復出打造的 Ardnahoe，Jim McEwan 的大半輩子都在這座島上。",
            desc="Ardnahoe 5 Years Old – Inaugural Release：艾雷島 Ardnahoe 酒廠的第一支單一麥芽，5 年，前波本桶與前 Oloroso 雪莉桶熟成，2024 年發行，50%。Jim McEwan 退休後復出參與打造的酒廠，在高雄 Nova Whisky Bar 喝得到。",
            summary="艾雷島 Ardnahoe 酒廠的第一支酒，5 年，前波本桶與前 Oloroso 雪莉桶，50%。Jim McEwan 退休後復出參與打造。",
            alt="Ardnahoe 5 年 Inaugural Release 酒瓶，黑色酒標上方是山與屋舍的圓形徽章，背景是 Nova Whisky Bar 的酒架與蘇格蘭旗",
            fig="Ardnahoe 5 Years Old – Inaugural Release，Ardnahoe 酒廠的第一支裝瓶。",
            info=[("酒廠", "Ardnahoe Distillery（蘇格蘭艾雷島）"), ("類型", "Islay Single Malt Scotch Whisky（艾雷島單一麥芽蘇格蘭威士忌）"),
                  ("裝瓶", "Inaugural Release（酒廠第一支酒，限量發行）"), ("發行", "2024"), ("酒齡", "5 年"),
                  ("桶型", "Ex-Bourbon & Ex-Oloroso Sherry Casks（前波本桶與前 Oloroso 雪莉桶）"),
                  ("容量", "700ml"), ("酒精度", "50%"), ("其他", "No Artificial Colouring（無添加色素）、No Chill-filtration（非冷凝過濾）")],
            body=["這幾天的 Nova 好像待在艾雷島下不來了。",
                  "上一篇聊 Bowmore，12 月 15 日開 Bruichladdich 品酒會，夾在中間的 Ardnahoe 剛好串起這兩間酒廠，而這條線頭，是一位叫 Jim McEwan 的艾雷人。",
                  "1963 年，15 歲的他進 Bowmore 當製桶學徒，一待就是 38 年；2001 年走進停工多年的 Bruichladdich，讓老廠重新冒煙，還做出了泥煤值高得嚇人的 Octomore，直到 2015 年退休。",
                  "沒想到一年多後，年輕時也待過 Bruichladdich 的 Stewart Laing 找他復出打造 Ardnahoe，從設計、設備到橡木桶的選擇通通參與。終究艾雷島的事情，還是要由艾雷人解決啊！",
                  "這瓶聞起來是舒服的鹹香與泥煤煙燻，融合柑橘、鳳梨、新鮮龍眼肉的清甜，以及焦糖、奶油與些微肉甜味。入口圓潤，熱帶果香與煙燻交織，尾韻留下太妃糖、薄荷與草本辛香。",
                  "從 Bowmore 的製桶學徒、Bruichladdich 的復廠功臣，到他口中有望成為「謝幕之作」的 Ardnahoe。一個人的大半輩子，一座島，三間酒廠，你喝得出來嗎？",
                  "12 月 15 日來喝 Bruichladdich 之前，先來一杯 Ardnahoe 的第一支酒，感受他參與復興的老廠，與退休後打造的新起點吧！"],
            notes=[("香氣", "前段是些微鹹味、煙燻、泥煤、柑橘、鳳梨、檸檬和新鮮龍眼肉甜香，接著是麥芽、蜜糖糖漿、奶油、焦糖、肉甜味和草本，後段是灰燼感、礦物感、豆蔻與胡椒"),
                   ("口感", "圓潤口感。鹹味、煙燻、柑橘、檸檬、李子、焦糖、奶油、薑、木質與胡椒"),
                   ("尾韻", "中等尾韻。鹹香、煙燻、泥煤、柑橘、果乾、太妃糖、堅果、木質、薄荷、草本與辛香料")]),
        "en": dict(
            title="Ardnahoe 5 Years Old – Inaugural Release",
            lead="From apprentice cooper at Bowmore to the revival of Bruichladdich, and out of retirement to build Ardnahoe: most of Jim McEwan's life has been spent on one island.",
            desc="Ardnahoe 5 Years Old – Inaugural Release: the first single malt from Ardnahoe Distillery on Islay, 5 years old, matured in ex-bourbon and ex-Oloroso sherry casks, released 2024, 50%. A distillery Jim McEwan came out of retirement to help build, pouring at Nova Whisky Bar, Kaohsiung.",
            summary="The first release from Ardnahoe Distillery on Islay: 5 years old, ex-bourbon and ex-Oloroso sherry casks, 50%. Jim McEwan came out of retirement to help build it.",
            alt="Ardnahoe 5 Years Old Inaugural Release bottle with a black label under a round emblem of mountains and a house, in front of the shelves and a Scottish flag at Nova Whisky Bar",
            fig="Ardnahoe 5 Years Old – Inaugural Release, the distillery's first bottling.",
            info=[("Distillery", "Ardnahoe Distillery (Islay, Scotland)"), ("Type", "Islay Single Malt Scotch Whisky"),
                  ("Bottling", "Inaugural Release (the distillery's first bottling, limited edition)"), ("Released", "2024"), ("Age", "5 years"),
                  ("Cask type", "Ex-Bourbon & Ex-Oloroso Sherry Casks"),
                  ("Volume", "700ml"), ("ABV", "50%"), ("Notes", "No artificial colouring, no chill-filtration")],
            body=["Nova seems to have been rather reluctant to leave Islay these past few days.",
                  "Our previous post featured Bowmore, and on December 15, we'll be hosting a Bruichladdich tasting. Sitting neatly between the two is Ardnahoe, a distillery that connects them through one remarkable figure: Islay-born Jim McEwan.",
                  "In 1963, at just 15 years old, he joined Bowmore as an apprentice cooper and stayed for an extraordinary 38 years.",
                  "In 2001, he moved to Bruichladdich, a distillery that had been silent for years. He helped bring the old distillery back to life and created Octomore, renowned for its astonishingly high peat levels, before retiring in 2015.",
                  "Yet little more than a year later, something interesting happened.",
                  "Stewart Laing, who had also worked at Bruichladdich in his younger days, persuaded McEwan to come out of retirement and help build Ardnahoe.",
                  "From the distillery's design and equipment to the selection of oak casks, McEwan was involved throughout.",
                  "It seems that matters on Islay are best left to the islanders themselves!",
                  "This whisky opens with pleasant salinity and peat smoke, intertwined with citrus, pineapple and the delicate sweetness of fresh longan, alongside caramel, butter and a hint of meaty sweetness.",
                  "The palate is rounded, with tropical fruit and smoke weaving together, leaving lingering notes of toffee, mint, herbs and spices.",
                  "From an apprentice cooper at Bowmore to a key figure in Bruichladdich's revival, and finally to Ardnahoe, which he once described as his intended “swan song”.",
                  "Much of one man's life. One island. Three distilleries.",
                  "Can you taste that story in a glass?",
                  "Ahead of our Bruichladdich tasting on December 15, join us at Nova for a dram of Ardnahoe's inaugural release.",
                  "Discover the old distillery he helped revive and the new beginning he built after retirement."],
            notes=[("Nose", "Subtle salinity, smoke and peat, followed by citrus, pineapple, lemon and the delicate sweetness of fresh longan, then malt, honey syrup, butter, caramel, a hint of meaty sweetness and herbal notes. Later, ash, minerality, cardamom and pepper."),
                   ("Palate", "Rounded mouthfeel. Salinity, smoke, citrus, lemon, plum, caramel, butter, ginger, woody notes and pepper."),
                   ("Finish", "Medium in length. Savoury salinity, smoke, peat, citrus, dried fruits, toffee, nuts, woody notes, mint, herbs and spices.")]),
        "ja": dict(
            title="Ardnahoe 5年 Inaugural Release（蒸溜所ファーストリリース）",
            lead="Bowmoreの樽職人見習いから、Bruichladdich復興の立役者、そして引退後に立ち上げたArdnahoeへ。Jim McEwanの半生は、ひとつの島とともにありました。",
            desc="Ardnahoe 5 Years Old – Inaugural Release。アイラ島 Ardnahoe 蒸溜所のファーストリリースとなるシングルモルト。5年熟成、バーボン樽とオロロソ・シェリー樽で熟成、2024年発売、50%。Jim McEwan が引退から復帰して立ち上げに携わった蒸溜所の一本を、高雄の Nova Whisky Bar で味わえます。",
            summary="アイラ島 Ardnahoe 蒸溜所のファーストリリース。5年熟成、バーボン樽とオロロソ・シェリー樽、50%。Jim McEwan が引退から復帰して立ち上げに携わりました。",
            alt="Ardnahoe 5年 Inaugural Release のボトル。山と家を描いた丸いエンブレムの下に黒いラベル。背景は Nova Whisky Bar のボトル棚とスコットランド国旗",
            fig="Ardnahoe 5 Years Old – Inaugural Release、Ardnahoe 蒸溜所の最初のボトリング。",
            info=[("蒸溜所", "Ardnahoe Distillery（スコットランド・アイラ島）"), ("タイプ", "Islay Single Malt Scotch Whisky（アイラ シングルモルト スコッチウイスキー）"),
                  ("ボトリング", "Inaugural Release（蒸溜所ファーストリリース、限定品）"), ("発売", "2024年"), ("熟成年数", "5年"),
                  ("樽", "Ex-Bourbon & Ex-Oloroso Sherry Casks（バーボン樽とオロロソ・シェリー樽）"),
                  ("容量", "700ml"), ("アルコール度数", "50%"), ("その他", "No Artificial Colouring（ノンカラー）、No Chill-filtration（ノンチルフィルター）")],
            body=["ここ数日のNovaは、すっかりアイラ島に夢中になり、なかなか抜け出せずにいるようです。",
                  "前回はBowmoreをご紹介し、12月15日にはBruichladdichの試飲会を開催します。その二つの蒸溜所をちょうど結びつけてくれるのが、今回のArdnahoeです。",
                  "そして、そのつながりの鍵となるのが、アイラ島生まれのJim McEwanという人物です。",
                  "1963年、わずか15歳でBowmoreの樽職人見習いとして働き始めた彼は、そこで実に38年間を過ごしました。",
                  "2001年には、長年操業を停止していたBruichladdichへ。",
                  "古い蒸溜所の復興に尽力し、驚くほど高いピート値を誇るOctomoreを生み出した彼は、2015年に引退しました。",
                  "ところが、引退からわずか一年余りで、興味深い出来事が起こります。",
                  "若い頃にBruichladdichで働いた経験を持つStewart Laingが彼に復帰を持ちかけ、Ardnahoe蒸溜所を共に立ち上げることになったのです。",
                  "蒸溜所の設計から設備の選定、オーク樽の選択まで、彼は幅広く携わりました。",
                  "やはり、アイラ島のことはアイラ島の人たちに任せるのが一番なのでしょうね！",
                  "このウイスキーからは、心地よい塩気とピートスモークが感じられます。柑橘、パイナップル、フレッシュなロンガンの優しい甘みに、キャラメル、バター、そしてほのかな肉の旨みを思わせる甘さが重なります。",
                  "口当たりは丸みがあり、南国果実の風味とスモーキーさが交錯し、余韻にはトフィー、ミント、ハーブやスパイスの香りが残ります。",
                  "Bowmoreの樽職人見習いから、Bruichladdich復興の立役者へ。そして、自らの「最後の作品」になるだろうと語ったArdnahoeへ。",
                  "一人の半生、一つの島、三つの蒸溜所。",
                  "その物語を、一杯のウイスキーから感じ取ることができるでしょうか。",
                  "12月15日のBruichladdich試飲会に先立ち、ぜひNovaでArdnahoeの初リリースをお楽しみください。",
                  "彼が復興に携わった歴史ある蒸溜所と、引退後に築いた新たな始まり。その二つの物語を感じてみてください。"],
            notes=[("香り", "ほのかな塩気、スモーク、ピート。続いて柑橘、パイナップル、レモン、フレッシュなロンガンの甘み。さらにモルト、蜂蜜シロップ、バター、キャラメル、ほのかな肉の旨みを思わせる甘さとハーブ。後半には灰、ミネラル感、カルダモンとペッパー"),
                   ("味わい", "丸みのある口当たり。塩気、スモーク、柑橘、レモン、プラム、キャラメル、バター、ジンジャー、ウッディさとペッパー"),
                   ("余韻", "中程度の余韻。塩気を帯びた旨み、スモーク、ピート、柑橘、ドライフルーツ、トフィー、ナッツ、ウッディさ、ミント、ハーブとスパイス")]),
        "ko": dict(
            title="Ardnahoe 5년 Inaugural Release (증류소 첫 출시)",
            lead="Bowmore의 오크통 제작 견습생에서 Bruichladdich 부흥의 주역으로, 그리고 은퇴 후 다시 돌아와 만든 Ardnahoe까지. Jim McEwan의 반평생은 한 섬 위에 있었습니다.",
            desc="Ardnahoe 5 Years Old – Inaugural Release. 아일라 Ardnahoe 증류소의 첫 싱글 몰트로, 5년 숙성, 버번 캐스크와 올로로소 셰리 캐스크 숙성, 2024년 출시, 50%입니다. Jim McEwan이 은퇴 후 복귀해 함께 만든 증류소의 위스키를 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="아일라 Ardnahoe 증류소의 첫 출시. 5년 숙성, 버번 캐스크와 올로로소 셰리 캐스크, 50%. Jim McEwan이 은퇴 후 복귀해 설립에 참여했습니다.",
            alt="Ardnahoe 5년 Inaugural Release 보틀. 산과 집이 그려진 둥근 엠블럼 아래 검은 라벨. 뒤로 Nova Whisky Bar의 술장과 스코틀랜드 국기가 보인다",
            fig="Ardnahoe 5 Years Old – Inaugural Release, Ardnahoe 증류소의 첫 보틀링.",
            info=[("증류소", "Ardnahoe Distillery (스코틀랜드 아일라)"), ("유형", "Islay Single Malt Scotch Whisky (아일라 싱글 몰트 스카치위스키)"),
                  ("보틀링", "Inaugural Release (증류소 첫 출시, 한정판)"), ("출시", "2024년"), ("숙성", "5년"),
                  ("캐스크", "Ex-Bourbon & Ex-Oloroso Sherry Casks (버번 캐스크와 올로로소 셰리 캐스크)"),
                  ("용량", "700ml"), ("도수", "50%"), ("기타", "No Artificial Colouring (무색소), No Chill-filtration (비냉각 여과)")],
            body=["요 며칠 Nova는 아일라섬에 푹 빠져 헤어나오지 못하고 있는 것 같습니다.",
                  "지난번에는 Bowmore를 소개했고, 12월 15일에는 Bruichladdich 시음회가 열립니다. 그 사이에서 두 증류소를 이어 주는 곳이 바로 Ardnahoe입니다.",
                  "그리고 그 연결고리에는 아일라섬 출신의 Jim McEwan이라는 인물이 있습니다.",
                  "1963년, 열다섯 살의 그는 Bowmore에서 오크통 제작 견습생으로 일을 시작해 무려 38년을 보냈습니다.",
                  "2001년에는 오랫동안 가동을 멈췄던 Bruichladdich로 자리를 옮겼습니다. 오래된 증류소에 다시 생기를 불어넣고, 놀라울 정도로 높은 피트 수치의 Octomore를 탄생시킨 그는 2015년 은퇴했습니다.",
                  "그런데 은퇴한 지 불과 1년여 만에 흥미로운 일이 벌어졌습니다.",
                  "젊은 시절 Bruichladdich에서 일한 경험이 있는 Stewart Laing이 그에게 복귀를 제안하며 Ardnahoe 증류소를 함께 만들기로 한 것입니다.",
                  "증류소 설계부터 설비 선정, 오크통 선택까지 그는 모든 과정에 참여했습니다.",
                  "역시 아일라의 일은 아일라 사람들이 해결해야 하나 봅니다!",
                  "이번 위스키에서는 기분 좋은 짭짤한 향과 피트 스모크가 느껴집니다. 감귤류, 파인애플, 신선한 용안의 은은한 단맛에 캐러멜, 버터, 그리고 살짝 감도는 고기의 감칠맛 어린 달콤함이 어우러집니다.",
                  "입안에서는 둥글고 부드러운 질감과 함께 열대 과일 향과 스모키한 풍미가 교차하며, 피니시에는 토피, 민트, 허브와 향신료의 여운이 남습니다.",
                  "Bowmore의 오크통 제작 견습생에서 Bruichladdich 부흥의 주역으로, 그리고 그가 자신의 ‘마지막 작품’이 될 것이라 이야기했던 Ardnahoe까지.",
                  "한 사람의 반평생, 하나의 섬, 세 곳의 증류소.",
                  "그 이야기를 한 잔의 위스키에서 느껴 보실 수 있을까요?",
                  "12월 15일 Bruichladdich 시음회에 앞서 Nova에서 Ardnahoe의 첫 위스키를 만나 보세요.",
                  "그가 부흥에 힘을 보탠 오래된 증류소와 은퇴 후 함께 만들어 낸 새로운 시작을 느껴 보시기 바랍니다."],
            notes=[("향", "은은한 짠 내음, 스모크와 피트에 이어 시트러스, 파인애플, 레몬, 신선한 용안의 달콤함이 펼쳐집니다. 이어서 몰트, 꿀 시럽, 버터, 캐러멜, 은은한 고기의 감칠맛 어린 단맛과 허브. 후반부에는 재, 미네랄, 카다멈과 후추."),
                   ("맛", "둥근 질감. 짠맛, 스모크, 시트러스, 레몬, 자두, 캐러멜, 버터, 생강, 우디함과 후추."),
                   ("피니시", "중간 길이의 여운. 짭조름한 감칠맛, 스모크, 피트, 시트러스, 말린 과일, 토피, 견과류, 우디함, 민트, 허브와 향신료.")]),
    },
), dict(
    slug="bowmore-22-whisky-fest-takao-2026", date="2026-12-13", img="bowmore-22-25",
    about="The Whisk(e)y Fest Takao 2026 – 10th Anniversary Bowmore 22 Years Old, Refill Bourbon Cask #25",
    text={
        "zh": dict(
            title="Bowmore 22 年 × Whisky Fest TAKAO 2026 十週年紀念裝瓶（Refill Bourbon Cask #25）",
            lead="第一屆的紀念裝瓶有一款是 Bowmore，到了第十屆又再次選中 Bowmore，一瓶跨越十年的呼應。",
            desc="The Whisk(e)y Fest Takao 2026 – 10th Anniversary：艾雷島 Bowmore 22 年單一麥芽，2004 年蒸餾、2026 年裝瓶，Refill Bourbon Cask #25，265 瓶，52%，醉俠 The Drunken Master 獨立裝瓶。第十屆高雄威士忌嘉年華紀念裝瓶，在高雄 Nova Whisky Bar 喝得到。",
            summary="第十屆 Whisky Fest TAKAO 紀念裝瓶，艾雷島 Bowmore 22 年 Refill Bourbon 單桶 #25，265 瓶，52%。",
            alt="Bowmore 22 年 Whisky Fest TAKAO 2026 十週年紀念裝瓶，酒標是手持酒杯的新藝術風格女子，背景是 Nova Whisky Bar 的酒架",
            fig="The Whisk(e)y Fest Takao 2026 – 10th Anniversary Bowmore 22 Years Old，Refill Bourbon Cask #25。",
            info=[("酒廠", "Bowmore Distillery（蘇格蘭艾雷島）"), ("類型", "Islay Single Malt Scotch Whisky（艾雷島單一麥芽蘇格蘭威士忌）"),
                  ("裝瓶", "The Whisk(e)y Fest Takao 2026 – 10th Anniversary（第十屆高雄威士忌嘉年華紀念裝瓶）"),
                  ("裝瓶商", "The Drunken Master Whisky Co., Ltd.（醉俠，獨立裝瓶）"),
                  ("蒸餾", "2004/03/23"), ("裝瓶日期", "2026/07"), ("酒齡", "22 年"),
                  ("桶型", "Refill Bourbon Cask（再次填裝的波本桶）"), ("桶號", "#25"), ("瓶數", "265 瓶"),
                  ("容量", "700ml"), ("酒精度", "52%"), ("其他", "Natural Colour（無添加色素）、Unchill-filtered（非冷凝過濾）")],
            body=["十週年的高雄威士忌嘉年華在上週落幕了，不曉得大家都有喝到今年的兩款紀念裝瓶嗎？",
                  "跟大家分享一個有趣的小故事：第一屆的紀念裝瓶其中一款就是 Bowmore，到了今年第十屆，再次選中了 Bowmore，像是跨越十年的呼應，對這個酒展來說別有一番意義。",
                  "十年來，從 85 大樓、駁二藝術特區，再到 MLD 台鋁，場地換了、規模變大了、來自世界各地的朋友也越來越多，唯一不變的，是大家對威士忌的熱情與喜愛。",
                  "這瓶十週年限定的 22 年 Bowmore，有著淡雅的海洋鹹香與煙燻，伴隨柑橘、杏桃、芒果及柔和的奶油香草甜香。入口圓潤舒服，帶有百香果、蜂蜜與堅果風味，後段的乾燥薰衣草、薄荷與礦物感，更添了幾分優雅與自在。",
                  "如果說上一篇介紹的新道紀念裝瓶，象徵的是走出一條全新的道路，那麼這瓶 Bowmore，就像是靜靜回顧這十年走來的點點滴滴。",
                  "今晚，你想要先從哪一杯開始呢？"],
            notes=[("香氣", "前段先散發淡雅的鹹香和煙燻，接續是柔和的柑橘、杏桃、蘋果和芒果，中段是花蜜、奶油、杏仁和香草，後段是些微乾燥薰衣草、礦物感、豆蔻、薄荷與辛香料（輕柔的果香，有奶油香草伴隨著，後段的乾燥薰衣草和薄荷氣息增添層次）"),
                   ("口感", "圓潤口感。些微鹹味、葡萄柚、百香果、柑橘、麥芽、蜂蜜、堅果、香草、薄荷與胡椒"),
                   ("尾韻", "中等細長尾韻。輕柔的鹹香、柑橘、荔枝、芒果和瓜果甜香，奶油、花香、香草、礦物感、些微乾燥薰衣草、荳蔻與胡椒")]),
        "en": dict(
            title="Bowmore 22 Years Old × Whisky Fest TAKAO 2026 10th Anniversary Bottling (Refill Bourbon Cask #25)",
            lead="A Bowmore was among the bottlings of the very first Whisky Fest TAKAO. Ten years on, Bowmore returns for the 10th — an echo across a decade.",
            desc="The Whisk(e)y Fest Takao 2026 – 10th Anniversary: a 22-year-old Islay single malt from Bowmore Distillery, distilled 2004, bottled 2026, Refill Bourbon Cask #25, 265 bottles, 52%, an independent bottling by The Drunken Master. A commemorative bottling for the 10th Whisky Fest TAKAO, pouring at Nova Whisky Bar, Kaohsiung.",
            summary="Commemorative bottling for the 10th Whisky Fest TAKAO: a 22-year-old Bowmore from Refill Bourbon Cask #25. 265 bottles, 52%.",
            alt="Bowmore 22 Years Old Whisky Fest TAKAO 2026 10th anniversary bottle, its label showing an Art Nouveau woman holding a glass, in front of the shelves at Nova Whisky Bar",
            fig="The Whisk(e)y Fest Takao 2026 – 10th Anniversary Bowmore 22 Years Old, Refill Bourbon Cask #25.",
            info=[("Distillery", "Bowmore Distillery (Islay, Scotland)"), ("Type", "Islay Single Malt Scotch Whisky"),
                  ("Bottling", "The Whisk(e)y Fest Takao 2026 – 10th Anniversary"),
                  ("Bottler", "The Drunken Master Whisky Co., Ltd. (independent bottling, Kaohsiung)"),
                  ("Distilled", "2004/03/23"), ("Bottled", "2026/07"), ("Age", "22 years"),
                  ("Cask type", "Refill Bourbon Cask"), ("Cask number", "#25"), ("Bottles", "265"),
                  ("Volume", "700ml"), ("ABV", "52%"), ("Notes", "Natural colour, unchill-filtered")],
            body=["The 10th-anniversary Whisky Fest TAKAO wrapped up last week—did you get a chance to try both of this year’s commemorative bottlings?",
                  "Here’s a fun little story to share: one of the inaugural festival bottlings from the very first edition was a Bowmore. Ten years on, Bowmore was chosen once again for the 10th anniversary—a full-circle echo across a decade that holds special meaning for the festival.",
                  "Over the past ten years, from 85 Sky Tower to Pier-2 Art Center and now MLD, the venues have changed, the festival has grown, and more friends from around the world have joined us. Yet one thing has remained unchanged: our shared love and passion for whisky.",
                  "This 10th-anniversary 22-year-old Bowmore opens with delicate sea salt and gentle smoke, accompanied by citrus, apricot, mango, and a soft, buttery vanilla sweetness. Rounded and comforting on the palate, it unfolds with passion fruit, honey, and nutty notes, while hints of dried lavender, mint, and minerality linger at the back, adding a quiet elegance and ease.",
                  "If the Shindo commemorative bottling from our previous post symbolizes forging a brand-new path, then this Bowmore is a quiet reflection on every step of the ten-year journey behind us.",
                  "Which dram will you start with tonight?"],
            notes=[("Nose", "Delicate salinity and gentle smoke, followed by soft citrus, apricot, apple and mango, then floral honey, butter, almond and vanilla. Later, subtle dried lavender, minerality, cardamom, mint and spices."),
                   ("Palate", "Rounded mouthfeel. Subtle salinity, grapefruit, passion fruit, citrus, malt, honey, nuts, vanilla, mint and pepper."),
                   ("Finish", "Medium and lingering. Gentle salinity, citrus, lychee, mango and sweet melon, followed by butter, floral notes, vanilla, minerality, subtle dried lavender, cardamom and pepper.")]),
        "ja": dict(
            title="Bowmore 22年 × Whisky Fest TAKAO 2026 10周年記念ボトル（Refill Bourbon Cask #25）",
            lead="第1回の記念ボトルのひとつはBowmore。そして第10回、再びBowmoreが選ばれました。10年の歳月を越えて響き合う一本です。",
            desc="The Whisk(e)y Fest Takao 2026 – 10th Anniversary。アイラ島 Bowmore 蒸溜所の22年熟成シングルモルト。2004年蒸溜、2026年瓶詰め、Refill Bourbon Cask #25、265本、52%、The Drunken Master によるインディペンデントボトリング。第10回 Whisky Fest TAKAO の記念ボトルを、高雄の Nova Whisky Bar で味わえます。",
            summary="第10回 Whisky Fest TAKAO の記念ボトル。アイラ島 Bowmore の22年熟成、Refill Bourbon Cask #25、265本、52%。",
            alt="Bowmore 22年 Whisky Fest TAKAO 2026 10周年記念ボトル。グラスを手にしたアール・ヌーヴォー調の女性が描かれたラベル。背景は Nova Whisky Bar のボトル棚",
            fig="The Whisk(e)y Fest Takao 2026 – 10th Anniversary Bowmore 22 Years Old、Refill Bourbon Cask #25。",
            info=[("蒸溜所", "Bowmore Distillery（スコットランド・アイラ島）"), ("タイプ", "Islay Single Malt Scotch Whisky（アイラ シングルモルト スコッチウイスキー）"),
                  ("ボトリング", "The Whisk(e)y Fest Takao 2026 – 10th Anniversary（第10回 Whisky Fest TAKAO 記念ボトル）"),
                  ("ボトラー", "The Drunken Master Whisky Co., Ltd.（醉俠、インディペンデントボトリング）"),
                  ("蒸溜", "2004/03/23"), ("瓶詰め", "2026/07"), ("熟成年数", "22年"),
                  ("樽", "Refill Bourbon Cask（リフィル・バーボン樽）"), ("樽番号", "#25"), ("本数", "265本"),
                  ("容量", "700ml"), ("アルコール度数", "52%"), ("その他", "Natural Colour（ノンカラー）、Unchill-filtered（ノンチルフィルター）")],
            body=["10周年を迎えたWhisky Fest TAKAOが先週閉幕しました。今年の記念ボトル2本は、もうお試しになりましたか？",
                  "ここで少し面白いエピソードをひとつ。実は第1回の記念ボトルのひとつもBowmoreでした。そして10周年を迎えた今年、再びBowmoreが選ばれたのです。10年の歳月を越えて響き合うような巡り合わせは、このフェスティバルにとっても特別な意味を持っています。",
                  "85スカイタワーから駁二芸術特区、そしてMLDへ。この10年で会場は変わり、規模も大きくなり、世界中から集まる仲間もどんどん増えました。それでも変わらないのは、ウイスキーへの変わらぬ情熱と愛です。",
                  "この10周年記念の22年熟成Bowmoreは、穏やかな潮気とスモークに、柑橘、アプリコット、マンゴー、そして優しいバターとバニラの甘さが寄り添います。口当たりはまろやかで心地よく、パッションフルーツや蜂蜜、ナッツの風味が広がり、後半に現れるドライラベンダーやミント、ミネラル感が、さらなる優雅さと余韻を添えてくれます。",
                  "前回の記事でご紹介した新道の記念ボトルが「新たな道を切り拓く象徴」だとしたら、このBowmoreは、これまで歩んできた10年の軌跡を静かに振り返る一杯です。",
                  "今夜は、どちらの一杯から始めますか？"],
            notes=[("香り", "穏やかな潮気と優しいスモーク。続いて柔らかな柑橘、アプリコット、リンゴ、マンゴー、そして花の蜜、バター、アーモンド、バニラ。後半にはほのかなドライラベンダー、ミネラル感、カルダモン、ミントとスパイス"),
                   ("味わい", "まろやかな口当たり。ほのかな塩味、グレープフルーツ、パッションフルーツ、柑橘、モルト、蜂蜜、ナッツ、バニラ、ミントとペッパー"),
                   ("余韻", "中程度で長く続く余韻。穏やかな潮気、柑橘、ライチ、マンゴー、メロンのような甘い果実香に、バター、フローラル、バニラ、ミネラル感、ほのかなドライラベンダー、カルダモンとペッパー")]),
        "ko": dict(
            title="Bowmore 22년 × Whisky Fest TAKAO 2026 10주년 기념 보틀 (Refill Bourbon Cask #25)",
            lead="제1회 기념 보틀 중 하나가 Bowmore였고, 제10회에 다시 Bowmore가 선정되었습니다. 10년의 세월을 잇는 한 병입니다.",
            desc="The Whisk(e)y Fest Takao 2026 – 10th Anniversary. 아일라 Bowmore 증류소의 22년 숙성 싱글 몰트로, 2004년 증류, 2026년 병입, Refill Bourbon Cask #25, 265병, 52%, The Drunken Master의 독립 병입입니다. 제10회 Whisky Fest TAKAO 기념 보틀을 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="제10회 Whisky Fest TAKAO 기념 보틀. 아일라 Bowmore 22년 숙성, Refill Bourbon Cask #25, 265병, 52%.",
            alt="Bowmore 22년 Whisky Fest TAKAO 2026 10주년 기념 보틀. 잔을 든 아르누보풍 여인이 그려진 라벨. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="The Whisk(e)y Fest Takao 2026 – 10th Anniversary Bowmore 22 Years Old, Refill Bourbon Cask #25.",
            info=[("증류소", "Bowmore Distillery (스코틀랜드 아일라)"), ("유형", "Islay Single Malt Scotch Whisky (아일라 싱글 몰트 스카치위스키)"),
                  ("보틀링", "The Whisk(e)y Fest Takao 2026 – 10th Anniversary (제10회 Whisky Fest TAKAO 기념 보틀)"),
                  ("보틀러", "The Drunken Master Whisky Co., Ltd. (醉俠, 독립 병입)"),
                  ("증류", "2004/03/23"), ("병입", "2026/07"), ("숙성", "22년"),
                  ("캐스크", "Refill Bourbon Cask (리필 버번 캐스크)"), ("캐스크 번호", "#25"), ("병 수", "265병"),
                  ("용량", "700ml"), ("도수", "52%"), ("기타", "Natural Colour (무색소), Unchill-filtered (비냉각 여과)")],
            body=["10주년을 맞은 Whisky Fest TAKAO가 지난주 막을 내렸습니다. 올해 선보인 두 종류의 기념 보틀, 다들 맛보셨나요?",
                  "흥미로운 이야기를 하나 전해드리자면, 제1회 기념 보틀 중 하나가 바로 Bowmore였습니다. 그리고 10주년을 맞은 올해, 다시 한번 Bowmore가 선정되며 10년의 세월을 잇는 뜻깊은 한 병이 되었습니다.",
                  "지난 10년간 85 빌딩에서 보얼예술특구(Pier-2), 그리고 MLD까지 행사장도 바뀌고 규모도 커졌으며, 세계 각지에서 찾아오는 친구들도 점점 늘어났습니다. 하지만 변하지 않은 단 한 가지는 위스키를 향한 열정과 사랑입니다.",
                  "이번 10주년 한정 22년 숙성 Bowmore는 은은한 해풍의 짠 내음과 스모크에 시트러스, 살구, 망고, 그리고 부드러운 버터와 바닐라의 달콤함이 어우러집니다. 입안에서는 둥글고 편안하게 넘어가며 패션프루트, 꿀, 견과류의 풍미가 퍼지고, 후반부의 드라이 라벤더, 민트, 미네랄 노트가 우아하고 여유로운 여운을 더해 줍니다.",
                  "지난 글에서 소개해 드린 Shindo 기념 보틀이 새로운 길을 개척한다는 의미를 담고 있다면, 이 Bowmore는 지난 10년간 걸어온 발자취를 조용히 되돌아보는 한 잔입니다.",
                  "오늘 밤, 어느 잔부터 시작하시겠어요?"],
            notes=[("향", "은은한 해풍의 짠 내음과 부드러운 스모크에 이어, 포근한 시트러스, 살구, 사과, 망고, 그리고 꽃꿀, 버터, 아몬드, 바닐라가 펼쳐집니다. 후반부에는 은은한 드라이 라벤더, 미네랄, 카다멈, 민트와 향신료가 느껴집니다."),
                   ("맛", "둥글고 부드러운 질감. 은은한 짠맛, 자몽, 패션프루트, 시트러스, 몰트, 꿀, 견과류, 바닐라, 민트와 후추."),
                   ("피니시", "중간 길이의 길게 이어지는 여운. 은은한 짠 내음, 시트러스, 리치, 망고와 달콤한 멜론 향에 이어 버터, 플로럴, 바닐라, 미네랄, 은은한 드라이 라벤더, 카다멈과 후추.")]),
    },
), dict(
    slug="shindo-mizunara-whisky-fest-takao-2026", date="2026-12-04", img="shindo-mizunara-10766",
    about="Shindo Distillery × Whisky Fest TAKAO 2026 Anniversary Bottling, 3 Years Old, 1st Fill Mizunara Cask #10766",
    text={
        "zh": dict(
            title="新道蒸溜所 × Whisky Fest TAKAO 2026 十週年紀念裝瓶（3 年水楢單桶 #10766）",
            lead="兩百多年老酒造篠崎走出的新道，與走到第十屆的高雄威士忌嘉年華，一起裝進這瓶水楢單桶。",
            desc="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling：福岡新道蒸溜所 Shindo Distillery 3 年單一麥芽，2023 年蒸餾、2026 年裝瓶，1st Fill Mizunara Cask #10766，198 瓶，62%。第十屆高雄威士忌嘉年華紀念裝瓶，在高雄 Nova Whisky Bar 喝得到。",
            summary="第十屆 Whisky Fest TAKAO 紀念裝瓶，福岡新道蒸溜所 3 年水楢單桶 #10766，198 瓶，62%。",
            alt="Shindo Distillery 新道蒸溜所 Whisky Fest TAKAO 2026 紀念裝瓶，酒標上是扛著酒桶的相撲力士與神社，背景是 Nova Whisky Bar 的酒架",
            fig="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling，1st Fill Mizunara Cask #10766。",
            info=[("酒廠", "新道蒸溜所 Shindo Distillery（日本福岡）"), ("類型", "Single Malt Japanese Whisky（單一麥芽日本威士忌）"),
                  ("裝瓶", "SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling（第十屆高雄威士忌嘉年華紀念裝瓶）"),
                  ("蒸餾", "2023/03"), ("裝瓶日期", "2026/09"), ("酒齡", "3 年"),
                  ("桶型", "1st Fill Mizunara Cask（初次填裝水楢桶）"), ("桶號", "#10766"), ("瓶數", "198 瓶"),
                  ("容量", "700ml"), ("酒精度", "62%")],
            body=["第十屆 Whisky Fest TAKAO 即將在這個週末於 MLD 台鋁晶綺盛宴登場。",
                  "這次現場會有兩款紀念裝瓶販售，其中一款就是這瓶 Shindo Distillery 新道蒸溜所 3 年水楢桶單桶威士忌。",
                  "「新道」原本是酒廠所在地的地名，但對背後擁有兩百多年歷史的福岡老酒造篠崎而言，也代表著一份新的挑戰，想替自己、也替日本威士忌走出一條新的路。",
                  "同樣的，高雄威士忌嘉年華從 2017 年舉辦至今，今年正式迎來第十屆，也在高雄走出了屬於自己的一條路。",
                  "這瓶聞起來有甜美的青蘋果、香蕉與李子果香，伴隨柔和的奶油、巧克力與堅果香氣，後段浮出木頭傢俱、薄荷和一點椰子。入口以李子與瓜果的清甜為主，帶有麥芽、蜂蜜與香草的甜香，最後留下青蘋果、淡淡的椰子、木質與辛香料，細長而舒服。",
                  "不管是週末逛展前先暖身，還是單純好奇新道的水楢單桶，都可以先來 Nova 慢慢喝一杯。"],
            notes=[("香氣", "甜美的青蘋果、香蕉、李子和果乾，接著是柔順的奶油、巧克力、堅果、香草和淡淡的蜂蜜甜香，後段是木頭傢俱、薄荷、些微椰子和香料"),
                   ("口感", "中等口感。剛入口先感受到李子和瓜果甜香、蘋果、柑橘、麥芽、蜂蜜、堅果、香草和淡淡木質香氣"),
                   ("尾韻", "中等細長尾韻。青蘋果、西洋梨、李子、麥芽、香草草本、薑、木質、椰子與辛香料")]),
        "en": dict(
            title="Shindo Distillery × Whisky Fest TAKAO 2026 Anniversary Bottling (3-Year-Old Mizunara Single Cask #10766)",
            lead="A new path from Shinozaki, a Fukuoka brewer of over 200 years, bottled for the 10th edition of Kaohsiung's own whisky festival.",
            desc="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling: a 3-year-old single malt from Shindo Distillery in Fukuoka, distilled 2023, bottled 2026, 1st Fill Mizunara Cask #10766, 198 bottles, 62%. A commemorative bottling for the 10th Whisky Fest TAKAO, pouring at Nova Whisky Bar, Kaohsiung.",
            summary="Commemorative bottling for the 10th Whisky Fest TAKAO: a 3-year-old Mizunara single cask (#10766) from Shindo Distillery, Fukuoka. 198 bottles, 62%.",
            alt="Shindo Distillery Whisky Fest TAKAO 2026 commemorative bottle, its label showing a sumo wrestler carrying a cask before a shrine, in front of the shelves at Nova Whisky Bar",
            fig="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling, 1st Fill Mizunara Cask #10766.",
            info=[("Distillery", "Shindo Distillery (Fukuoka, Japan)"), ("Type", "Single Malt Japanese Whisky"),
                  ("Bottling", "SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling"),
                  ("Distilled", "2023/03"), ("Bottled", "2026/09"), ("Age", "3 years"),
                  ("Cask type", "1st Fill Mizunara Cask"), ("Cask number", "#10766"), ("Bottles", "198"),
                  ("Volume", "700ml"), ("ABV", "62%")],
            body=["The 10th edition of Whisky Fest TAKAO takes place this weekend at MLD Jubilee Hall in Kaohsiung.",
                  "Two commemorative bottlings will be available at the festival, one of which is this 3-year-old Mizunara single cask whisky from Shindo Distillery in Fukuoka, Japan.",
                  "The name “Shindo” (新道), meaning “a new path,” originally comes from the locality where the distillery is situated. For Shinozaki, the traditional Fukuoka brewing company with over 200 years of history behind the distillery, it also represents a new challenge: the ambition to forge a new path for both the company and Japanese whisky.",
                  "In much the same way, Whisky Fest TAKAO has been forging its own path in Kaohsiung since its inaugural edition in 2017, reaching its 10th edition this year.",
                  "On the nose, sweet aromas of green apple, banana and plum are accompanied by soft notes of cream, chocolate and nuts, gradually giving way to polished wooden furniture, mint and a touch of coconut.",
                  "The palate opens with the refreshing sweetness of plum and melon, complemented by malt, honey and vanilla. Green apple, subtle coconut, oak and spices remain on the finish, leaving a delicate and pleasantly lingering aftertaste.",
                  "Whether you're looking to enjoy a dram before this weekend's festival or simply curious about Shindo Distillery's Mizunara single cask, you're welcome to take your time and discover it at Nova."],
            notes=[("Nose", "Sweet green apple, banana, plum and dried fruits, followed by soft creamy notes, chocolate, nuts, vanilla and a hint of honey. Later, wooden furniture, mint, subtle coconut and spices."),
                   ("Palate", "Medium-bodied. Sweet plum and melon notes, followed by apple, citrus, malt, honey, nuts, vanilla and subtle woody notes."),
                   ("Finish", "Medium and lingering. Green apple, pear, plum, malt, vanilla, herbs, ginger, woody notes, coconut and spices.")]),
        "ja": dict(
            title="新道蒸溜所 × Whisky Fest TAKAO 2026 10周年記念ボトル（3年 ミズナラシングルカスク #10766）",
            lead="200年以上続く福岡の酒造・篠崎が切り開く「新しい道」。第10回を迎えた高雄のウイスキーフェスティバルの記念ボトルです。",
            desc="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling。福岡・新道蒸溜所 Shindo Distillery の3年熟成シングルモルト。2023年蒸溜、2026年瓶詰め、1st Fill Mizunara Cask #10766、198本、62%。第10回 Whisky Fest TAKAO の記念ボトルを、高雄の Nova Whisky Bar で味わえます。",
            summary="第10回 Whisky Fest TAKAO の記念ボトル。福岡・新道蒸溜所の3年熟成ミズナラシングルカスク #10766、198本、62%。",
            alt="新道蒸溜所 Whisky Fest TAKAO 2026 記念ボトル。樽を担ぐ力士と神社が描かれたラベル。背景は Nova Whisky Bar のボトル棚",
            fig="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling、1st Fill Mizunara Cask #10766。",
            info=[("蒸溜所", "新道蒸溜所 Shindo Distillery（福岡）"), ("タイプ", "Single Malt Japanese Whisky（シングルモルト ジャパニーズウイスキー）"),
                  ("ボトリング", "SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling（第10回 Whisky Fest TAKAO 記念ボトル）"),
                  ("蒸溜", "2023/03"), ("瓶詰め", "2026/09"), ("熟成年数", "3年"),
                  ("樽", "1st Fill Mizunara Cask（ファーストフィル・ミズナラ樽）"), ("樽番号", "#10766"), ("本数", "198本"),
                  ("容量", "700ml"), ("アルコール度数", "62%")],
            body=["今週末、MLD台鋁晶綺盛宴にて、第10回 Whisky Fest TAKAO が開催されます。",
                  "今回の会場では2種類の記念ボトルが販売されます。そのうちの1本が、日本・福岡の新道蒸溜所による3年熟成のミズナラシングルカスクウイスキーです。",
                  "「新道」という名前は、もともと蒸溜所がある土地の地名に由来しています。しかし、その背景にある200年以上の歴史を持つ福岡の老舗酒造会社「篠崎」にとっては、新たな挑戦を意味する名前でもあります。自分たち自身のために、そしてジャパニーズウイスキーのためにも、新しい道を切り開いていきたいという思いが込められています。",
                  "同じように、Whisky Fest TAKAO も2017年の初開催から今年で第10回を迎え、高雄で独自の道を歩み続けてきました。",
                  "香りは、青リンゴ、バナナ、プラムの甘い果実香に、柔らかなクリーム、チョコレート、ナッツが重なります。次第に木製家具を思わせるウッディな香りやミント、ほのかなココナッツが現れます。",
                  "口に含むと、プラムやメロンの爽やかな甘みを中心に、モルト、蜂蜜、バニラの甘さが広がります。最後には青リンゴ、ほのかなココナッツ、ウッディな香りとスパイスが、繊細で心地よい余韻を残します。",
                  "週末のウイスキーフェスティバルを前にひと足早く楽しみたい方も、新道蒸溜所のミズナラシングルカスクが気になる方も、ぜひNovaでゆっくりと一杯お楽しみください。"],
            notes=[("香り", "甘い青リンゴ、バナナ、プラム、ドライフルーツ。続いて柔らかなクリーム、チョコレート、ナッツ、バニラ、ほのかな蜂蜜。後半は木製家具、ミント、ほのかなココナッツとスパイス"),
                   ("味わい", "ミディアムボディ。口に含むとプラムやメロンの甘み、続いてリンゴ、シトラス、モルト、蜂蜜、ナッツ、バニラ、ほのかなウッディさ"),
                   ("余韻", "ミディアムで長く続く余韻。青リンゴ、洋梨、プラム、モルト、バニラ、ハーブ、ジンジャー、ウッディ、ココナッツ、スパイス")]),
        "ko": dict(
            title="신도 증류소 × Whisky Fest TAKAO 2026 10주년 기념 보틀 (3년 미즈나라 싱글 캐스크 #10766)",
            lead="200년 넘는 역사의 후쿠오카 주조업체 시노자키가 여는 ‘새로운 길’. 제10회를 맞은 가오슝 위스키 페스티벌의 기념 보틀입니다.",
            desc="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling. 후쿠오카 신도 증류소 Shindo Distillery의 3년 숙성 싱글 몰트로, 2023년 증류, 2026년 병입, 1st Fill Mizunara Cask #10766, 198병, 62%. 제10회 Whisky Fest TAKAO 기념 보틀을 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="제10회 Whisky Fest TAKAO 기념 보틀. 후쿠오카 신도 증류소의 3년 숙성 미즈나라 싱글 캐스크 #10766, 198병, 62%.",
            alt="신도 증류소 Whisky Fest TAKAO 2026 기념 보틀. 캐스크를 짊어진 스모 선수와 신사가 그려진 라벨. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling, 1st Fill Mizunara Cask #10766.",
            info=[("증류소", "신도 증류소 Shindo Distillery (일본 후쿠오카)"), ("유형", "Single Malt Japanese Whisky (싱글 몰트 재패니즈 위스키)"),
                  ("보틀링", "SHINDO × WHISKY FEST TAKAO 2026 Anniversary Bottling (제10회 Whisky Fest TAKAO 기념 보틀)"),
                  ("증류", "2023/03"), ("병입", "2026/09"), ("숙성", "3년"),
                  ("캐스크", "1st Fill Mizunara Cask (퍼스트 필 미즈나라 캐스크)"), ("캐스크 번호", "#10766"), ("병 수", "198병"),
                  ("용량", "700ml"), ("도수", "62%")],
            body=["제10회 Whisky Fest TAKAO가 이번 주말 MLD에서 개최됩니다.",
                  "이번 행사에서는 두 종류의 기념 보틀이 판매될 예정입니다. 그중 하나가 바로 일본 후쿠오카의 Shindo Distillery에서 선보이는 3년 숙성 Mizunara 싱글 캐스크 위스키입니다.",
                  "‘Shindo(新道)’는 본래 증류소가 위치한 지역의 지명입니다. 하지만 200년이 넘는 역사를 지닌 후쿠오카의 전통 주조업체 시노자키(篠崎)에게는 새로운 도전을 의미하기도 합니다. 자신들만의 길을 개척하는 동시에 일본 위스키에도 새로운 길을 열고자 하는 뜻이 담겨 있습니다.",
                  "Whisky Fest TAKAO 역시 2017년 처음 개최된 이후 올해로 제10회를 맞이하며, 가오슝에서 자신만의 길을 꾸준히 걸어왔습니다.",
                  "향에서는 달콤한 청사과, 바나나, 자두의 과일 향과 함께 부드러운 크림, 초콜릿, 견과류 향이 느껴집니다. 뒤이어 목재 가구를 연상시키는 우디함과 민트, 은은한 코코넛 향이 나타납니다.",
                  "입안에서는 자두와 멜론의 산뜻한 단맛을 중심으로 몰트, 꿀, 바닐라의 달콤함이 어우러집니다. 마지막에는 청사과, 은은한 코코넛, 우디함과 향신료가 섬세하고 기분 좋은 여운을 남깁니다.",
                  "주말 위스키 페스티벌을 앞두고 미리 한 잔 즐기고 싶으신 분도, Shindo Distillery의 Mizunara 싱글 캐스크가 궁금하신 분도 Nova에서 천천히 즐겨보세요."],
            notes=[("향", "달콤한 청사과, 바나나, 자두, 말린 과일. 이어서 부드러운 크림, 초콜릿, 견과류, 바닐라와 은은한 꿀. 후반에는 목재 가구, 민트, 은은한 코코넛과 향신료"),
                   ("맛", "미디엄 바디. 첫 모금에 달콤한 자두와 멜론, 이어서 사과, 시트러스, 몰트, 꿀, 견과류, 바닐라와 은은한 우디함"),
                   ("피니시", "미디엄, 길게 이어지는 여운. 청사과, 서양배, 자두, 몰트, 바닐라, 허브, 생강, 우디함, 코코넛, 향신료")]),
    },
), dict(
    slug="ichiros-malt-grain-world-blended-limited-edition", date="2026-11-29", img="ichiros-malt-grain-limited",
    about="Ichiro's Malt & Grain World Blended Whisky Limited Edition (Chichibu, Blue Label)",
    text={
        "zh": dict(
            title="Ichiro's Malt & Grain World Blended Whisky Limited Edition（藍標）",
            lead="開啟日本工藝威士忌時代的秩父蒸溜所，創辦人肥土伊知郎以秩父麥芽為核心調和的世界調和威士忌。",
            desc="Ichiro's Malt & Grain World Blended Whisky Limited Edition（俗稱「藍標」），秩父蒸溜所創辦人肥土伊知郎以秩父麥芽為核心，調和世界各地的麥芽與穀物原酒，48%，非冷凝過濾、無添加色素。在高雄 Nova Whisky Bar 喝得到。",
            summary="秩父蒸溜所創辦人肥土伊知郎調和的「藍標」，以秩父麥芽為核心，調和世界各地的麥芽與穀物原酒，48%。",
            alt="Ichiro's Malt & Grain World Blended Whisky Limited Edition 酒瓶，深藍色酒標上有金色葉片，背景是 Nova Whisky Bar 的酒架",
            fig="俗稱「藍標」的 Ichiro's Malt & Grain Limited Edition，非冷凝過濾、無添加色素。",
            info=[("類型", "World Blended Whisky（世界調和威士忌）"), ("核心原酒", "秩父蒸溜所 Chichibu Distillery 麥芽原酒"),
                  ("調和", "肥土伊知郎 Ichiro Akuto（秩父蒸溜所創辦人）"), ("其他", "Non Chill-filtered（非冷凝過濾）、Non Coloured（無添加色素）"),
                  ("容量", "700ml"), ("酒精度", "48%")],
            body=["昨晚的選舉結果，幾家歡樂幾家愁，也意味著有些縣市即將迎來新的分水嶺。",
                  "說到分水嶺，2008 年開張的 Chichibu 秩父蒸溜所，正是日本威士忌新舊世代的關鍵轉折。自 1973 年白州與富士御殿場成立後，日本整整 35 年沒有新業者踏入威士忌界；秩父在低潮中誕生，從此揭開日本工藝威士忌浪潮的序幕。",
                  "想聽創辦人肥土伊知郎的故事，推薦去聽 Podcast《業務用威士忌指南》【EP101】秩父蒸溜所，讓主持人 David 娓娓道來。",
                  "今晚這瓶 Ichiro's Malt & Grain World Blended Whisky Limited Edition（俗稱「藍標」），以秩父麥芽為核心，調和世界各地的麥芽與穀物原酒。",
                  "香氣明亮，帶著柑橘、香蕉、蜜餞鹹甜與烤杏仁；入口輕盈，浮現淡淡煙燻烏梅、麥芽、奶油與堅果，最後以焦糖、木質與辛香收尾。不同個性的原酒，在這杯裡取得了恰到好處的平衡。",
                  "就用這杯調和威士忌，為這週激情的選舉，畫上一個平靜的逗號吧。"],
            notes=[("酒色", "酒黃色"),
                   ("香氣", "清新明亮的柑橘、香蕉、李子、蘋果和些微蜜餞鹹甜香，接著是麥芽、蜜糖糖漿、花香、烤杏仁、堅果和香草，後段是新鮮木質氣息與辛香料"),
                   ("口感", "輕盈口感。剛入口瞬間感受到淡淡的煙燻烏梅、柑橘、白葡萄乾、麥芽、奶油、堅果、甘草、薑與胡椒"),
                   ("尾韻", "中等尾韻。柑橘、蜜餞鹹甜感、香蕉、麥芽、焦糖、堅果、乾草、木質、豆蔻與辛香料")]),
        "en": dict(
            title="Ichiro's Malt & Grain World Blended Whisky Limited Edition (“Blue Label”)",
            lead="From Chichibu, the distillery that opened Japan's craft whisky era: a world blend built by founder Ichiro Akuto around Chichibu malt.",
            desc="Ichiro's Malt & Grain World Blended Whisky Limited Edition, known as the “Blue Label”: blended by Chichibu founder Ichiro Akuto around Chichibu malt with malt and grain whiskies from around the world. 48%, non chill-filtered, no added colour. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="The “Blue Label” blended by Chichibu founder Ichiro Akuto: Chichibu malt at its core, with malt and grain whiskies from around the world. 48%.",
            alt="Bottle of Ichiro's Malt & Grain World Blended Whisky Limited Edition with a gold leaf on a deep blue label, in front of the shelves at Nova Whisky Bar",
            fig="Ichiro's Malt & Grain Limited Edition, the “Blue Label” — non chill-filtered, no added colour.",
            info=[("Type", "World Blended Whisky"), ("Core whisky", "Chichibu Distillery malt"),
                  ("Blender", "Ichiro Akuto, founder of Chichibu Distillery"), ("Notes", "Non chill-filtered, non coloured"),
                  ("Volume", "700ml"), ("ABV", "48%")],
            body=["Last night's local elections in Taiwan brought joy to some and disappointment to others, while marking a new turning point for several cities and regions.",
                  "Speaking of turning points, the opening of Chichibu Distillery in 2008 marked a watershed between the old and new generations of Japanese whisky.",
                  "Following the establishment of Hakushu and Fuji Gotemba in 1973, it took another 35 years for a new whisky producer to enter the Japanese industry. Born during a downturn in the Japanese whisky market, Chichibu helped usher in a new era of Japanese craft whisky.",
                  "If you're curious about how founder Ichiro Akuto established Chichibu Distillery, we recommend EP101 of the podcast 《業務用威士忌指南》, where host David shares the story behind the distillery.",
                  "Tonight's whisky is Ichiro's Malt & Grain World Blended Whisky Limited Edition, affectionately known as the “Blue Label”. Built around Chichibu malt, it brings together malt and grain whiskies from around the world.",
                  "Bright citrus and banana aromas mingle with sweet-and-salty preserved fruit and roasted almonds. The palate is light, revealing subtle smoky plum, malt, cream and nuts, before finishing with caramel, wood and spices.",
                  "Whiskies with distinct personalities come together in a beautifully balanced dram.",
                  "Tonight, let this blended whisky offer a quiet comma after a week of heated election passions."],
            notes=[("Colour", "Gold"),
                   ("Nose", "Fresh, bright notes of citrus, banana, plum and apple, with a hint of sweet-and-salty preserved fruit, followed by malt, honey syrup, florals, roasted almonds, nuts and vanilla. Later, fresh woody notes and spices."),
                   ("Palate", "Light mouthfeel. Subtle notes of smoky preserved plum on entry, followed by citrus, golden raisins, malt, cream, nuts, liquorice, ginger and pepper."),
                   ("Finish", "Medium. Citrus, sweet-and-salty preserved fruit, banana, malt, caramel, nuts, hay, woody notes, cardamom and spices.")]),
        "ja": dict(
            title="イチローズモルト＆グレーン ワールドブレンデッドウイスキー リミテッドエディション（ブルーラベル）",
            lead="日本のクラフトウイスキー時代を切り開いた秩父蒸溜所。創業者・肥土伊知郎氏が秩父のモルトを核にブレンドしたワールドブレンデッドウイスキー。",
            desc="「ブルーラベル」の愛称で親しまれる Ichiro's Malt & Grain World Blended Whisky Limited Edition。秩父蒸溜所の創業者・肥土伊知郎氏が、秩父のモルト原酒を核に世界各地のモルトとグレーンをブレンド。48%、ノンチルフィルター、ノンカラー。高雄の Nova Whisky Bar で味わえます。",
            summary="秩父蒸溜所の創業者・肥土伊知郎氏による「ブルーラベル」。秩父のモルトを核に、世界各地のモルトとグレーンをブレンド。48%。",
            alt="濃紺のラベルに金色の葉が描かれた Ichiro's Malt & Grain World Blended Whisky Limited Edition のボトル。背景は Nova Whisky Bar のボトル棚",
            fig="「ブルーラベル」の愛称で知られる Ichiro's Malt & Grain Limited Edition。ノンチルフィルター、ノンカラー。",
            info=[("タイプ", "World Blended Whisky（ワールドブレンデッドウイスキー）"), ("核となる原酒", "秩父蒸溜所 Chichibu Distillery のモルト原酒"),
                  ("ブレンダー", "肥土伊知郎 Ichiro Akuto（秩父蒸溜所創業者）"), ("その他", "Non Chill-filtered（ノンチルフィルター）、Non Coloured（ノンカラー）"),
                  ("容量", "700ml"), ("アルコール度数", "48%")],
            body=["昨夜の台湾の地方選挙。喜ぶ人もいれば、肩を落とす人も。そして、いくつかの都市や地域は新たな転換点を迎えようとしています。",
                  "転換点といえば、2008年に操業を開始した秩父蒸溜所も、ジャパニーズウイスキーの新旧世代を分ける重要な存在です。",
                  "1973年に白州蒸溜所と富士御殿場蒸溜所が誕生して以来、日本のウイスキー業界に新たな造り手が参入するまで、実に35年もの歳月が流れました。",
                  "ウイスキー市場の低迷期に誕生した秩父蒸溜所は、その後の日本のクラフトウイスキーブームの幕開けを告げる存在となりました。",
                  "創業者・肥土伊知郎氏がどのようにして秩父蒸溜所を立ち上げたのか。興味のある方には、ポッドキャスト『業務用威士忌指南』のEP101「秩父蒸溜所特集」がおすすめです。ホストのDavidが、その物語をじっくりと語ってくれます。",
                  "今夜ご紹介するのは、「ブルーラベル」の愛称でも親しまれているイチローズモルト＆グレーン ワールドブレンデッドウイスキー リミテッドエディション。",
                  "秩父のモルト原酒を核に、世界各地のモルトとグレーンウイスキーをブレンドした一本です。",
                  "柑橘やバナナの明るい果実香に、甘じょっぱい果実の砂糖漬けとローストアーモンドの香り。軽やかな口当たりから、ほのかなスモーキーさを伴う梅、モルト、クリーム、ナッツが広がり、キャラメル、ウッディな香り、スパイスへと続きます。",
                  "それぞれ異なる個性を持つ原酒が、一杯の中で絶妙なバランスを奏でています。",
                  "今夜はこのブレンデッドウイスキーとともに、選挙の熱気に包まれた一週間に、穏やかなひと息を。"],
            notes=[("色", "ゴールド"),
                   ("香り", "爽やかで明るいシトラス、バナナ、プラム、リンゴにほのかな甘じょっぱい果物の砂糖漬け。続いてモルト、ハニーシロップ、フローラル、ローストアーモンド、ナッツ、バニラ。後半はフレッシュなウッディさとスパイス"),
                   ("味わい", "軽やかな口当たり。口に含んだ瞬間にほのかなスモーキーな梅、続いてシトラス、ゴールデンレーズン、モルト、クリーム、ナッツ、リコリス、ジンジャー、ペッパー"),
                   ("余韻", "ミディアム。シトラス、甘じょっぱい果物の砂糖漬け、バナナ、モルト、キャラメル、ナッツ、干し草、ウッディ、カルダモン、スパイス")]),
        "ko": dict(
            title="Ichiro's Malt & Grain World Blended Whisky Limited Edition ‘블루 라벨’",
            lead="일본 크래프트 위스키 시대를 연 치치부 증류소. 창립자 이치로 아쿠토가 치치부 몰트를 중심으로 블렌딩한 월드 블렌디드 위스키.",
            desc="‘블루 라벨’이라는 애칭으로 알려진 Ichiro's Malt & Grain World Blended Whisky Limited Edition. 치치부 증류소 창립자 이치로 아쿠토가 치치부 몰트를 중심으로 세계 각지의 몰트와 그레인 위스키를 블렌딩했습니다. 48%, 논칠필터, 무착색. 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="치치부 증류소 창립자 이치로 아쿠토의 ‘블루 라벨’. 치치부 몰트를 중심으로 세계 각지의 몰트와 그레인 위스키를 블렌딩, 48%.",
            alt="짙은 남색 라벨에 금색 나뭇잎이 그려진 Ichiro's Malt & Grain World Blended Whisky Limited Edition 보틀. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="‘블루 라벨’로 알려진 Ichiro's Malt & Grain Limited Edition. 논칠필터, 무착색.",
            info=[("유형", "World Blended Whisky (월드 블렌디드 위스키)"), ("핵심 원주", "치치부 증류소 Chichibu Distillery 몰트 원주"),
                  ("블렌더", "이치로 아쿠토 Ichiro Akuto (치치부 증류소 창립자)"), ("기타", "Non Chill-filtered (논칠필터), Non Coloured (무착색)"),
                  ("용량", "700ml"), ("도수", "48%")],
            body=["어젯밤 대만 지방선거 결과에 누군가는 웃고, 누군가는 아쉬움을 느꼈습니다. 동시에 몇몇 도시와 지역은 새로운 전환점을 맞이하게 되었죠.",
                  "전환점이라 하면, 2008년 문을 연 치치부(Chichibu) 증류소 역시 일본 위스키의 구세대와 신세대를 잇는 중요한 분수령이었습니다.",
                  "1973년 하쿠슈(Hakushu)와 후지 고텐바(Fuji Gotemba) 증류소가 설립된 이후, 일본 위스키 업계에 새로운 제조업체가 등장하기까지 무려 35년이 걸렸습니다. 일본 위스키 시장이 침체되어 있던 시기에 탄생한 치치부는 이후 일본 크래프트 위스키 시대의 서막을 열었습니다.",
                  "창립자 이치로 아쿠토(Ichiro Akuto)가 어떻게 치치부 증류소를 세웠는지 궁금하시다면, 진행자 David가 들려주는 팟캐스트 《業務用威士忌指南》의 EP101 치치부 증류소 특집을 추천합니다.",
                  "오늘 밤 소개할 위스키는 ‘블루 라벨’이라는 애칭으로도 잘 알려진 Ichiro's Malt & Grain World Blended Whisky Limited Edition입니다. 치치부 몰트 원주를 중심으로 세계 각지의 몰트와 그레인 위스키를 블렌딩한 제품입니다.",
                  "밝고 산뜻한 감귤과 바나나 향에 달콤하면서도 짭조름한 과일 절임과 구운 아몬드 향이 어우러집니다. 가벼운 질감으로 시작해 은은한 훈연 매실, 몰트, 크림과 견과류의 풍미가 이어지며, 캐러멜과 우디함, 향신료로 마무리됩니다.",
                  "서로 다른 개성을 지닌 원주들이 한 잔 속에서 절묘한 균형을 이룹니다.",
                  "오늘 밤, 이 블렌디드 위스키 한 잔과 함께 뜨거웠던 선거의 한 주에 평온한 쉼표를 찍어 보는 건 어떨까요?"],
            notes=[("색", "골드"),
                   ("향", "산뜻하고 밝은 시트러스, 바나나, 자두, 사과에 은은한 단짠 과일 절임. 이어서 몰트, 꿀 시럽, 꽃, 구운 아몬드, 견과류, 바닐라, 후반에는 신선한 우디함과 향신료"),
                   ("맛", "가벼운 질감. 첫 모금에 은은한 훈연 매실, 이어서 시트러스, 골든 레이즌, 몰트, 크림, 견과류, 감초, 생강, 후추"),
                   ("피니시", "미디엄. 시트러스, 단짠 과일 절임, 바나나, 몰트, 캐러멜, 견과류, 건초, 우디함, 카다멈, 향신료")]),
    },
), dict(
    slug="smws-138-15-nantou-temptations-tendrils", date="2026-11-28", img="smws-138-15-nantou",
    about="SMWS 138.15 Nantou 6 Years Old, Temptation's Tendrils (1st Fill Ex-Bourbon Barrel)",
    text={
        "zh": dict(
            title="SMWS 138.15 南投 6 年《Temptation's Tendrils 誘惑的藤蔓》",
            lead="台灣威士忌先行者南投酒廠，由蘇格蘭麥芽威士忌協會（SMWS）選桶裝瓶的 6 年單桶。",
            desc="蘇格蘭麥芽威士忌協會（SMWS）138.15《Temptation's Tendrils 誘惑的藤蔓》，南投酒廠 2015 年 8 月蒸餾，6 年，1st Fill Ex-Bourbon Barrel，177 瓶，56.5%，風味分類 Juicy, Oak & Vanilla。台灣威士忌先行者的單一麥芽，在高雄 Nova Whisky Bar 喝得到。",
            summary="台灣威士忌先行者南投酒廠，SMWS 選桶裝瓶的 6 年單桶，1st Fill Ex-Bourbon Barrel，177 瓶，56.5%。",
            alt="SMWS 138.15 Temptation's Tendrils 酒瓶，綠色瓶身與白色酒標，背景是 Nova Whisky Bar 的酒架",
            fig="SMWS 138.15《Temptation's Tendrils》，風味分類 Juicy, Oak & Vanilla。",
            info=[("酒廠", "南投酒廠 Nantou Distillery"), ("裝瓶商", "蘇格蘭麥芽威士忌協會 The Scotch Malt Whisky Society（SMWS）"),
                  ("桶號", "Society Cask No. 138.15"), ("風味分類", "Juicy, Oak & Vanilla"), ("蒸餾", "2015.08.06"), ("酒齡", "6 年"),
                  ("桶型", "1st Fill Ex-Bourbon Barrel（初次填裝波本桶）"), ("瓶數", "177 瓶"), ("酒精度", "56.5%")],
            body=["今天有回家投票嗎？選舉告一段落，不論結果如何，我們都希望這片土地越來越好。",
                  "昨天聊了新世代的貓尾崎蒸溜所，今天把時間往回拉，看看台灣威士忌先行者之一：南投酒廠。",
                  "1978 年，為了協助果農消化過剩的水果而釀造水果酒起家，歷經 921 地震火災重創，於 2008 年開始投入單一麥芽威士忌，開啟新篇章。",
                  "這瓶由蘇格蘭麥芽威士忌協會（SMWS）選桶裝瓶，酒標上的 138 正是南投酒廠專屬編號。酒名「Temptation's Tendrils 誘惑的藤蔓」，彷彿風味如藤蔓般交錯伸展、層層引人探索。",
                  "明亮的柑橘、鳳梨乾與花香，交織著奶油巧克力、堅果與香草；入口柔順，李子、蜂蜜與椰子甜香綻放，尾韻以蜜餞鹹甜、草本苦香、木質與胡椒收束。正如 SMWS 以淡藍色標記的風味調性：Juicy, Oak & Vanilla（果香多汁、橡木與香草）。",
                  "從新世代到先行者，今晚就來 Nova，喝一杯來自這片土地的威士忌吧！"],
            notes=[("香氣", "明亮甜美的柑橘、鳳梨乾與些許甜瓜，接著是花香、麥芽、奶油巧克力、核桃、香草與草本，後段是木質、小荳蔻、菸草、草本與辛香料"),
                   ("口感", "口感柔順。甜美的柑橘與李子，接著是果乾、蜂蜜、花香、奶油巧克力、堅果、杏仁、香草、草本、椰子、木質與胡椒"),
                   ("尾韻", "中等尾韻。柑橘、李子、些許鹹甜蜜餞、花香、麥芽、巧克力、草本苦香、木質與蠟質感、辛香料與胡椒")]),
        "en": dict(
            title="SMWS 138.15 Nantou 6 Years Old, Temptation's Tendrils",
            lead="A 6-year-old single cask from Taiwanese whisky pioneer Nantou Distillery, selected and bottled by the Scotch Malt Whisky Society.",
            desc="SMWS 138.15 “Temptation's Tendrils”: Nantou Distillery, distilled August 2015, 6 years old, 1st Fill Ex-Bourbon Barrel, 177 bottles, 56.5%, flavour profile Juicy, Oak & Vanilla. A single malt from one of Taiwan's whisky pioneers, pouring at Nova Whisky Bar, Kaohsiung.",
            summary="A 6-year-old single cask from Taiwanese pioneer Nantou Distillery, bottled by the SMWS: 1st Fill Ex-Bourbon Barrel, 177 bottles, 56.5%.",
            alt="Bottle of SMWS 138.15 Temptation's Tendrils, green glass with a white label, in front of the shelves at Nova Whisky Bar",
            fig="SMWS 138.15 “Temptation's Tendrils” — flavour profile Juicy, Oak & Vanilla.",
            info=[("Distillery", "Nantou Distillery"), ("Bottler", "The Scotch Malt Whisky Society (SMWS)"),
                  ("Cask number", "Society Cask No. 138.15"), ("Flavour profile", "Juicy, Oak & Vanilla"), ("Distilled", "6 August 2015"), ("Age", "6 years"),
                  ("Cask type", "1st Fill Ex-Bourbon Barrel"), ("Bottles", "177"), ("ABV", "56.5%")],
            body=["Did you make it to the polls today?",
                  "With the election behind us, regardless of the outcome, we all share the hope that the place we call home will continue to grow and thrive.",
                  "Yesterday, we introduced a whisky from Maoweiki Distillery, part of Taiwan's new generation of whisky makers. Today, let's turn back the clock and meet one of the pioneers of Taiwanese whisky: Nantou Distillery.",
                  "Founded in 1978, Nantou began by producing fruit wines to help local farmers make use of surplus fruit. After suffering devastating fire damage during Taiwan's 1999 earthquake, the distillery rebuilt and opened a new chapter in 2008 by embarking on single malt whisky production.",
                  "This bottling was selected by the Scotch Malt Whisky Society (SMWS), with the number 138 on the label identifying Nantou Distillery.",
                  "Named “Temptation's Tendrils,” its flavours seem to intertwine and unfold like delicate tendrils, inviting you to explore them layer by layer.",
                  "Bright, sweet citrus, dried pineapple and floral aromas mingle with creamy chocolate, nuts and vanilla. The palate is smooth, with plum, honey and coconut sweetness unfolding beautifully, followed by sweet-and-salty preserved fruit, gentle herbal bitterness, woody notes and pepper.",
                  "It beautifully reflects the SMWS flavour profile represented by its light blue label: Juicy, Oak & Vanilla.",
                  "From a new generation of distilleries to the pioneers who came before them, join us at Nova tonight and discover a whisky born on this very island."],
            notes=[("Nose", "Bright, sweet citrus notes, dried pineapple and hints of melon, followed by florals, malt, creamy chocolate, walnuts, vanilla and herbs. Later, woody notes, cardamom, tobacco, herbs and spices."),
                   ("Palate", "Smooth mouthfeel. Sweet citrus and plum notes, followed by dried fruits, honey, florals, creamy chocolate, nuts, almonds, vanilla, herbs, coconut, wood and pepper."),
                   ("Finish", "Medium. Citrus, plum, a hint of sweet-and-salty preserved fruit, florals, malt, chocolate, herbal bitterness, woody and waxy notes, spices and pepper.")]),
        "ja": dict(
            title="SMWS 138.15 南投 6年「Temptation's Tendrils（誘惑のつる）」",
            lead="台湾ウイスキーの先駆けのひとつ、南投蒸溜所の6年熟成シングルカスク。スコッチ・モルト・ウイスキー・ソサエティ（SMWS）が樽を選びボトリング。",
            desc="SMWS 138.15「Temptation's Tendrils（誘惑のつる）」。南投蒸溜所、2015年8月蒸溜、6年熟成、1st Fill Ex-Bourbon Barrel、177本、56.5%、フレーバープロファイル Juicy, Oak & Vanilla。台湾ウイスキーの先駆けのシングルモルトを高雄の Nova Whisky Bar で。",
            summary="台湾ウイスキーの先駆け・南投蒸溜所の6年熟成シングルカスク。SMWS ボトリング、1st Fill Ex-Bourbon Barrel、177本、56.5%。",
            alt="緑のボトルに白いラベルの SMWS 138.15 Temptation's Tendrils。背景は Nova Whisky Bar のボトル棚",
            fig="SMWS 138.15「Temptation's Tendrils」、フレーバープロファイル Juicy, Oak & Vanilla。",
            info=[("蒸溜所", "南投蒸溜所 Nantou Distillery"), ("ボトラー", "スコッチ・モルト・ウイスキー・ソサエティ The Scotch Malt Whisky Society（SMWS）"),
                  ("樽番号", "Society Cask No. 138.15"), ("フレーバープロファイル", "Juicy, Oak & Vanilla"), ("蒸溜", "2015年8月6日"), ("熟成年数", "6年"),
                  ("樽", "1st Fill Ex-Bourbon Barrel（ファーストフィル・バーボンバレル）"), ("本数", "177本"), ("アルコール度数", "56.5%")],
            body=["今日は投票に行かれましたか？",
                  "選挙がひと段落しました。結果にかかわらず、私たちが暮らすこの土地がより良くなってほしいという願いは、きっと皆さんも同じではないでしょうか。",
                  "昨日は台湾ウイスキーの新世代、猫尾崎蒸溜所（Maoweiki Distillery）のウイスキーをご紹介しました。",
                  "今日は少し時代をさかのぼり、台湾ウイスキーの先駆けの一つである南投蒸溜所（Nantou Distillery）をご紹介します。",
                  "1978年、農家の余剰果実を有効活用するため、果実酒造りから始まった南投蒸溜所。1999年の台湾大地震では火災による甚大な被害を受けましたが、復興を経て、2008年にシングルモルトウイスキーの製造を開始し、新たな歴史を刻み始めました。",
                  "今回の一本は、スコッチ・モルト・ウイスキー・ソサエティ（SMWS）が樽を選び、ボトリングしたもの。ラベルに記された「138」は、南投蒸溜所を示す固有のコードです。",
                  "「Temptation's Tendrils（誘惑のつる）」という名前のように、さまざまな風味がつるのように絡み合いながら広がり、ひとつずつその奥行きを探りたくなります。",
                  "明るく甘い柑橘類、ドライパイナップル、花の香りに、クリーミーなチョコレート、ナッツ、バニラが重なります。口当たりは滑らかで、プラム、蜂蜜、ココナッツの甘みが広がり、甘じょっぱい果実の砂糖漬け、ほのかなハーブの苦み、ウッディな香りと胡椒の余韻へと続きます。",
                  "まさに、SMWSが淡いブルーで示すフレーバープロファイル「Juicy, Oak & Vanilla（瑞々しい果実味、オークとバニラ）」を感じさせる一本です。",
                  "新世代から先駆者まで。今夜はNovaで、この土地から生まれた台湾ウイスキーを味わってみませんか？"],
            notes=[("香り", "明るく甘いシトラス、ドライパイナップル、ほのかなメロン。続いてフローラル、モルト、クリーミーなチョコレート、クルミ、バニラ、ハーブ。後半はウッディ、カルダモン、タバコ、ハーブ、スパイス"),
                   ("味わい", "なめらかな口当たり。甘いシトラスとプラム、続いてドライフルーツ、蜂蜜、フローラル、クリーミーなチョコレート、ナッツ、アーモンド、バニラ、ハーブ、ココナッツ、ウッド、ペッパー"),
                   ("余韻", "ミディアム。シトラス、プラム、ほのかな甘じょっぱい果物の砂糖漬け、フローラル、モルト、チョコレート、ハーブの苦み、ウッディでワクシーなニュアンス、スパイス、ペッパー")]),
        "ko": dict(
            title="SMWS 138.15 난터우 6년 ‘Temptation's Tendrils(유혹의 덩굴손)’",
            lead="대만 위스키의 선구자 중 하나인 난터우 증류소의 6년 숙성 싱글 캐스크. 스카치 몰트 위스키 소사이어티(SMWS)가 캐스크를 골라 병입했습니다.",
            desc="SMWS 138.15 ‘Temptation's Tendrils(유혹의 덩굴손)’. 난터우 증류소, 2015년 8월 증류, 6년 숙성, 1st Fill Ex-Bourbon Barrel, 177병, 56.5%, 풍미 프로파일 Juicy, Oak & Vanilla. 대만 위스키 선구자의 싱글 몰트를 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="대만 위스키의 선구자 난터우 증류소의 6년 싱글 캐스크. SMWS 병입, 1st Fill Ex-Bourbon Barrel, 177병, 56.5%.",
            alt="초록색 병에 흰색 라벨의 SMWS 138.15 Temptation's Tendrils 보틀. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="SMWS 138.15 ‘Temptation's Tendrils’, 풍미 프로파일 Juicy, Oak & Vanilla.",
            info=[("증류소", "난터우 증류소 Nantou Distillery"), ("보틀러", "스카치 몰트 위스키 소사이어티 The Scotch Malt Whisky Society(SMWS)"),
                  ("캐스크 번호", "Society Cask No. 138.15"), ("풍미 프로파일", "Juicy, Oak & Vanilla"), ("증류", "2015년 8월 6일"), ("숙성", "6년"),
                  ("캐스크", "1st Fill Ex-Bourbon Barrel (퍼스트 필 버번 배럴)"), ("병 수", "177병"), ("도수", "56.5%")],
            body=["오늘 투표하고 오셨나요?",
                  "선거가 끝났습니다. 결과와 상관없이 우리가 살아가는 이 땅이 더 나은 곳이 되기를 바라는 마음은 모두 같을 것입니다.",
                  "어제는 대만의 새로운 세대인 마오웨이키 증류소(Maoweiki Distillery)의 위스키를 소개했습니다. 오늘은 시간을 조금 거슬러 올라가 대만 위스키의 선구자 중 하나인 난터우 증류소(Nantou Distillery)를 만나보려 합니다.",
                  "1978년, 과일 농가의 잉여 생산물을 활용하기 위해 과실주를 만들기 시작한 난터우 증류소. 1999년 대만 대지진 당시 화재로 큰 피해를 입었지만, 이를 극복하고 2008년 싱글 몰트 위스키 생산에 나서며 새로운 장을 열었습니다.",
                  "이번 위스키는 스카치 몰트 위스키 소사이어티(SMWS)가 캐스크를 선정해 병입한 제품으로, 라벨에 적힌 138은 난터우 증류소의 고유 코드입니다.",
                  "‘Temptation's Tendrils(유혹의 덩굴손)’라는 이름처럼, 풍미가 덩굴손처럼 서로 얽히며 뻗어나가 한 겹씩 탐색하고 싶어지는 위스키입니다.",
                  "밝고 달콤한 감귤류와 말린 파인애플, 꽃향에 크리미한 초콜릿, 견과류와 바닐라가 어우러집니다. 부드러운 목 넘김과 함께 자두, 꿀, 코코넛의 달콤함이 피어나고, 달콤하면서도 짭조름한 과일 절임, 허브의 은은한 쌉쌀함, 우디함과 후추의 여운으로 마무리됩니다.",
                  "SMWS가 하늘색으로 표시하는 풍미 프로파일인 ‘Juicy, Oak & Vanilla(풍부한 과일 향, 오크와 바닐라)’를 잘 보여주는 위스키입니다.",
                  "새로운 세대부터 선구자까지, 오늘 밤 Nova에서 이 땅에서 탄생한 대만 위스키를 만나보세요!"],
            notes=[("향", "밝고 달콤한 시트러스, 말린 파인애플, 은은한 멜론. 이어서 꽃, 몰트, 크리미한 초콜릿, 호두, 바닐라, 허브, 후반에는 우디함, 카다멈, 담배, 허브, 향신료"),
                   ("맛", "부드러운 질감. 달콤한 시트러스와 자두, 이어서 말린 과일, 꿀, 꽃, 크리미한 초콜릿, 견과류, 아몬드, 바닐라, 허브, 코코넛, 나무, 후추"),
                   ("피니시", "미디엄. 시트러스, 자두, 은은한 단짠 과일 절임, 꽃, 몰트, 초콜릿, 허브의 쌉쌀함, 우디하고 왁시한 느낌, 향신료, 후추")]),
    },
), dict(
    slug="maoweiki-cosmos-autumn-aya023011", date="2026-11-27", img="maoweiki-cosmos-autumn",
    about="Maoweiki 2022/2026 Single Cask #AYA023011, Cosmos • Autumn (Ex-Rye Cask)",
    text={
        "zh": dict(
            title="貓尾崎《秋・波斯菊》2022/2026 單桶 #AYA023011",
            lead="2026 TWSC「最佳台灣蒸溜所」貓尾崎，以美國裸麥桶全程熟成約 4 年 4 個月的單桶。",
            desc="貓尾崎蒸溜所（Maoweiki Distillery）《秋・波斯菊》Cosmos・Autumn 單桶 #AYA023011，2022 年 6 月蒸餾、2026 年 10 月裝瓶，Ex-Rye Cask，153 瓶，56.2%。台灣新世代酒廠的單一麥芽，在高雄 Nova Whisky Bar 喝得到。",
            summary="台灣新世代酒廠貓尾崎的單桶，美國裸麥桶全程熟成，Ex-Rye Cask #AYA023011，153 瓶，56.2%。",
            alt="貓尾崎《秋・波斯菊》酒瓶，紫色波斯菊酒標，背景是 Nova Whisky Bar 的酒架",
            fig="Cosmos・Autumn《秋・波斯菊》，Ex-Rye Cask #AYA023011。",
            info=[("酒廠", "貓尾崎蒸溜所 Maoweiki Distillery"), ("蒸餾", "2022.06"), ("裝瓶", "2026.10"),
                  ("桶型", "Ex-Rye Cask（美國裸麥桶）"), ("桶號", "#AYA023011"), ("瓶數", "153 瓶"), ("酒精度", "56.2%")],
            body=["這兩天有看到台灣威士忌的國際捷報嗎？來自屏東的大武山威士忌，剛在英國 IWSC 拿下「世界產區威士忌冠軍」！",
                  "其實今年五月，另一間台灣新世代酒廠也在日本獲得肯定，就是貓尾崎蒸溜所（Maoweiki Distillery），在 2026 TWSC 東京威士忌與烈酒競賽中，獲頒「最佳台灣蒸溜所」。",
                  "台灣威士忌不再只有熟悉的大酒廠，一個百花齊放的新時代真的來了。",
                  "今天分享的這瓶《秋・波斯菊》正好呼應此刻，以美國裸麥桶（Ex-Rye Cask）全程熟成約 4 年 4 個月。清新明亮的花果香，帶有莓果、李子與柑橘的甜美氣息，入口柔順，交織著蜜糖、奶油與堅果，最後留下淡雅花香、木質與溫暖的辛香，宛如秋日午後的陽光。",
                  "對了，大家知道波斯菊的英文 Cosmos，也有「宇宙」的含義嗎？期許未來有越來越多台灣酒廠，一起進入威士忌宇宙發光發熱！",
                  "今晚，就來 Nova 喝一杯台灣新世代酒廠的味道吧！"],
            notes=[("香氣", "清新明亮的花果香、覆盆子、些許鹹甜蜜餞、李子與柳橙硬糖。接著是明亮的蜜糖漿、花香、堅果、香草與草本，後段是烘烤橡木、肉桂、小荳蔻與白胡椒"),
                   ("口感", "口感柔順。柑橘、莓果、果乾、鹹甜蜜餞、奶油、蜜糖漿、核桃、香草、草本、木質、肉桂與辛香料"),
                   ("尾韻", "中等尾韻。柑橘、李子、果乾、花香、奶油、核桃、椰子、木質、肉桂與白胡椒")]),
        "en": dict(
            title="Maoweiki 2022/2026 Single Cask #AYA023011, Cosmos • Autumn",
            lead="A single cask from Maoweiki, named Best Taiwanese Distillery at TWSC 2026, matured entirely in an American ex-rye cask for about 4 years and 4 months.",
            desc="Maoweiki Distillery Cosmos • Autumn, Single Cask #AYA023011: distilled June 2022, bottled October 2026, Ex-Rye Cask, 153 bottles, 56.2%. A single malt from Taiwan's new generation of distilleries, pouring at Nova Whisky Bar, Kaohsiung.",
            summary="A single cask from new-generation Taiwanese distillery Maoweiki, fully matured in American ex-rye: Ex-Rye Cask #AYA023011, 153 bottles, 56.2%.",
            alt="Bottle of Maoweiki Cosmos • Autumn with its purple cosmos-flower label, in front of the shelves at Nova Whisky Bar",
            fig="Cosmos • Autumn, Ex-Rye Cask #AYA023011.",
            info=[("Distillery", "Maoweiki Distillery"), ("Distilled", "June 2022"), ("Bottled", "October 2026"),
                  ("Cask type", "Ex-Rye Cask (American)"), ("Cask number", "#AYA023011"), ("Bottles", "153"), ("ABV", "56.2%")],
            body=["Have you heard the exciting news about Taiwanese whisky over the past few days? Dawu Whisky from Pingtung, Taiwan, has just won the Worldwide Whiskey Trophy at the UK's International Wine & Spirit Competition (IWSC)!",
                  "Earlier this May, another new-generation Taiwanese distillery also received international recognition in Japan. Maoweiki Distillery was named Best Taiwanese Distillery at the 2026 Tokyo Whisky & Spirits Competition (TWSC).",
                  "Taiwanese whisky is no longer defined solely by its familiar major distilleries. A new era of diverse styles and distinctive voices is truly in bloom.",
                  "Today's whisky, Maoweiki's Cosmos • Autumn, feels particularly fitting for this moment.",
                  "Matured entirely in an American ex-rye whiskey cask for approximately 4 years and 4 months, it opens with fresh, bright floral and fruity aromas, accompanied by the sweetness of berries, plums and citrus.",
                  "The palate is smooth, with honey, cream and nuts beautifully intertwined, leaving delicate floral notes, oak and warming spices on the finish — like the gentle sunlight of an autumn afternoon.",
                  "By the way, did you know that Cosmos is both the name of a flower and another word for the universe?",
                  "Here's to more Taiwanese distilleries finding their place and shining together in the whisky universe!",
                  "Tonight, discover the flavours of Taiwan's new generation of distilleries at Nova Whisky Bar."],
            notes=[("Nose", "Fresh, bright floral and fruity notes, raspberries, a hint of sweet-and-salty preserved fruit, plum and orange hard candies. Followed by bright honey syrup, florals, nuts, vanilla and herbs. Later, toasted oak, cinnamon, cardamom and white pepper."),
                   ("Palate", "Smooth mouthfeel. Citrus, berries, dried fruits, sweet-and-salty preserved fruit, cream, honey syrup, walnuts, vanilla, herbs, wood, cinnamon and spices."),
                   ("Finish", "Medium. Citrus, plum, dried fruits, florals, cream, walnuts, coconut, woody notes, cinnamon and white pepper.")]),
        "ja": dict(
            title="貓尾崎 2022/2026 シングルカスク #AYA023011「秋・コスモス」",
            lead="2026年TWSC「ベスト・タイワニーズ・ディスティラリー」の貓尾崎が、アメリカン・ライウイスキー樽で約4年4カ月全期間熟成させたシングルカスク。",
            desc="貓尾崎蒸溜所（Maoweiki Distillery）「秋・コスモス」Cosmos • Autumn シングルカスク #AYA023011。2022年6月蒸溜、2026年10月瓶詰め、Ex-Rye Cask、153本、56.2%。台湾の新世代蒸溜所のシングルモルトを高雄の Nova Whisky Bar で。",
            summary="台湾の新世代蒸溜所・貓尾崎のシングルカスク。アメリカン・ライ樽で全期間熟成、Ex-Rye Cask #AYA023011、153本、56.2%。",
            alt="紫のコスモスのラベルが付いた貓尾崎「秋・コスモス」のボトル。背景は Nova Whisky Bar のボトル棚",
            fig="Cosmos • Autumn「秋・コスモス」、Ex-Rye Cask #AYA023011。",
            info=[("蒸溜所", "貓尾崎蒸溜所 Maoweiki Distillery"), ("蒸溜", "2022年6月"), ("瓶詰め", "2026年10月"),
                  ("樽", "Ex-Rye Cask（アメリカン・ライウイスキー樽）"), ("樽番号", "#AYA023011"), ("本数", "153本"), ("アルコール度数", "56.2%")],
            body=["ここ数日、台湾ウイスキーのうれしい国際ニュースをご覧になりましたか？",
                  "台湾・屏東の大武山（Dawu）ウイスキーが、英国の国際ワイン＆スピリッツコンペティション（IWSC）で「ワールドワイド・ウイスキー・トロフィー」を受賞しました！",
                  "実は今年5月にも、台湾の新世代蒸溜所が日本で高い評価を受けています。2026年の東京ウイスキー＆スピリッツコンペティション（TWSC）で「ベスト・タイワニーズ・ディスティラリー」に選ばれた、貓尾崎蒸溜所（Maoweiki Distillery）です。",
                  "台湾ウイスキーは、もはやおなじみの大手蒸溜所だけではありません。それぞれの個性が花開く、百花繚乱の新時代が本当に訪れました。",
                  "本日ご紹介する貓尾崎の「秋・コスモス」は、まさに今の台湾ウイスキーを象徴するような一本です。",
                  "アメリカン・ライウイスキーの空き樽で、約4年4カ月にわたり全期間熟成されています。",
                  "爽やかで華やかな花と果実の香りに、ベリーやプラム、柑橘類の甘い香りが重なります。口当たりはなめらかで、蜂蜜、クリーム、ナッツが心地よく調和。余韻には繊細な花の香り、木のニュアンス、温かなスパイスが残ります。まるで秋の午後の陽だまりのようです。",
                  "ところで、コスモスの英語名「Cosmos」には、「宇宙」という意味もあることをご存じですか？",
                  "これからも、より多くの台湾の蒸溜所がウイスキーという宇宙で、それぞれの輝きを放つことを願っています！",
                  "今夜はNovaで、台湾の新世代蒸溜所が生み出すウイスキーを味わってみませんか？"],
            notes=[("香り", "爽やかで明るい花と果実、ラズベリー、ほのかな甘じょっぱい果物の砂糖漬け、プラムとオレンジのキャンディ。続いて明るいハニーシロップ、フローラル、ナッツ、バニラ、ハーブ。後半はトーストしたオーク、シナモン、カルダモン、ホワイトペッパー"),
                   ("味わい", "なめらかな口当たり。シトラス、ベリー、ドライフルーツ、甘じょっぱい果物の砂糖漬け、クリーム、ハニーシロップ、クルミ、バニラ、ハーブ、ウッド、シナモン、スパイス"),
                   ("余韻", "ミディアム。シトラス、プラム、ドライフルーツ、フローラル、クリーム、クルミ、ココナッツ、ウッディ、シナモン、ホワイトペッパー")]),
        "ko": dict(
            title="마오웨이키 2022/2026 싱글 캐스크 #AYA023011 ‘코스모스·어텀’",
            lead="2026 TWSC ‘최우수 대만 증류소’ 마오웨이키가 미국 라이 위스키 캐스크에서 약 4년 4개월 동안 숙성한 싱글 캐스크.",
            desc="마오웨이키 증류소(Maoweiki Distillery) ‘코스모스·어텀(Cosmos • Autumn)’ 싱글 캐스크 #AYA023011. 2022년 6월 증류, 2026년 10월 병입, Ex-Rye Cask, 153병, 56.2%. 대만 신세대 증류소의 싱글 몰트를 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="대만 신세대 증류소 마오웨이키의 싱글 캐스크. 미국 라이 캐스크 풀 숙성, Ex-Rye Cask #AYA023011, 153병, 56.2%.",
            alt="보라색 코스모스 라벨의 마오웨이키 ‘코스모스·어텀’ 보틀. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="Cosmos • Autumn ‘코스모스·어텀’, Ex-Rye Cask #AYA023011.",
            info=[("증류소", "마오웨이키 증류소 Maoweiki Distillery"), ("증류", "2022년 6월"), ("병입", "2026년 10월"),
                  ("캐스크", "Ex-Rye Cask (미국 라이 위스키 캐스크)"), ("캐스크 번호", "#AYA023011"), ("병 수", "153병"), ("도수", "56.2%")],
            body=["최근 대만 위스키가 국제 무대에서 전해 온 반가운 소식, 보셨나요? 대만 핑둥의 다우(Dawu) 위스키가 영국 IWSC에서 ‘월드와이드 위스키 트로피’를 수상했습니다!",
                  "사실 올해 5월에도 대만의 또 다른 신세대 증류소가 일본에서 좋은 평가를 받았습니다. 바로 2026 도쿄 위스키 & 스피리츠 컴피티션(TWSC)에서 ‘최우수 대만 증류소’로 선정된 마오웨이키 증류소(Maoweiki Distillery)입니다.",
                  "이제 대만 위스키는 익숙한 대형 증류소에만 머물지 않습니다. 저마다의 개성을 지닌 새로운 증류소들이 활짝 꽃피우는 시대가 정말 찾아왔습니다.",
                  "오늘 소개하는 마오웨이키의 ‘코스모스·어텀(Cosmos • Autumn)’은 이런 순간과 참 잘 어울리는 위스키입니다.",
                  "미국 라이 위스키를 담았던 캐스크에서 약 4년 4개월 동안 숙성했습니다.",
                  "싱그럽고 화사한 꽃과 과일 향에 베리류, 자두, 감귤류의 달콤함이 더해집니다. 입안에서는 꿀, 크림, 견과류가 부드럽게 어우러지고, 은은한 꽃향기와 우디함, 따뜻한 향신료가 여운을 남깁니다. 마치 가을 오후의 햇살처럼 말이죠.",
                  "그런데 코스모스의 영어 이름인 Cosmos에는 ‘우주’라는 뜻도 있다는 사실, 알고 계셨나요?",
                  "앞으로 더 많은 대만 증류소가 위스키라는 우주에서 함께 빛나기를 기대합니다!",
                  "오늘 밤, Nova에서 대만 신세대 증류소의 위스키를 만나 보세요!"],
            notes=[("향", "싱그럽고 밝은 꽃과 과일, 라즈베리, 은은한 단짠 과일 절임, 자두와 오렌지 캔디. 이어서 밝은 꿀 시럽, 꽃, 견과류, 바닐라, 허브, 후반에는 토스트한 오크, 시나몬, 카다멈, 백후추"),
                   ("맛", "부드러운 질감. 시트러스, 베리, 말린 과일, 단짠 과일 절임, 크림, 꿀 시럽, 호두, 바닐라, 허브, 나무, 시나몬, 향신료"),
                   ("피니시", "미디엄. 시트러스, 자두, 말린 과일, 꽃, 크림, 호두, 코코넛, 우디함, 시나몬, 백후추")]),
    },
), dict(
    slug="glenrothes-2000-single-cask-2364", date="2026-11-22", img="glenrothes-2000-2364",
    about="The Glenrothes 2000 Single Cask #2364 (Sherry Butt)",
    text={
        "zh": dict(
            title="The Glenrothes 2000/2017 Single Cask #2364",
            lead="BBR 時代以蒸餾年份標示的 Glenrothes 單桶，2000 年蒸餾、2017 年裝瓶。",
            desc="The Glenrothes 2000 年蒸餾、2017 年裝瓶的單桶 #2364，Sherry Butt，575 瓶，58.7%，UK Exclusive Single Cask Series Batch #1。BBR 掌握品牌時期的年份酒標，在高雄 Nova Whisky Bar 喝得到。",
            summary="BBR 時代的年份酒標，2000 年蒸餾、2017 年裝瓶，Sherry Butt #2364，58.7%。",
            alt="The Glenrothes 2000 Single Cask #2364 酒瓶，金色酒標，背景是 Nova Whisky Bar 的酒架",
            fig="UK Exclusive Single Cask Series 第一批，Sherry Butt #2364。",
            info=[("酒廠", "Glenrothes"), ("系列", "UK Exclusive Single Cask Series, Batch #1"), ("蒸餾", "2000"), ("裝瓶", "2017"),
                  ("桶型", "Sherry Butt"), ("桶號", "#2364"), ("瓶數", "575 瓶"), ("酒精度", "58.7%")],
            body=["最近高雄的天氣瞬間轉涼了許多，好像該喝一杯溫暖的雪莉桶威士忌了。",
                  "這瓶 Glenrothes 跟現在的酒標怎麼長得不一樣呢？因為這時的 Glenrothes 酒廠雖然隸屬於 Edrington，但實際品牌所有權是在英國百年酒商 Berry Bros. & Rudd（BBR）手上，當時酒標是以 Vintage 蒸餾年份建立辨識度。",
                  "直到 2017 年 5 月，Edrington 買回品牌，酒廠與品牌再度合而為一；隔年，酒標也改成大家比較熟悉的熟成年數。",
                  "這瓶單桶蘊藏著兩段歷史故事。2000 年蒸餾時，酒廠恰逢「做半年、休半年」的減產期；裝瓶的 2017 年，則是品牌交接的那一年，有沒有很剛好？",
                  "58.7% 的原酒強度，喝起來就像在微涼空氣裡聞到明亮的葡萄乾與莓果軟糖，入口後則轉為中深焙咖啡豆的沉穩氣息。很適合在這樣轉涼的夜晚，來 Nova 慢慢喝一杯。"],
            notes=[("香氣", "明亮的葡萄乾、莓果軟糖、深色莓果、柑橘與果乾，接著是焦糖、堅果與香草，後段是橡木、甘草、肉桂與胡椒"),
                   ("口感", "中等口感。豐富的葡萄乾、莓果、柑橘、焦糖、黑巧克力、黑咖啡、堅果、烘烤橡木、小荳蔻與胡椒"),
                   ("尾韻", "中長尾韻。葡萄乾、果乾、柑橘、黑巧克力、些微焦糖、核桃、橡木、皮革、小荳蔻與胡椒")]),
        "en": dict(
            title="The Glenrothes 2000/2017 Single Cask #2364",
            lead="A Glenrothes single cask from the Berry Bros. & Rudd era, when the label led with the vintage.",
            desc="The Glenrothes Single Cask #2364, distilled 2000 and bottled 2017 (Sherry Butt, 575 bottles, 58.7%), UK Exclusive Single Cask Series, Batch #1, from the Berry Bros. & Rudd vintage era. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="A vintage-era Glenrothes from the BBR years: distilled 2000, bottled 2017, Sherry Butt #2364, 58.7%.",
            alt="Bottle of The Glenrothes 2000 Single Cask #2364 with its gold label, in front of the shelves at Nova Whisky Bar",
            fig="UK Exclusive Single Cask Series, Batch #1 — Sherry Butt #2364.",
            info=[("Distillery", "Glenrothes"), ("Series", "UK Exclusive Single Cask Series, Batch #1"), ("Distilled", "2000"), ("Bottled", "2017"),
                  ("Cask type", "Sherry Butt"), ("Cask number", "#2364"), ("Bottles", "575"), ("ABV", "58.7%")],
            body=["Kaohsiung just turned chilly—time for a sherry cask.",
                  "Under BBR, Glenrothes highlighted the vintage year. Edrington bought the brand back in May 2017, and the core range switched to age statements in 2018.",
                  "Distilled in 2000 (six months on, six off) and bottled in 2017. This 58.7% cask moves from raisins and berry gummies to medium-dark roast coffee. Come unwind at Nova."],
            notes=[("Nose", "Bright raisins, berry gummies, dark berries, citrus and dried fruits. Followed by caramel, nuts and vanilla. Later, oak, liquorice, cinnamon and pepper."),
                   ("Palate", "Medium mouthfeel. Rich raisins, berries, citrus, caramel, dark chocolate, black coffee, nuts, toasted oak, cardamom and pepper."),
                   ("Finish", "Medium-long. Raisins, dried fruits, citrus, dark chocolate, a hint of caramel, walnuts, oak, leather, cardamom and pepper.")]),
        "ja": dict(
            title="The Glenrothes 2000/2017 Single Cask #2364",
            lead="Berry Bros. & Rudd がブランドを持ち、蒸溜年で名乗っていた時代の Glenrothes シングルカスク。",
            desc="2000年蒸溜・2017年瓶詰めの The Glenrothes シングルカスク #2364（Sherry Butt、575本、58.7%）。UK Exclusive Single Cask Series Batch #1。BBR 時代のヴィンテージ表記ボトルを高雄の Nova Whisky Bar で。",
            summary="BBR 時代のヴィンテージ表記。2000年蒸溜、2017年瓶詰め、Sherry Butt #2364、58.7%。",
            alt="金色ラベルの The Glenrothes 2000 Single Cask #2364 のボトル。背景は Nova Whisky Bar のボトル棚",
            fig="UK Exclusive Single Cask Series 第1弾、Sherry Butt #2364。",
            info=[("蒸溜所", "Glenrothes"), ("シリーズ", "UK Exclusive Single Cask Series, Batch #1"), ("蒸溜", "2000"), ("瓶詰め", "2017"),
                  ("樽", "Sherry Butt"), ("樽番号", "#2364"), ("本数", "575本"), ("アルコール度数", "58.7%")],
            body=["急に涼しくなった高雄。シェリー樽熟成のウイスキーが恋しくなる夜です。",
                  "蒸溜年を大きく記したこのラベルは、英国の老舗酒商BBRがブランドを持っていた頃のもの。2017年5月にエドリントンが買い戻し、翌年、主力シリーズは熟成年数表記に変わりました。",
                  "半年稼働・半年休止で減産していた2000年に蒸溜、ブランドが戻った2017年に瓶詰めされた一本です。58.7%の原酒はレーズンとベリーグミが香り、口に含むと中深煎りのコーヒーを思わせます。今夜はNovaでゆっくりどうぞ。"],
            notes=[("香り", "明るいレーズン、ベリーグミ、ダークベリー、シトラス、ドライフルーツ。続いてキャラメル、ナッツ、バニラ。後半はオーク、リコリス、シナモン、ペッパー"),
                   ("味わい", "ミディアムな口当たり。濃厚なレーズン、ベリー、シトラス、キャラメル、ダークチョコレート、ブラックコーヒー、ナッツ、トーストしたオーク、カルダモン、ペッパー"),
                   ("余韻", "ミディアムロング。レーズン、ドライフルーツ、シトラス、ダークチョコレート、ほのかなキャラメル、クルミ、オーク、レザー、カルダモン、ペッパー")]),
        "ko": dict(
            title="The Glenrothes 2000/2017 Single Cask #2364",
            lead="Berry Bros. & Rudd가 브랜드를 갖고 증류 연도로 이름을 붙이던 시절의 Glenrothes 싱글 캐스크.",
            desc="2000년 증류, 2017년 병입한 The Glenrothes 싱글 캐스크 #2364(Sherry Butt, 575병, 58.7%). UK Exclusive Single Cask Series Batch #1. BBR 시절 빈티지 라벨 보틀을 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="BBR 시절 빈티지 라벨. 2000년 증류, 2017년 병입, Sherry Butt #2364, 58.7%.",
            alt="금색 라벨의 The Glenrothes 2000 Single Cask #2364 보틀. 뒤로 Nova Whisky Bar의 술장이 보인다",
            fig="UK Exclusive Single Cask Series 첫 배치, Sherry Butt #2364.",
            info=[("증류소", "Glenrothes"), ("시리즈", "UK Exclusive Single Cask Series, Batch #1"), ("증류", "2000"), ("병입", "2017"),
                  ("캐스크", "Sherry Butt"), ("캐스크 번호", "#2364"), ("병 수", "575병"), ("도수", "58.7%")],
            body=["갑자기 선선해진 가오슝, 셰리 캐스크가 생각나는 밤입니다.",
                  "영국 주류상 BBR 시절의 증류 연도 라벨입니다. 2017년 5월 에드링턴이 브랜드를 되찾고, 이듬해 주력 라인은 숙성 연수 표기로 바뀌었죠.",
                  "반년만 가동하던 2000년에 증류해 브랜드가 돌아간 2017년에 병입했습니다. 58.7% 원액은 건포도와 베리 젤리 향 뒤로 중강배전 커피가 떠오릅니다. 오늘 밤 Nova에서 천천히 즐겨 보세요."],
            notes=[("향", "밝은 건포도, 베리 젤리, 검은 베리류, 시트러스, 말린 과일. 이어서 캐러멜, 견과류, 바닐라, 후반에는 오크, 감초, 시나몬, 후추"),
                   ("맛", "미디엄 바디. 풍부한 건포도, 베리, 시트러스, 캐러멜, 다크 초콜릿, 블랙 커피, 견과류, 토스트한 오크, 카다멈, 후추"),
                   ("피니시", "미디엄 롱. 건포도, 말린 과일, 시트러스, 다크 초콜릿, 은은한 캐러멜, 호두, 오크, 가죽, 카다멈, 후추")]),
    },
), dict(
    slug="laphroaig-10-friendship-cask", date="2026-11-11", img="laphroaig-friendship-cask",
    about="Laphroaig 10 Years Old The Friendship Cask (Bourbon Cask #7)",
    text={
        "zh": dict(
            title="Laphroaig 10 年 The Friendship Cask",
            lead="一支為台灣與韓國兩間酒吧的週年而選的 Laphroaig 單桶。",
            desc="Laphroaig 2016 蒸餾、2026 裝瓶的 10 年單桶，Bourbon Cask #7，265 瓶，59.5%。為紀念醉俠 The Drunken Master Whisky Bar 10 週年與韓國 Café Swing 6 週年而選，在高雄 Nova Whisky Bar 喝得到。",
            summary="紀念 The Drunken Master Whisky Bar 10 週年與韓國 Café Swing 6 週年的 Laphroaig 單桶，Bourbon Cask #7，59.5%。",
            alt="Laphroaig 10 年 The Friendship Cask 酒瓶，酒標為手繪的酒吧空間插畫，背景是 Nova Whisky Bar 的酒架",
            info=[("酒廠", "Laphroaig"), ("選桶", "The Drunken Master Whisky Bar 10 週年 × Café Swing 6 週年"),
                  ("蒸餾", "2016/06/09"), ("裝瓶", "2026/07"), ("酒齡", "10 年"), ("桶型", "Bourbon Cask"), ("桶號", "#7"),
                  ("瓶數", "265 瓶"), ("酒精度", "59.5%")],
            body=["微涼的天氣，總讓人想來一杯帶著煙燻香氣的泥煤威士忌。",
                  "今天這瓶 THE FRIENDSHIP CASK Laphroaig 10 年，是為了紀念台灣 The Drunken Master Whisky Bar 10 週年與韓國 Café Swing 6 週年而推出的特別紀念單桶。",
                  "Café Swing 的老闆喝到樣品時，說這是一款非常美味的 Laphroaig，波本桶帶來的多層次熱帶水果香氣，明亮而華麗地綻放，令人印象深刻。",
                  "酒標則由 The Drunken Master Whisky Bar 的店長 Elaine 親手繪製，將兩間酒吧的空間與回憶，留在這張特別的紀念酒標上。",
                  "今晚，這瓶象徵台韓友誼的 Laphroaig 10 年，已經可以在 Nova Whisky Bar 喝到單杯了，讓我們邊喝邊為這兩間酒吧慶祝一下吧！"],
            fig="The Drunken Master Whisky Bar 10 週年 × Café Swing 6 週年紀念單桶，酒標由 Elaine 手繪。",
            notes=[("品飲日期", "2026/11/11 20:05"), ("酒色", "淺琥珀色"),
                   ("香氣", "剛開始散發柔和的泥煤及煙燻氣息，鹹味、柑橘、鳳梨、蘋果、熱帶果香和些微碘味點綴著，接著是碳烤、黑巧克力、核桃和香草草本，後段是礦物感、薑、薄荷涼感與辛香料"),
                   ("口感", "中等口感。剛開始有些許鹹味、泥煤、煙燻、柑橘、烤鳳梨、熟果、麥芽、黑巧克力、薑與胡椒"),
                   ("尾韻", "中等尾韻。俐落的泥煤果香甜味、柑橘、檸檬、些微鹹香、麥芽、堅果、薑、草本、椰子、礦物感與胡椒")]),
        "en": dict(
            title="Laphroaig 2016/2026 10YO – The Friendship Cask",
            lead="A Laphroaig single cask chosen to mark the anniversaries of two bars — one in Taiwan, one in Korea.",
            desc="A 10-year-old Laphroaig single cask (distilled 2016, bottled 2026; Bourbon Cask #7, 265 bottles, 59.5% ABV) selected for The Drunken Master Whisky Bar's 10th and Café Swing's 6th anniversaries. Pouring at Nova Whisky Bar, Kaohsiung.",
            summary="A Laphroaig single cask for The Drunken Master Whisky Bar's 10th and Café Swing's 6th anniversaries. Bourbon Cask #7, 59.5% ABV.",
            alt="Bottle of Laphroaig 10 Years Old The Friendship Cask with a hand-drawn bar interior on the label, in front of the shelves at Nova Whisky Bar",
            info=[("Distillery", "Laphroaig"), ("Selected for", "The Drunken Master Whisky Bar 10th Anniversary × Café Swing 6th Anniversary"),
                  ("Distilled", "2016/06/09"), ("Bottled", "2026/07"), ("Age", "10 years"), ("Cask type", "Bourbon Cask"), ("Cask number", "#7"),
                  ("Bottles", "265"), ("ABV", "59.5%")],
            body=["A cool evening calls for something smoky.",
                  "THE FRIENDSHIP CASK is a 10-year-old Laphroaig single cask celebrating the 10th anniversary of The Drunken Master Whisky Bar in Taiwan and the 6th anniversary of Café Swing in Korea.",
                  "Café Swing's owner called it a truly delicious Laphroaig, praising its bright, layered tropical fruit aromas. The label was hand-drawn by Elaine, manager of The Drunken Master Whisky Bar, capturing both bars and the memories made in them.",
                  "Now pouring by the glass at Nova Whisky Bar. Come raise a glass to their friendship with us!"],
            fig="The anniversary cask for The Drunken Master Whisky Bar (10 years) and Café Swing (6 years), with a label hand-drawn by Elaine.",
            notes=[("Tasted", "2026/11/11 20:05"), ("Colour", "Pale amber"),
                   ("Nose", "Soft peat smoke, sea salt, citrus, pineapple and tropical fruit, with a touch of iodine. Then charred notes, dark chocolate, walnut, vanilla and herbs, followed by mineral notes, ginger, mint and spice."),
                   ("Palate", "Medium-bodied. Salt, peat smoke, citrus, grilled pineapple, ripe fruit, malt, dark chocolate, ginger and pepper."),
                   ("Finish", "Medium. Clean, with sweet, fruity peat smoke, citrus, lemon, light salinity, malt, nuts, ginger, coconut, minerals and pepper.")]),
        "ja": dict(
            title="Laphroaig 10年 The Friendship Cask",
            lead="台湾と韓国、ふたつのバーの周年を記念して選ばれた Laphroaig のシングルカスク。",
            desc="2016年蒸溜・2026年瓶詰めの Laphroaig 10年シングルカスク（Bourbon Cask #7、265本、59.5%）。The Drunken Master Whisky Bar 10周年と韓国 Café Swing 6周年の記念ボトル。高雄の Nova Whisky Bar で味わえます。",
            summary="The Drunken Master Whisky Bar 10周年と韓国 Café Swing 6周年を記念した Laphroaig のシングルカスク。Bourbon Cask #7、59.5%。",
            alt="Laphroaig 10年 The Friendship Cask のボトル。ラベルには手描きのバーのイラスト、背景は Nova Whisky Bar のボトル棚",
            info=[("蒸溜所", "Laphroaig"), ("セレクト", "The Drunken Master Whisky Bar 10周年 × Café Swing 6周年"),
                  ("蒸溜", "2016/06/09"), ("瓶詰め", "2026/07"), ("熟成年数", "10年"), ("樽", "Bourbon Cask"), ("樽番号", "#7"),
                  ("本数", "265本"), ("アルコール度数", "59.5%")],
            body=["肌寒い夜には、スモーキーなピートウイスキーを。",
                  "THE FRIENDSHIP CASK Laphroaig 10年は、台湾の The Drunken Master Whisky Bar 10周年と韓国の Café Swing 6周年を記念した特別なシングルカスクです。",
                  "Café Swingのオーナーも「とてもおいしいラフロイグ」と絶賛。幾重にも広がる、明るく華やかなトロピカルフルーツの香りが印象的です。",
                  "ラベルは The Drunken Master Whisky Bar の店長 Elaine が、両店の空間と思い出を手描きしました。",
                  "今夜から Nova Whisky Bar にてグラスでお楽しみいただけます。両店の記念日を一緒にお祝いしましょう！"],
            fig="The Drunken Master Whisky Bar 10周年 × Café Swing 6周年の記念シングルカスク。ラベルは Elaine の手描き。",
            notes=[("テイスティング日", "2026/11/11 20:05"), ("色", "淡いアンバー"),
                   ("香り", "はじめは穏やかなピートとスモーク。塩気、シトラス、パイナップル、リンゴ、トロピカルフルーツにほのかなヨード。続いて炭火のロースト香、ダークチョコレート、クルミ、バニラとハーブ。後半はミネラル、ジンジャー、ミントの清涼感とスパイス"),
                   ("味わい", "ミディアムボディ。はじめにほのかな塩気、ピート、スモーク、シトラス、焼きパイナップル、熟した果実、モルト、ダークチョコレート、ジンジャー、ペッパー"),
                   ("余韻", "ミディアム。すっきりとしたピーティーな果実の甘み、シトラス、レモン、ほのかな塩気、モルト、ナッツ、ジンジャー、ハーブ、ココナッツ、ミネラル、ペッパー")]),
        "ko": dict(
            title="Laphroaig 10년 The Friendship Cask",
            lead="대만과 한국, 두 바의 기념일을 위해 고른 Laphroaig 싱글 캐스크.",
            desc="2016년 증류, 2026년 병입한 Laphroaig 10년 싱글 캐스크(Bourbon Cask #7, 265병, 59.5%). The Drunken Master Whisky Bar 10주년과 한국 Café Swing 6주년 기념 보틀로, 가오슝 Nova Whisky Bar에서 맛볼 수 있습니다.",
            summary="The Drunken Master Whisky Bar 10주년과 한국 Café Swing 6주년을 기념한 Laphroaig 싱글 캐스크. Bourbon Cask #7, 59.5%.",
            alt="Laphroaig 10년 The Friendship Cask 보틀. 라벨에 손으로 그린 바 일러스트가 있고, 뒤로 Nova Whisky Bar의 술장이 보인다",
            info=[("증류소", "Laphroaig"), ("셀렉션", "The Drunken Master Whisky Bar 10주년 × Café Swing 6주년"),
                  ("증류", "2016/06/09"), ("병입", "2026/07"), ("숙성", "10년"), ("캐스크", "Bourbon Cask"), ("캐스크 번호", "#7"),
                  ("병 수", "265병"), ("도수", "59.5%")],
            body=["선선한 날씨에는 스모키한 피트 위스키 한 잔이 절로 생각납니다.",
                  "오늘 소개할 THE FRIENDSHIP CASK Laphroaig 10년은 대만 The Drunken Master Whisky Bar의 10주년과 한국 Café Swing의 6주년을 기념해 선보이는 특별한 싱글 캐스크입니다.",
                  "Café Swing 사장님은 샘플을 맛보고 정말 맛있는 Laphroaig라고 하셨습니다. 버번 캐스크에서 숙성된 이 위스키의 다채로운 열대과일 향이 밝고 화려하게 피어나 깊은 인상을 남겼다고 합니다.",
                  "라벨은 The Drunken Master Whisky Bar의 점장 Elaine이 직접 그렸습니다. 두 바의 공간과 추억을 이 특별한 기념 라벨에 담았습니다.",
                  "오늘 밤부터 대만과 한국의 우정을 담은 이 Laphroaig 10년을 Nova Whisky Bar에서 잔으로 즐기실 수 있습니다. 한 잔 기울이며 두 바의 기념일을 함께 축하해 주세요!"],
            fig="The Drunken Master Whisky Bar 10주년 × Café Swing 6주년 기념 싱글 캐스크. 라벨은 Elaine이 직접 그렸습니다.",
            notes=[("테이스팅 일시", "2026/11/11 20:05"), ("색", "옅은 앰버"),
                   ("향", "처음에는 부드러운 피트와 스모키함. 짭조름함, 시트러스, 파인애플, 사과, 열대과일에 은은한 요오드가 더해집니다. 이어서 숯불에 구운 향, 다크 초콜릿, 호두, 바닐라와 허브, 후반에는 미네랄, 생강, 민트의 청량감과 스파이스"),
                   ("맛", "미디엄 바디. 처음에는 약간의 짭조름함, 피트, 스모키함, 시트러스, 구운 파인애플, 잘 익은 과일, 몰트, 다크 초콜릿, 생강, 후추"),
                   ("피니시", "미디엄. 깔끔한 피트와 과일의 단맛, 시트러스, 레몬, 은은한 짭조름함, 몰트, 견과류, 생강, 허브, 코코넛, 미네랄, 후추")]),
    },
)]

def journal_url(lang):
    return BASE + L[lang]["path"] + "journal/"

def post_url(p, lang):
    return journal_url(lang) + p["slug"] + "/"

def date_tag(d):
    """頁面上顯示的日期：2026/11/22（datetime 保留 ISO 格式）。"""
    return f'<time datetime="{d}">{d.replace("-", "/")}</time>' if d else ""

def article_li(a):
    return f'<li><a href="{a["url"]}">{html.escape(a["title"])}</a>{date_tag(a.get("date"))}<span>{html.escape(a["summary"])}</span></li>'

def articles_for(lang):
    """文章列表：站內四語文章在前，舊的外部文章（只有繁中）在後。"""
    out = [dict(url=post_url(p, lang), title=p["text"][lang]["title"], summary=p["text"][lang]["summary"], date=p["date"]) for p in POSTS if lang in p["text"]]
    if lang == "zh":
        out += ARTICLES
    return out

HOME_POSTS = 3   # 首頁「文章」區塊只放最新幾篇，其餘看文章頁
KNOW_H = {"zh": "威士忌知識", "en": "Whisky notes", "ja": "ウイスキーの話", "ko": "위스키 이야기"}

def post_card(p, lang):
    """有酒瓶照片的文章卡片（首頁與文章頁共用）。照片旁已有標題，所以 alt 留空。"""
    t = p["text"][lang]; img = p["img"]
    return (f'<li><a href="{post_url(p, lang)}"><picture><source type="image/webp" srcset="{BASE}assets/{img}-720.webp">'
            f'<img src="{BASE}assets/{img}-720.jpg" width="720" height="900" alt="" loading="lazy"></picture>'
            f'{date_tag(p["date"])}<span class="ct">{html.escape(t["title"])}</span></a></li>')

def post_cards(lang, limit=None, cls="cards"):
    ps = [p for p in POSTS if lang in p["text"]][:limit]
    return f'<ul class="{cls}">' + "".join(post_card(p, lang) for p in ps) + "</ul>" if ps else ""


# 品酒會：活動結束後把 "past" 改成 True（會移到過往活動，並拿掉 Event 結構化資料、報名按鈕與報名規定）
# 每場自己的酒單寫在 LINEUP_*，欄位：分組, 酒款, 酒精度, 補充說明（PPM）, 第二行小字（年份、桶型、桶號、瓶數，可省略）
LINEUP_BRUICHLADDICH = [
    ("unpeated", "Bruichladdich 12 Aged Years", "46%", None),
    ("unpeated", "Bruichladdich 15 Aged Years", "46%", None),
    ("unpeated", "Bruichladdich 18 Aged Years", "50%", None),
    ("heavy", "Port Charlotte PC5 Redux", "63.5%", "40 PPM"),
    ("super", "Octomore 17.1", "59.7%", "81.0 PPM"),
    ("super", "Octomore 17.2", "59.5%", "81.0 PPM"),
    ("super", "Octomore 17.3", "60.9%", "132.1 PPM"),
    ("super", "Octomore OBA Redux", "54.2%", "undisclosed"),
]
# 報名、取消與名額轉讓規定（各場共用）：{fee} 全額、{half} 半額、{d1} 全額退費期限、{d2} 半額退費期限
TERMS = {
    "zh": ("報名、取消與名額轉讓規定", [
                ("報名", ["請先私訊詢問剩餘名額，收到可報名的確認回覆後，再將報名費匯入指定帳戶，並私訊提供報名姓名及匯款帳號後五碼，以利核對。",
                         "報名資格以主辦單位確認收到款項，並回覆「報名成功」為準。請勿在尚未確認名額前自行匯款。",
                         "完成匯款即表示已閱讀並同意本活動之報名、取消及名額轉讓規定。"]),
                ("活動當天", ["活動於 21:30 準時結束，並保留 15 分鐘供參加者完成品飲。工作人員將於 21:45 統一收杯及整理場地，以恢復酒館正常營業，敬請配合。",
                             "各款酒液依活動流程及講師安排提供，恕不提供寄杯或外帶。",
                             "本活動僅限年滿 18 歲者參加。請理性飲酒，飲酒後請勿駕車。"]),
                ("取消", ["{d1} 19:30（含）以前提出取消者，得申請退還活動費 NT${fee}；退款時將扣除實際產生之匯款或金流手續費。",
                         "{d1} 19:30 後，至 {d2} 19:30（含）以前提出取消者，得申請退還活動費 50%，即每席 NT${half}；實際產生之匯款或金流手續費將自退款金額中扣除。",
                         "{d2} 19:30 後提出取消、活動當日取消或未到場者，因活動酒款、席次及相關費用均已依報名人數完成配置，原則上恕不受理退費。相關法令另有不得排除之強制規定者，從其規定。",
                         "如因主辦單位因素取消活動，報名費將全額退還。如因天災、政府命令或其他不可抗力因素延期，參加者可選擇保留名額至延期場次，或申請全額退款。"]),
                ("名額轉讓", ["無法出席者可自行將名額轉讓給年滿 18 歲之親友，不另收取費用。主辦單位不負責代尋遞補人選；原報名者與受讓者之間如涉及款項，請自行處理。",
                             "請於活動開始前私訊提供原報名者姓名、受讓者姓名及聯絡方式，經主辦單位回覆確認後，始完成名額變更。未事先完成通知者，須經現場工作人員核對確認後方可入場。"]),
                ("", ["本規定未盡事宜，或相關法令另有強制規定者，依中華民國相關法令辦理。"]),
            ]),
    "en": ("Booking, cancellation and transfer terms", [
                ("Booking", ["Please DM us first to ask about remaining seats. Once we reply that you can book, transfer the fee to the account we specify, then DM us the name for the booking and the last five digits of the account you paid from.",
                             "Your seat is booked only when we have confirmed receipt of payment and replied that your booking is successful. Please do not transfer any money before your seat is confirmed.",
                             "By making the transfer, you confirm that you have read and agreed to the booking, cancellation and transfer terms for this event."]),
                ("On the night", ["The tasting ends promptly at 21:30, with 15 minutes left for you to finish your drams. At 21:45 our staff will collect all glasses and reset the room so the bar can return to normal service. Thank you for your cooperation.",
                                  "Whiskies are poured according to the programme and the host's arrangements. They cannot be kept for later or taken away.",
                                  "This event is for people aged 18 and over only. Please drink responsibly and do not drive after drinking."]),
                ("Cancellation", ["Cancel by 19:30 on {d1} (inclusive): you may request a refund of the NT${fee} fee, less the actual bank transfer or payment processing charges.",
                                  "Cancel after 19:30 on {d1} and by 19:30 on {d2} (inclusive): you may request a 50% refund, NT${half} per seat, less the actual bank transfer or payment processing charges.",
                                  "Cancel after 19:30 on {d2}, cancel on the day, or do not attend: as a rule no refund is given, because the whiskies, seats and related costs have already been allocated by headcount. Where mandatory law that cannot be excluded provides otherwise, that law applies.",
                                  "If we cancel the event for reasons on our side, the fee is refunded in full. If it is postponed because of natural disaster, government order or other force majeure, you may keep your seat for the new date or request a full refund."]),
                ("Transferring your seat", ["If you cannot attend, you may pass your seat to a friend or family member aged 18 or over at no extra charge. We are not responsible for finding a replacement, and any payment between the two of you is yours to arrange.",
                                            "Before the event starts, DM us the original name, the new guest's name and their contact details. The change is complete only when we reply to confirm it. Without prior notice, the new guest must be checked and confirmed by our staff at the door before entering."]),
                ("", ["Matters not covered here, or on which mandatory law provides otherwise, are governed by the laws of the Republic of China (Taiwan)."]),
            ]),
    "ja": ("お申し込み・キャンセル・お席の譲渡について", [
                ("お申し込み", ["まずDMで残席をお問い合わせください。お申し込み可能との返信を受け取ってから、参加費を指定口座へお振り込みのうえ、お申し込み者のお名前とお振込元口座番号の下5桁をDMでお知らせください。",
                               "当店が入金を確認し、「お申し込み完了」と返信した時点で参加資格が確定します。お席の確認前にお振り込みなさらないようお願いします。",
                               "お振り込みをもって、本イベントのお申し込み・キャンセル・お席の譲渡に関する規定を読み、同意されたものとみなします。"]),
                ("当日について", ["会は21:30に終了します。その後15分間、残りをお飲みいただく時間を設け、21:45にスタッフがグラスの回収と会場の片付けを行い、バーの通常営業に戻ります。ご協力をお願いいたします。",
                                 "ウイスキーは進行と講師の案内に沿って提供します。お取り置きやお持ち帰りはできません。",
                                 "ご参加は18歳以上の方に限ります。節度ある飲酒をお願いします。飲酒後の運転はおやめください。"]),
                ("キャンセル", ["{d1}19:30まで（19:30を含む）：参加費NT${fee}の返金を申請できます。実際に発生した振込手数料または決済手数料を差し引きます。",
                               "{d1}19:30を過ぎてから{d2}19:30まで（19:30を含む）：参加費の50%、1席につきNT${half}の返金を申請できます。実際に発生した振込手数料または決済手数料を返金額から差し引きます。",
                               "{d2}19:30を過ぎてからのキャンセル、当日キャンセル、ご欠席：ウイスキー、お席、関連費用を参加人数に合わせて手配済みのため、原則として返金できません。法令に排除できない強行規定がある場合は、その規定に従います。",
                               "主催者側の都合で中止する場合は、参加費を全額返金します。天災、政府の命令、その他の不可抗力により延期する場合は、延期後の回へお席を持ち越すか、全額返金を申請するかをお選びいただけます。"]),
                ("お席の譲渡", ["ご参加いただけない場合は、18歳以上のご家族やご友人にお席を譲ることができます。追加料金はかかりません。代わりの参加者を探す責任は負いかねます。当事者間の金銭のやり取りは、ご本人同士でお願いします。",
                               "イベント開始前に、元のお申し込み者のお名前、譲り受ける方のお名前と連絡先をDMでお知らせください。当店が確認の返信をした時点で変更が完了します。事前のご連絡がない場合は、当日スタッフによる確認が済んでからのご入場となります。"]),
                ("", ["本規定に定めのない事項、または法令に強行規定がある事項については、中華民国（台湾）の関連法令に従います。"]),
            ]),
    "ko": ("신청, 취소 및 양도 규정", [
                ("신청", ["먼저 DM으로 잔여석을 문의해 주세요. 신청 가능하다는 답장을 받은 뒤 참가비를 지정 계좌로 송금하고, 신청자 이름과 송금 계좌번호 끝 다섯 자리를 DM으로 알려 주세요.",
                         "주최 측이 입금을 확인하고 '신청 완료'라고 답장한 시점에 참가 자격이 확정됩니다. 좌석이 확인되기 전에는 송금하지 마세요.",
                         "송금을 완료하면 본 행사의 신청, 취소 및 양도 규정을 읽고 동의한 것으로 봅니다."]),
                ("행사 당일", ["행사는 21:30에 정시 종료하며, 남은 잔을 마실 수 있도록 15분을 드립니다. 21:45에 직원이 잔을 모두 회수하고 자리를 정리한 뒤 바의 정상 영업을 재개합니다. 협조 부탁드립니다.",
                              "위스키는 행사 순서와 진행자의 안내에 따라 제공합니다. 보관하거나 가져가실 수 없습니다.",
                              "만 18세 이상만 참가할 수 있습니다. 절제 있게 즐겨 주시고, 음주 후에는 운전하지 마세요."]),
                ("취소", ["{d1} 19:30까지(19:30 포함) 취소: 참가비 NT${fee}의 환불을 신청할 수 있습니다. 실제 발생한 송금 또는 결제 수수료는 공제합니다.",
                         "{d1} 19:30 이후부터 {d2} 19:30까지(19:30 포함) 취소: 참가비의 50%, 1석당 NT${half}의 환불을 신청할 수 있습니다. 실제 발생한 송금 또는 결제 수수료는 환불 금액에서 공제합니다.",
                         "{d2} 19:30 이후 취소, 당일 취소 또는 불참: 위스키, 좌석 및 관련 비용이 신청 인원에 맞춰 이미 배정되었으므로 원칙적으로 환불되지 않습니다. 법령에 배제할 수 없는 강행 규정이 있는 경우 그 규정을 따릅니다.",
                         "주최 측 사정으로 행사를 취소하는 경우 참가비를 전액 환불합니다. 천재지변, 정부 명령 또는 그 밖의 불가항력으로 연기되는 경우, 연기된 회차로 좌석을 유지하거나 전액 환불을 신청할 수 있습니다."]),
                ("양도", ["참석이 어려운 경우 만 18세 이상의 가족이나 지인에게 추가 비용 없이 좌석을 양도할 수 있습니다. 주최 측은 대신 참가할 분을 찾을 책임을 지지 않으며, 양도인과 양수인 사이의 금전 문제는 당사자끼리 처리해 주세요.",
                         "행사 시작 전에 원래 신청자 이름, 양수인 이름과 연락처를 DM으로 알려 주세요. 주최 측이 확인 답장을 보낸 시점에 변경이 완료됩니다. 사전에 알리지 않은 경우 현장 직원의 확인을 거쳐야 입장할 수 있습니다."]),
                ("", ["본 규정에 명시되지 않은 사항이나 관련 법령에 강행 규정이 있는 사항은 중화민국(대만) 관련 법령을 따릅니다."]),
            ]),
}
# 現場有合作單位賣酒時加的一條（放在「活動當天」）
TERMS_SALES = {
    "zh": "實際販售酒款、售價、庫存數量及付款方式，以合作單位活動當日現場公告為準。現場酒款之販售、收款及售後服務由合作單位辦理，Nova Whisky Bar 不經手酒款銷售款項。",
    "en": "Bottles for sale, prices, stock and payment methods are as announced on site by our partner on the day. The partner handles all bottle sales, payment and after-sales service; Nova Whisky Bar does not handle any payment for bottles.",
    "ja": "販売するボトル、価格、在庫数、お支払い方法は、当日会場での協力会社の案内に準じます。ボトルの販売、代金の受け取り、アフターサービスは協力会社が行い、Nova Whisky Bar はボトルの販売代金を取り扱いません。",
    "ko": "실제 판매 제품, 가격, 재고 수량 및 결제 방법은 행사 당일 협력사의 현장 안내를 기준으로 합니다. 현장 보틀 판매, 대금 수령 및 사후 서비스는 협력사가 담당하며, Nova Whisky Bar는 보틀 판매 대금을 취급하지 않습니다.",
}
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def event_terms(lang, e):
    """回傳（標題, [(小標, [條文])]）；e["refund"] = (全額退費期限, 半額退費期限)，格式 YYYY-MM-DD，時間都是 19:30"""
    def d(iso):
        y, m, day = (int(x) for x in iso.split("-"))
        return {"zh": f"{y} 年 {m} 月 {day} 日", "en": f"{day} {EN_MONTHS[m-1]} {y}", "ja": f"{y}年{m}月{day}日", "ko": f"{y}년 {m}월 {day}일"}[lang]
    v = dict(fee=f"{e['price']:,}", half=f"{e['price']//2:,}", d1=d(e["refund"][0]), d2=d(e["refund"][1]))
    title, groups = TERMS[lang]
    groups = [(h, [x.format(**v) for x in xs]) for h, xs in groups]
    if e.get("sales"):
        groups[1][1].insert(2, TERMS_SALES[lang])
    return title, groups

LINEUP_ABERLOUR = [
    ("", "Aberlour-Glenlivet 12yo Pure Malt (Early 1980s)", "40%", None),
    ("", "Aberlour 12yo Double Cask", "40%", None),
    ("", "Aberlour 14yo Double Cask", "40%", None),
    ("", "Aberlour 21yo Single Batch", "48%", None),
    ("", "Aberlour A’Bunadh Batch #81", "61.6%", None),
]
LINEUP_DOUGLAS_LAING = [
    ("rrm", "Big Peat Friends of Fèis Ìle 2026", "52.6%", None, "PX Sherry Cask Finish"),
    ("rrm", "Scallywag The Winter Edition 2025", "52.4%", None, "Ice Wine Cask Finish"),
    ("op", "Old Particular Bowmore 9yo", "61.1%", None, "2014/2023｜Refill Barrel｜DL17954｜242 bts"),
    ("op", "Old Particular Laphroaig 10yo", "48.4%", None, "2012/2023｜Refill Barrel｜DL17218｜274 bts"),
    ("op", "Old Particular Macduff 12yo", "61.5%", None, "2011/2023｜Refill Hogshead｜DL17677｜267 bts"),
    ("op", "Old Particular Mortlach 12yo", "48.4%", None, "2010/2023｜Refill Hogshead｜DL17029｜354 bts"),
    ("op", "Old Particular Scallywag’s Finest 15yo", "48.4%", None, "Douglas Laing 75th Anniversary｜2008/2023｜Sherry Butt｜DL18193｜705 bts"),
    ("op", "Old Particular Bunnahabhain 18yo", "52.4%", None, "Celebrating 75 Glorious Years of Whisky｜2004/2023｜Ex-Bourbon Barrel Finish｜240 bts"),
]
EVENTS = [dict(
    id="aberlour-20270105", start="2027-01-05T19:30:00+08:00", end="2027-01-05T21:30:00+08:00", door="19:20",
    price=600, seats=20, img="event-20270105", performer={"zh": "郭羿良", "en": "Kuo Yi Liang", "ja": "郭羿良", "ko": "Kuo Yi Liang"}, lineup=LINEUP_ABERLOUR,
    refund=("2026-12-29", "2027-01-02"),
    groups={l: {} for l in ("zh", "en", "ja", "ko")},   # 不分組，直接列酒款
    text={
        "zh": dict(title="時光樂章｜亞伯樂的時間滋味",
            lede="同樣的十二年，相隔四十多年的滋味。2027 年的第一場品酒會，我們回到 Speyside，用以雙桶熟成聞名的 Aberlour 亞伯樂開場。前兩杯來自同一間酒廠，同樣陳年 12 年、同樣 40%，一瓶是 1980 年代初裝瓶的老酒，一瓶是現在買得到的版本。接著從 14 年喝到 2026 年底才在台灣登場的 21 年 Single Batch，最後用 61.6% 的 A’Bunadh 雪莉原酒畫下句點。五杯不同時代、酒齡與強度的 Aberlour，新手和老饕都能一起聽完這段關於時間的樂章。",
            info=[("日期", "2027／01／05（二）"), ("時間", "19:30–21:30（19:20 開放進場）"), ("主講", "Nova Whisky Bar 店長 郭羿良"), ("名額", "20 名"), ("費用", "NT$600／人"), ("報名", "先私訊 Nova Whisky Bar（Instagram 或 Facebook）詢問名額，收到確認回覆後再匯款")],
            lineup_h="品飲酒款", alt="時光樂章：亞伯樂的時間滋味品酒會主視覺，五支 Aberlour 排在黑膠唱盤前，由 1980 年代初裝瓶的 12 年排到 A’Bunadh Batch #81", book="私訊報名"),
        "en": dict(title="A Symphony of Time | Aberlour and the Taste of Time",
            lede="The same twelve years, tasted more than four decades apart. For our first tasting of 2027 we head back to Speyside with Aberlour, the distillery known for double cask maturation. The first two glasses come from the same place, at the same age and the same 40%: one bottled in the early 1980s, the other the version you can buy today. From there we move through the 14 to the 21 Year Old Single Batch, which only arrived in Taiwan at the end of 2026, and close with the sherried, cask strength A’Bunadh at 61.6%. Five Aberlours of different eras, ages and strengths, for newcomers and long-time fans alike.",
            info=[("Date", "Tue, 5 January 2027"), ("Time", "19:30–21:30 (doors 19:20)"), ("Host", "Kuo Yi Liang, manager of Nova Whisky Bar"), ("Seats", "20"), ("Fee", "NT$600 per person"), ("Booking", "DM Nova Whisky Bar on Instagram or Facebook to check for seats first, and pay only after we confirm")],
            lineup_h="Line-up", alt="Key visual for A Symphony of Time, an Aberlour tasting at Nova Whisky Bar, with five bottles in front of a vinyl record, from a 12 year old bottled in the early 1980s to A’Bunadh Batch #81", book="Book by DM"),
        "ja": dict(title="時の楽章｜Aberlour、時間の味わい",
            lede="同じ12年、40年以上の時を隔てた味わい。2027年最初のテイスティング会は、スペイサイドに戻り、ダブルカスク熟成で知られるAberlourで幕を開けます。最初の2杯は同じ蒸溜所、同じ12年熟成、同じ40%。一本は1980年代初頭に瓶詰めされたオールドボトル、もう一本は今買える現行品です。そこから14年、2026年末に台湾へ登場したばかりの21年 Single Batchへと進み、最後は61.6%のシェリー樽カスクストレングス、A’Bunadhで締めくくります。時代も熟成年数も度数も異なる5杯のAberlour。はじめての方も、長年のファンの方もどうぞ。",
            info=[("日時", "2027年1月5日（火）"), ("時間", "19:30–21:30（19:20開場）"), ("講師", "Nova Whisky Bar 店長 郭羿良（Kuo Yi Liang）"), ("定員", "20名"), ("参加費", "NT$600／1名"), ("お申し込み", "まず Nova Whisky Bar の Instagram または Facebook へDMで空席をご確認ください。お振り込みは当店からの確認の返信後にお願いします")],
            lineup_h="テイスティング・ラインナップ", alt="Nova Whisky Bar のAberlourテイスティング会「時の楽章」のキービジュアル。レコード盤の前に、1980年代初頭瓶詰めの12年からA’Bunadh Batch #81まで5本が並ぶ", book="DMで申し込む"),
        "ko": dict(title="시간의 악장｜Aberlour, 시간의 맛",
            lede="같은 12년, 40여 년의 시간을 사이에 둔 맛. 2027년 첫 테이스팅은 스페이사이드로 돌아가 더블 캐스크 숙성으로 이름난 Aberlour로 문을 엽니다. 처음 두 잔은 같은 증류소, 같은 12년 숙성, 같은 40%입니다. 한 병은 1980년대 초에 병입된 올드 보틀, 다른 한 병은 지금 살 수 있는 현행 제품입니다. 이어서 14년을 지나 2026년 말 대만에 막 출시된 21년 Single Batch까지 맛보고, 61.6%의 셰리 캐스크 스트렝스 A’Bunadh로 마무리합니다. 시대도 숙성 연수도 도수도 다른 다섯 잔의 Aberlour, 입문자도 오랜 팬도 함께 즐길 수 있습니다.",
            info=[("일시", "2027년 1월 5일 (화)"), ("시간", "19:30–21:30 (19:20 입장)"), ("진행", "Nova Whisky Bar 점장 Kuo Yi Liang"), ("정원", "20명"), ("참가비", "NT$600 / 1인"), ("신청", "먼저 Nova Whisky Bar Instagram 또는 Facebook DM으로 잔여석을 문의하고, 확인 답장을 받은 뒤 송금해 주세요")],
            lineup_h="테이스팅 라인업", alt="Nova Whisky Bar Aberlour 테이스팅 「시간의 악장」 키 비주얼. 레코드판 앞에 1980년대 초 병입 12년부터 A’Bunadh Batch #81까지 다섯 병이 놓여 있다", book="DM으로 신청"),
    },
), dict(
    id="douglas-laing-20270112", start="2027-01-12T19:30:00+08:00", end="2027-01-12T21:30:00+08:00", door="19:20",
    price=1000, seats=22, img="event-20270112", performer={l: "John Hung" for l in ("zh", "en", "ja", "ko")}, lineup=LINEUP_DOUGLAS_LAING,
    refund=("2027-01-05", "2027-01-09"), sales=True,
    groups={
        "zh": {"rrm": "Remarkable Regional Malts 產區系列", "op": "Old Particular 單桶系列"},
        "en": {"rrm": "Remarkable Regional Malts", "op": "Old Particular single casks"},
        "ja": {"rrm": "Remarkable Regional Malts シリーズ", "op": "Old Particular シングルカスク"},
        "ko": {"rrm": "Remarkable Regional Malts 시리즈", "op": "Old Particular 싱글 캐스크"},
    },
    text={
        "zh": dict(title="怎麼挑桶，他們知道｜Douglas Laing 道格拉斯蘭恩品酒會",
            lede="創立於 1948 年的蘇格蘭獨立裝瓶商 Douglas Laing & Co.，至今傳承至家族第三代。從泥煤哥 Big Peat、淘氣鬼 Scallywag，到許多老饕喜愛的 Old Particular 單桶系列，挑桶這件事，他們已經做了將近八十年。這次邀請亞太區品牌大使 John Hung，帶著 2 款限定版產區調和麥芽與 6 款 Old Particular 單桶，聊聊他們怎麼挑桶：從 PX 雪莉桶、少見的冰酒桶，到不同酒廠在相同桶型下的風味差異，還有兩款品牌成立 75 週年的紀念酒款。怎麼挑桶，他們知道；至於喜歡哪一桶，你喝了就知道。",
            info=[("日期", "2027／01／12（二）"), ("時間", "19:30–21:30（19:20 開放進場）"), ("主講", "Douglas Laing & Co. 亞太區品牌大使 John Hung"), ("名額", "22 名"), ("費用", "NT$1,000／人"), ("報名", "先私訊 Nova Whisky Bar（Instagram 或 Facebook）詢問名額，收到確認回覆後再匯款")],
            lineup_h="品飲酒款", alt="怎麼挑桶，他們知道：Douglas Laing 道格拉斯蘭恩品酒會主視覺，八支酒款由 Big Peat、Scallywag 排到六支 Old Particular 單桶", book="私訊報名"),
        "en": dict(title="They Know How to Pick a Cask | A Douglas Laing & Co. Tasting",
            lede="Founded in 1948, the Scottish independent bottler Douglas Laing & Co. is now in the hands of the family's third generation. From Big Peat and Scallywag to the much-loved Old Particular single casks, they have been choosing casks for nearly eighty years. John Hung, their Asia-Pacific brand ambassador, joins us with two limited edition regional blended malts and six Old Particular single casks to talk about how they do it: PX sherry and rare ice wine casks, the same cask type at work on different distilleries, and two bottlings marking the company's 75th anniversary. They know how to pick a cask. Which one you like best, you will know once you taste it.",
            info=[("Date", "Tue, 12 January 2027"), ("Time", "19:30–21:30 (doors 19:20)"), ("Host", "John Hung, Asia-Pacific brand ambassador, Douglas Laing & Co."), ("Seats", "22"), ("Fee", "NT$1,000 per person"), ("Booking", "DM Nova Whisky Bar on Instagram or Facebook to check for seats first, and pay only after we confirm")],
            lineup_h="Line-up", alt="Key visual for the Douglas Laing & Co. tasting at Nova Whisky Bar, with eight bottles from Big Peat and Scallywag to six Old Particular single casks", book="Book by DM"),
        "ja": dict(title="樽選びは、彼らが知っている｜Douglas Laing テイスティング会",
            lede="1948年創業のスコットランドの独立瓶詰業者、Douglas Laing & Co.。現在は創業家の三代目に受け継がれています。おなじみのBig PeatやScallywagから、愛好家に人気のOld Particularシングルカスクまで、樽選びを80年近く続けてきました。今回はアジア太平洋地域ブランドアンバサダーのJohn Hungを迎え、限定版の産地別ブレンデッドモルト2種とOld Particularのシングルカスク6種を飲みながら、樽の選び方について語っていただきます。PXシェリー樽、珍しいアイスワイン樽、同じ樽タイプで比べる蒸溜所ごとの違い、そして創業75周年の記念ボトルも2種。樽の選び方は、彼らが知っています。どの樽が好きかは、飲めばわかります。",
            info=[("日時", "2027年1月12日（火）"), ("時間", "19:30–21:30（19:20開場）"), ("講師", "Douglas Laing & Co. アジア太平洋地域ブランドアンバサダー John Hung"), ("定員", "22名"), ("参加費", "NT$1,000／1名"), ("お申し込み", "まず Nova Whisky Bar の Instagram または Facebook へDMで空席をご確認ください。お振り込みは当店からの確認の返信後にお願いします")],
            lineup_h="テイスティング・ラインナップ", alt="Nova Whisky Bar のDouglas Laingテイスティング会のキービジュアル。Big Peat、ScallywagからOld Particularのシングルカスク6本まで、8本が並ぶ", book="DMで申し込む"),
        "ko": dict(title="캐스크 고르는 법, 그들은 안다｜Douglas Laing 테이스팅",
            lede="1948년에 설립된 스코틀랜드 독립 병입자 Douglas Laing & Co.는 이제 가족 3세대가 이어가고 있습니다. 친숙한 Big Peat와 Scallywag부터 애호가들이 사랑하는 Old Particular 싱글 캐스크까지, 캐스크를 고르는 일을 80년 가까이 해 왔습니다. 이번에는 아시아 태평양 브랜드 앰배서더 John Hung을 초대해 한정판 지역별 블렌디드 몰트 2종과 Old Particular 싱글 캐스크 6종을 맛보며 캐스크를 고르는 방법을 들어 봅니다. PX 셰리 캐스크와 보기 드문 아이스 와인 캐스크, 같은 캐스크 타입에서 드러나는 증류소별 차이, 그리고 창립 75주년 기념 보틀 2종도 함께합니다. 캐스크 고르는 법은 그들이 압니다. 어떤 캐스크가 좋은지는 마셔 보면 알게 됩니다.",
            info=[("일시", "2027년 1월 12일 (화)"), ("시간", "19:30–21:30 (19:20 입장)"), ("진행", "Douglas Laing & Co. 아시아 태평양 브랜드 앰배서더 John Hung"), ("정원", "22명"), ("참가비", "NT$1,000 / 1인"), ("신청", "먼저 Nova Whisky Bar Instagram 또는 Facebook DM으로 잔여석을 문의하고, 확인 답장을 받은 뒤 송금해 주세요")],
            lineup_h="테이스팅 라인업", alt="Nova Whisky Bar Douglas Laing 테이스팅 키 비주얼. Big Peat와 Scallywag부터 Old Particular 싱글 캐스크 여섯 병까지 여덟 병이 놓여 있다", book="DM으로 신청"),
    },
), dict(
    id="bruichladdich-20261215", past=True, start="2026-12-15T19:30:00+08:00", end="2026-12-15T21:30:00+08:00", door="19:20",
    price=1000, seats=22, img="event-20261215", performer={l: "James" for l in ("zh", "en", "ja", "ko")}, lineup=LINEUP_BRUICHLADDICH,
    groups={
        "zh": {"unpeated": "無泥煤｜Bruichladdich", "heavy": "重泥煤｜Port Charlotte", "super": "超重泥煤｜Octomore", "undisclosed": "PPM 未公開"},
        "en": {"unpeated": "Unpeated | Bruichladdich", "heavy": "Heavily peated | Port Charlotte", "super": "Super-heavily peated | Octomore", "undisclosed": "PPM undisclosed"},
        "ja": {"unpeated": "ノンピート｜Bruichladdich", "heavy": "ヘビーピート｜Port Charlotte", "super": "スーパーヘビーピート｜Octomore", "undisclosed": "PPM非公開"},
        "ko": {"unpeated": "논피트｜Bruichladdich", "heavy": "헤비 피트｜Port Charlotte", "super": "슈퍼 헤비 피트｜Octomore", "undisclosed": "PPM 비공개"},
    },
    text={
        "zh": dict(title="零到一百三十二｜布萊迪的泥煤光譜",
            lede="一間酒廠、三種個性：清新帶麥芽與果香的無泥煤 Bruichladdich、煙燻與果香交織的重泥煤 Port Charlotte，以及以超重泥煤和實驗精神聞名的 Octomore。這次邀請人頭馬君度品牌大使 James，從布萊迪 12、15、18 年一路喝到 132.1 PPM 的 Octomore 17.3，八款酒走完布萊迪的泥煤光譜；其中包括酒廠復廠 25 週年在 Fèis Ìle 艾雷島節推出的 PC5 Redux，以及重新詮釋 Octomore Black Art 的 OBA Redux。",
            info=[("日期", "2026／12／15（二）"), ("時間", "19:30–21:30（19:20 開放進場）"), ("主講", "人頭馬君度品牌大使 James"), ("名額", "22 名"), ("費用", "NT$1,000／人"), ("報名", "私訊 Nova Whisky Bar（Instagram 或 Facebook）")],
            lineup_h="品飲酒款", alt="零到一百三十二：布萊迪的泥煤光譜品酒會主視覺，八支酒款由無泥煤排到 132.1 PPM", book="私訊報名"),
        "en": dict(title="From Zero to 132 | The Peat Spectrum of Bruichladdich",
            lede="One distillery, three personalities: the fresh, unpeated Bruichladdich, full of malt and fruit; the heavily peated Port Charlotte, where smoke and fruit intertwine; and Octomore, famed for super-heavy peat and experimental spirit. James, brand ambassador for Rémy Cointreau, guides us through eight whiskies, from Bruichladdich 12, 15 and 18 all the way to Octomore 17.3 at 132.1 PPM, including PC5 Redux, released at Fèis Ìle for the 25th anniversary of the distillery's reopening, and OBA Redux, a new take on Octomore Black Art.",
            info=[("Date", "Tue, 15 December 2026"), ("Time", "19:30–21:30 (doors 19:20)"), ("Host", "James, Rémy Cointreau brand ambassador"), ("Seats", "22"), ("Fee", "NT$1,000 per person"), ("Booking", "DM Nova Whisky Bar on Instagram or Facebook")],
            lineup_h="Line-up", alt="Key visual for From Zero to 132, a Bruichladdich tasting at Nova Whisky Bar, with eight bottles arranged from unpeated to 132.1 PPM", book="Book by DM"),
        "ja": dict(title="ゼロから132へ｜Bruichladdichのピート・スペクトラム",
            lede="ひとつの蒸溜所に三つの個性。モルトとフルーツが広がるノンピートのBruichladdich、スモーキーさと果実味が絡み合うヘビーピートのPort Charlotte、そしてスーパーヘビーピートと実験精神で知られるOctomore。Rémy CointreauブランドアンバサダーのJamesと一緒に、Bruichladdich 12年・15年・18年から132.1 PPMのOctomore 17.3まで、8種類を飲み進めます。再稼働25周年にFèis Ìleで発表されたPC5 Redux、Octomore Black Artを新たに解釈したOBA Reduxも登場します。",
            info=[("日時", "2026年12月15日（火）"), ("時間", "19:30–21:30（19:20開場）"), ("講師", "Rémy Cointreau ブランドアンバサダー James"), ("定員", "22名"), ("参加費", "NT$1,000／1名"), ("お申し込み", "Nova Whisky Bar の Instagram または Facebook へDM")],
            lineup_h="テイスティング・ラインナップ", alt="Nova Whisky Bar のBruichladdichテイスティング会「ゼロから132へ」のキービジュアル。ノンピートから132.1 PPMまで8本が並ぶ", book="DMで申し込む"),
        "ko": dict(title="0에서 132까지｜Bruichladdich 피트 스펙트럼",
            lede="한 증류소, 세 가지 개성. 몰트와 과일 향이 어우러진 산뜻한 논피트 Bruichladdich, 스모키함과 과실미가 얽힌 헤비 피트 Port Charlotte, 그리고 슈퍼 헤비 피트와 실험 정신으로 이름난 Octomore. Rémy Cointreau 브랜드 앰배서더 James와 함께 Bruichladdich 12년, 15년, 18년부터 132.1 PPM의 Octomore 17.3까지 여덟 가지를 맛봅니다. 재가동 25주년을 맞아 Fèis Ìle에서 공개된 PC5 Redux와 Octomore Black Art를 새롭게 해석한 OBA Redux도 포함됩니다.",
            info=[("일시", "2026년 12월 15일 (화)"), ("시간", "19:30–21:30 (19:20 입장)"), ("진행", "Rémy Cointreau 브랜드 앰배서더 James"), ("정원", "22명"), ("참가비", "NT$1,000 / 1인"), ("신청", "Nova Whisky Bar Instagram 또는 Facebook DM")],
            lineup_h="테이스팅 라인업", alt="Nova Whisky Bar Bruichladdich 테이스팅 「0에서 132까지」 키 비주얼. 논피트부터 132.1 PPM까지 여덟 병이 놓여 있다", book="DM으로 신청"),
    },
)]

PAST_H = {"zh": "過往活動", "en": "Past tastings", "ja": "過去のテイスティング会", "ko": "지난 테이스팅"}
BOOK_KEYS = {"報名", "Booking", "お申し込み", "신청"}   # 過往活動不顯示報名欄位

def event_title(t):
    """標題在「｜」後換行，Douglas Laing 不拆開；只影響版面，結構化資料仍用原標題"""
    parts = re.split(r"(?<=[｜|])\s*", t, maxsplit=1)
    sep = " " if " | " in t else ""
    return sep.join(f'<span class="tl">{x}</span>' for x in parts).replace("Douglas Laing", "Douglas&nbsp;Laing")

EV_MORE = {"zh": "酒單與報名方式", "en": "Line-up and booking", "ja": "ラインナップとお申し込み", "ko": "라인업과 신청 방법"}
PAST_PAGE = {
    "zh": dict(title="過往品酒會｜Nova Whisky Bar 新星威士忌酒館（高雄苓雅威士忌酒吧）", h1="過往品酒會", link="看過往品酒會",
               desc="Nova Whisky Bar 新星威士忌酒館辦過的品牌品酒會與酒單紀錄。",
               lead="Nova 辦過的品牌品酒會與酒單紀錄。新的場次會在首頁與官方 Instagram、Facebook、Threads 公布。"),
    "en": dict(title="Past tastings | Nova Whisky Bar, Kaohsiung", h1="Past tastings", link="Past tastings",
               desc="Brand tastings hosted at Nova Whisky Bar in Kaohsiung, Taiwan, with their line-ups.",
               lead="Brand tastings we have hosted at Nova, with their line-ups. New dates are posted on our home page and on Instagram, Facebook and Threads."),
    "ja": dict(title="過去のテイスティング会｜Nova Whisky Bar 新星威士忌酒館（高雄）", h1="過去のテイスティング会", link="過去のテイスティング会へ",
               desc="台湾・高雄の Nova Whisky Bar で開いたテイスティング会とラインナップの記録。",
               lead="Novaで開いたテイスティング会とラインナップの記録です。新しい日程はトップページと公式 Instagram、Facebook、Threads でお知らせします。"),
    "ko": dict(title="지난 테이스팅｜Nova Whisky Bar 新星威士忌酒館 (가오슝)", h1="지난 테이스팅", link="지난 테이스팅 보기",
               desc="대만 가오슝 Nova Whisky Bar에서 열었던 브랜드 테이스팅과 라인업 기록.",
               lead="Nova에서 열었던 브랜드 테이스팅과 라인업 기록입니다. 새 일정은 홈페이지와 공식 Instagram, Facebook, Threads에서 알려 드립니다."),
}

def past_url(lang):
    return url_of(lang) + "tastings/"

def event_html(lang, past_only=False):
    """首頁（past_only=False）：只放即將舉辦的場次，平常只看到主視覺，點圖片才展開；過往品酒會頁：過往場次全部展開"""
    out = ""
    if past_only:
        evs = sorted((e for e in EVENTS if e.get("past")), key=lambda e: e["start"], reverse=True)   # 新的在前
    else:
        evs = sorted((e for e in EVENTS if not e.get("past")), key=lambda e: e["start"])   # 日期近的在前
    for e in evs:
        past = bool(e.get("past"))
        t = e["text"][lang]; g = e["groups"][lang]
        info = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in t["info"] if not (past and k in BOOK_KEYS))
        rows, cur = "", None
        for grp, name, abv, ppm, *more in e["lineup"]:
            if grp != cur:
                if cur: rows += "</ol>"
                rows += (f'<p class="lg">{g[grp]}</p>' if grp else "") + "<ol>"
                cur = grp
            p = g["undisclosed"] if ppm == "undisclosed" else ppm
            sep = ("｜" + p) if p else ""
            sub = f'<span class="cask">{more[0]}</span>' if more else ""
            rows += f'<li{" class=\"two\"" if more else ""}><span>{name}</span><span class="meta2">{abv}{sep}</span>{sub}</li>'
        rows += "</ol>"
        img = e["img"]
        book = t["book"]
        btns = "" if past else f'<p class="btns"><a class="btn" href="{IG}">{book}・Instagram</a><a class="btn ghost" href="{FB}">Facebook</a></p>'
        terms = ""
        if e.get("refund") and not past:
            terms_h, groups = event_terms(lang, e)
            terms = "".join((f'<p class="lg">{h}</p>' if h else "") + "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>" for h, xs in groups)
            terms = f'<details class="terms"><summary><span class="qt">{terms_h}</span></summary><div>{terms}</div></details>'
        pic = f"""<picture><source type="image/webp" srcset="{BASE}assets/{img}-900.webp 900w, {BASE}assets/{img}-1600.webp 1600w" sizes="(max-width:900px) 92vw, 700px"><img src="{BASE}assets/{img}-1600.jpg" srcset="{BASE}assets/{img}-900.jpg 900w, {BASE}assets/{img}-1600.jpg 1600w" sizes="(max-width:900px) 92vw, 700px" width="1600" height="837" alt="{html.escape(t['alt'])}" loading="lazy"></picture>"""
        body = f"""<div class="ev-body"><h3>{event_title(t['title'])}</h3><p>{t['lede']}</p><dl class="info">{info}</dl>
<p class="lineup-h">{t['lineup_h']}</p><div class="lineup">{rows}</div>
{btns}{terms}</div>"""
        if past:
            out += f'<article class="event past" id="{e["id"]}">{pic}\n{body}</article>'
        else:
            out += f'<details class="event fold" id="{e["id"]}"><summary>{pic}<span class="ev-more">{EV_MORE[lang]}</span></summary>\n{body}</details>'
    return out

def past_page(lang):
    page = past_url(lang)
    d = PAST_PAGE[lang]
    alts = {l: past_url(l) for l in LANGS}
    graph = [{"@type": "CollectionPage", "@id": page, "url": page, "name": d["title"], "inLanguage": L[lang]["html_lang"],
              "isPartOf": {"@id": BASE + "#site"}, "about": {"@id": BASE + "#bar"}}]
    body = simple_page(lang, d["h1"], d["h1"], d["lead"], event_html(lang, past_only=True), alt_urls=alts)
    return head(lang, d["title"], d["desc"], page, graph, alternates=alts) + body

def event_schema(lang, page_url):
    res = []
    for e in EVENTS:
        if e.get("past"):   # 活動結束後不再輸出 Event 結構化資料
            continue
        t = e["text"][lang]
        res.append({"@type": "Event", "@id": BASE + "#" + e["id"], "name": strip(t["title"]), "description": strip(t["lede"]),
            "startDate": e["start"], "endDate": e["end"], "doorTime": e["door"],
            "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": {"@type": "BarOrPub", "@id": BASE + "#bar", "name": "Nova Whisky Bar 新星威士忌酒館",
                         "address": {"@type": "PostalAddress", "streetAddress": "林森二路128巷14號2樓", "addressLocality": "苓雅區", "addressRegion": "高雄市", "postalCode": "802", "addressCountry": "TW"}},
            "image": [BASE + "assets/" + e["img"] + "-1600.jpg"],
            "organizer": {"@type": "Organization", "name": "Nova Whisky Bar 新星威士忌酒館", "url": BASE},
            "performer": {"@type": "Person", "name": e["performer"][lang]},
            "maximumAttendeeCapacity": e["seats"], "inLanguage": L[lang]["html_lang"],
            "offers": {"@type": "Offer", "price": e["price"], "priceCurrency": "TWD", "availability": "https://schema.org/InStock", "url": page_url + "#" + e["id"]}})
    return res

# ---------------------------------------------------------------
LANGS = ["zh", "en", "ja", "ko"]
HREFLANG = {"zh": "zh-TW", "en": "en", "ja": "ja", "ko": "ko"}

def url_of(lang):
    return BASE + L[lang]["path"]

def bar_schema(lang):
    d = L[lang]
    if lang == "zh":
        addr = {"@type": "PostalAddress", "streetAddress": "林森二路128巷14號2樓", "addressLocality": "苓雅區",
                "addressRegion": "高雄市", "postalCode": "802", "addressCountry": "TW"}
    else:
        addr = {"@type": "PostalAddress", "streetAddress": "2F., No. 14, Ln. 128, Linsen 2nd Rd.", "addressLocality": "Lingya Dist.",
                "addressRegion": "Kaohsiung City", "postalCode": "802", "addressCountry": "TW"}
    return {
        "@type": "BarOrPub", "@id": BASE + "#bar",
        "name": "Nova Whisky Bar",
        "alternateName": ["新星威士忌酒館", "Nova Whisky Bar 新星威士忌酒館", "高雄高地人小酒館", "Highlander Inn Takao"],
        "description": d["desc"], "url": url_of(lang), "image": [BASE + "assets/interior-2400.jpg", OG_IMG], "logo": BASE + "assets/logo-512.png",
        "telephone": TEL, "address": addr, "hasMap": MAP,
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Sunday", "Monday", "Wednesday", "Thursday", "Friday"], "opens": "20:00", "closes": "01:30"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "20:00", "closes": "02:00"},
        ],
        "acceptsReservations": True,
        "priceRange": "NT$500+ per person (minimum spend)",
        "currenciesAccepted": "TWD",
        "paymentAccepted": "Cash, Credit Card",
        "sameAs": [u for _, u in socials()],
        "knowsAbout": ["Scotch whisky", "Single malt whisky", "Independent bottlers", "Single cask whisky"],
        "parentOrganization": {"@type": "Organization", "name": "The Drunken Master 醉俠"},
    }

def faq_schema(lang, page_url):
    return {"@type": "FAQPage", "@id": page_url + "#faq", "mainEntity": [
        {"@type": "Question", "name": strip(html.unescape(q)),
         "acceptedAnswer": {"@type": "Answer", "text": strip(html.unescape(fill(a, lang)))}} for q, a in faq_items(lang)]}

def head(lang, title, desc, canonical, schema_graph, alternates=True, noindex=False, og=None):
    """alternates：True＝各語首頁；dict＝{lang: url} 這一頁的各語版本；False＝不加。
    og：文章頁用 dict(img=, w=, h=, type="article")。"""
    d = L[lang]
    alt = ""
    if alternates:
        urls = alternates if isinstance(alternates, dict) else {l: url_of(l) for l in LANGS}
        alt = "".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{u}">\n' for l, u in urls.items())
        alt += f'<link rel="alternate" hreflang="x-default" href="{urls.get("zh", BASE)}">\n'
    robots = '<meta name="robots" content="noindex">\n' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">\n'
    ld = json.dumps({"@context": "https://schema.org", "@graph": schema_graph}, ensure_ascii=False, indent=1)
    og = og or dict(img=OG_IMG, w=1200, h=630, type="website")
    return f"""<!DOCTYPE html>
<html lang="{d['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}<meta name="google-site-verification" content="{GSC_VERIFY}">
<link rel="canonical" href="{canonical}">
{alt}<meta name="theme-color" content="#F6F4EF">
<meta property="og:type" content="{og['type']}">
<meta property="og:site_name" content="Nova Whisky Bar 新星威士忌酒館">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og['img']}">
<meta property="og:image:width" content="{og['w']}">
<meta property="og:image:height" content="{og['h']}">
<meta property="og:locale" content="{d['og_locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{og['img']}">
<link rel="icon" href="{BASE}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{BASE}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{BASE}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{d['fonts']}&display=swap">
<link rel="stylesheet" href="{BASE}assets/style.css">
<script type="application/ld+json">
{ld}
</script>
</head>
"""

def age_gate(lang):
    d = L[lang]
    return f"""<div id="agegate" hidden><div class="ag-box"><img class="ag-mark" src="{BASE}assets/logo-mark.svg" alt="" width="64" height="73"><img class="ag-word" src="{BASE}assets/logo-en.svg" alt="Nova Whisky Bar" width="160" height="45"><p>{d['age_q']}</p>
<button type="button" id="ag-yes">{d['age_yes']}</button><a href="https://www.google.com/" class="ag-no">{d['age_no']}</a></div></div>
<script>(function(){{var g=document.getElementById('agegate'),ok=false;try{{ok=localStorage.getItem('nova_age_ok')==='1'}}catch(e){{}}
if(!ok){{g.hidden=false}}document.getElementById('ag-yes').onclick=function(){{try{{localStorage.setItem('nova_age_ok','1')}}catch(e){{}}g.hidden=true}};}})();</script>
"""

LANG_SHORT = {"zh": "繁中", "en": "EN", "ja": "日本語", "ko": "한국어"}  # 手機版語言切換用的短名稱

def header(lang, is_home=False, alt_urls=None):
    d = L[lang]
    def href(h):
        if h.startswith("#"):
            return h if is_home else url_of(lang) + h
        if h.startswith(".."):
            return BASE + h[3:]
        return BASE + h
    nav = "".join(f'<a href="{href(h)}">{t}</a>' for h, t in d["nav"])
    alt_urls = alt_urls or {}
    langs = "".join(f'<a href="{alt_urls.get(l, url_of(l))}" hreflang="{HREFLANG[l]}"{" aria-current=\"true\"" if l == lang else ""} aria-label="{L[l]["lang_name"]}"><span class="lf">{L[l]["lang_name"]}</span><span class="ls" aria-hidden="true">{LANG_SHORT[l]}</span></a>' for l in LANGS)
    return f"""<header class="top"><div class="wrap bar"><a class="brand" href="{url_of(lang)}"><img class="bm" src="{BASE}assets/logo-mark.svg" alt="" width="30" height="34"><img class="be" src="{BASE}assets/logo-en.svg" alt="Nova Whisky Bar 新星威士忌酒館" width="132" height="37"><span class="badge">22.6°N · Kaohsiung</span></a>
<nav class="nav" aria-label="Main">{nav}</nav><nav class="langs" aria-label="Language">{langs}</nav></div></header>
"""

def footer(lang):
    d = L[lang]
    extra = f'<p class="warn-extra">{d["warn_extra"]}</p>' if d["warn_extra"] else ""
    soc = "｜".join(f'<a href="{u}">{n}</a>' for n, u in socials())
    return f"""<footer class="foot"><div class="wrap">
<p class="flogo"><img src="{BASE}assets/logo-mark.svg" alt="" width="44" height="50"><img src="{BASE}assets/logo-zh.svg" alt="新星威士忌酒館" width="194" height="32"></p>
<p class="warn">未成年請勿飲酒｜禁止酒駕｜飲酒過量有害健康｜短時間大量攝取酒精容易致命</p>{extra}
<p class="nap"><strong>Nova Whisky Bar 新星威士忌酒館</strong>（原 高雄高地人小酒館 Highlander Inn Takao）<br>
高雄市苓雅區林森二路128巷14號 2樓<br>2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City, Taiwan<br>
20:00–01:30 (Sun, Mon, Wed–Fri)｜20:00–02:00 (Sat)｜Closed Tue｜<a href="tel:{TEL}">{TEL_DISPLAY}</a></p>
<p class="nap">{soc}</p>
<p class="small">醉俠 The Drunken Master ・ 南曜蒸餾所 NOVA Distillery ・ <span class="nw">最後更新 {UPDATED}</span></p>
</div></footer>
"""

PLATE = """<svg viewBox="0 0 1200 540" role="img" aria-label="{label}" preserveAspectRatio="xMidYMid slice">
<defs>
<linearGradient id="pw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0ECE3"/><stop offset="1" stop-color="#E2DACB"/></linearGradient>
<radialGradient id="glow" cx="50%" cy="55%" r="40%"><stop offset="0" stop-color="#8C5A2B" stop-opacity=".22"/><stop offset="1" stop-color="#8C5A2B" stop-opacity="0"/></radialGradient>
<linearGradient id="dram" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9803F" stop-opacity=".8"/><stop offset="1" stop-color="#6E401A"/></linearGradient>
<g id="bt"><path d="M0 0 V-62 L8 -74 V-96 H20 V-74 L28 -62 V0" fill="none" stroke="#6B665E" stroke-width="1.1"/></g>
<g id="bt2"><path d="M0 0 V-48 Q0 -58 10 -60 V-84 H20 V-60 Q30 -58 30 -48 V0" fill="none" stroke="#6B665E" stroke-width="1.1"/></g>
</defs>
<rect width="1200" height="540" fill="url(#pw)"/><rect width="1200" height="540" fill="url(#glow)"/>
<g stroke="#C8C0B2" stroke-width="1"><line x1="70" y1="210" x2="1130" y2="210"/><line x1="70" y1="370" x2="1130" y2="370"/></g>
<g opacity=".55"><use href="#bt" x="110" y="210"/><use href="#bt2" x="160" y="210"/><use href="#bt" x="212" y="210"/><use href="#bt2" x="262" y="210"/><use href="#bt" x="314" y="210"/>
<use href="#bt2" x="120" y="370"/><use href="#bt" x="172" y="370"/><use href="#bt" x="222" y="370"/><use href="#bt2" x="272" y="370"/>
<use href="#bt" x="850" y="210"/><use href="#bt2" x="900" y="210"/><use href="#bt" x="952" y="210"/><use href="#bt2" x="1002" y="210"/><use href="#bt" x="1054" y="210"/>
<use href="#bt2" x="868" y="370"/><use href="#bt" x="920" y="370"/><use href="#bt2" x="970" y="370"/><use href="#bt" x="1022" y="370"/></g>
<line x1="70" y1="270" x2="1130" y2="270" stroke="#8C5A2B" stroke-width=".9" stroke-dasharray="2 7"/>
<text x="1128" y="262" text-anchor="end" fill="#8C5A2B" font-family="Cormorant Garamond, serif" font-size="17" letter-spacing="3">22.6°N</text>
<circle cx="600" cy="285" r="150" fill="none" stroke="#1A1917" stroke-width=".8" opacity=".18"/>
<path d="M560 318 C560 352 576 372 600 372 C624 372 640 352 640 318 Z" fill="url(#dram)"/>
<ellipse cx="600" cy="318" rx="40" ry="6" fill="#C9935A" opacity=".7"/>
<path d="M575 200 H625 C623 240 642 276 642 316 C642 356 625 378 600 378 C575 378 558 356 558 316 C558 276 577 240 575 200 Z" fill="none" stroke="#1A1917" stroke-width="1.5"/>
<ellipse cx="600" cy="200" rx="25" ry="4.5" fill="none" stroke="#1A1917" stroke-width="1.2"/>
<path d="M586 378 L583 402 H617 L614 378" fill="none" stroke="#1A1917" stroke-width="1.3"/><ellipse cx="600" cy="402" rx="27" ry="5" fill="none" stroke="#1A1917" stroke-width="1.3"/>
<image href="{mark}" x="574" y="96" width="52" height="59"/>
<g stroke="#1A1917" stroke-width=".9" opacity=".5"><path d="M40 60V40H60M1140 40H1160V60M40 480V500H60M1140 500H1160V480" fill="none"/></g>
<text x="600" y="462" text-anchor="middle" fill="#6B665E" font-family="Cormorant Garamond, serif" font-size="14" letter-spacing="6">HIGHLANDER INN TAKAO → NOVA WHISKY BAR · 2026</text>
</svg>"""

def faq_items(lang):
    return [(q, a) for q, a in FAQ[lang] if strip(fill(a, lang))]

def faq_html(lang, n=None):
    items = faq_items(lang) if n is None else faq_items(lang)[:n]
    return "".join(f'<details><summary><span class="qn">{i+1:02d}</span><span class="qt">{q}</span></summary><p>{fill(a, lang)}</p></details>\n' for i, (q, a) in enumerate(items))

def sect(sid, k, h, inner, alt=False):
    return f'<section id="{sid}" class="band{" alt" if alt else ""}"><div class="wrap split"><div class="sh"><p class="k">{k}</p><h2>{h}</h2></div><div class="sb">{inner}</div></div></section>\n'

def home(lang):
    d = L[lang]
    page = url_of(lang)
    graph = [bar_schema(lang), {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "Nova Whisky Bar 新星威士忌酒館", "inLanguage": d["html_lang"]}]
    if lang != "zh":
        graph.append(faq_schema(lang, page))
    graph += event_schema(lang, page)
    about = "".join((f'<p class="beat">{p}</p>' if i == 1 else f"<p>{p}</p>") for i, p in enumerate(d["about"]))
    facts = "".join(f'<div><p class="k2">{a}</p><p class="fv">{b}</p></div>' for a, b in d["facts"])
    about_inner = f'<blockquote>「{d["quote"]}」</blockquote>{about}<div class="facts">{facts}</div>'
    drink = "".join(f'<article><h3>{t}</h3><p>{p}</p></article>' for t, p in d["drink"])
    visit = "".join(f"<div><dt>{k}</dt><dd>{fill(v, lang)}</dd></div>" for k, v in d["visit"] if strip(fill(v, lang)))
    soc = "".join(f'<a class="btn ghost" href="{u}">{n}</a>' for n, u in socials())
    family = "".join(f'<li><strong>{t}</strong><span>{p}</span></li>' for t, p in d["family"])
    side = "".join(f"<p>{s}</p>" for s in d["side"])
    arts = post_cards(lang, HOME_POSTS, "cards scroll")
    journal_block = sect("journal", d["journal_k"], d["journal_h"], f'{arts}<p class="more-row"><a class="more" href="journal/">{d["journal_more"]} →</a></p>') if arts else ""
    past_link = f'<p class="more-row"><a class="more" href="{past_url(lang)}">{PAST_PAGE[lang]["link"]} →</a></p>' if any(e.get("past") for e in EVENTS) else ""
    if lang == "zh":
        faq_inner = faq_html(lang, 6) + f'<p class="more-row"><a class="more" href="faq/">{d["faq_more"]} →</a></p>'
        faq_href = "faq/"
    else:
        faq_inner = faq_html(lang)
        faq_href = "#faq"
    body = f"""<body>
{age_gate(lang)}{header(lang, True)}<main id="main">
<section class="hero"><div class="wrap">
<div class="strap"><span>{d['strap'][0]}</span><span>{d['strap'][1]}</span></div>
<div class="mast"><div class="mast-l"><h1><span class="h1en">Nova Whisky Bar</span><span class="h1zh">{d['h1_sub']}</span></h1>
<p class="lead">{d['lead']}</p><p class="formerly">{d['formerly']}</p></div>
<div class="mast-r"><img class="hero-mark" src="{BASE}assets/logo-mark.svg" alt="Nova Whisky Bar logo" width="120" height="137"><div class="side">{side}</div><p class="btns"><a class="btn" href="{MAP}">{d['btn_map']}</a><a class="btn ghost" href="{faq_href}">{d['btn_faq']}</a></p></div></div>
<figure class="plate photo"><picture><source type="image/webp" srcset="{BASE}assets/interior-900.webp 900w, {BASE}assets/interior-1600.webp 1600w, {BASE}assets/interior-2400.webp 2400w" sizes="(max-width:1160px) 92vw, 1040px"><img src="{BASE}assets/interior-1600.jpg" srcset="{BASE}assets/interior-900.jpg 900w, {BASE}assets/interior-1600.jpg 1600w, {BASE}assets/interior-2400.jpg 2400w" sizes="(max-width:1160px) 92vw, 1040px" width="2400" height="1351" alt="{html.escape(d['photo_alt'])}" fetchpriority="high"></picture><figcaption>{d['fig_caption']}</figcaption></figure>
</div></section>
{sect("about", d["about_k"], d["about_h"], about_inner)}
<section id="drink" class="band alt"><div class="wrap"><div class="sh row"><p class="k">{d['drink_k']}</p><h2>{d['drink_h']}</h2></div><div class="grid3">{drink}</div></div></section>
{sect("tastings", d["events_k"], d["events_h"], f'<p>{d["events"]}</p>' + event_html(lang) + past_link)}
{sect("visit", d["visit_k"], d["visit_h"], f'<dl class="info">{visit}</dl><p class="note">{d["visit_note"]}</p><p class="btns"><a class="btn" href="{MAP}">{d["btn_map"]}</a>{soc}</p>', alt=True)}
{sect("faq", d["faq_k"], d["faq_h"], faq_inner)}
{sect("family", d["family_k"], d["family_h"], f'<ul class="list">{family}</ul>', alt=True)}
{journal_block}</main>
{footer(lang)}<script>(function(){{function o(){{var h=location.hash.slice(1),e=h&&document.getElementById(h);if(e&&e.tagName==='DETAILS'){{e.open=true;e.scrollIntoView()}}}}o();addEventListener('hashchange',o)}})();</script></body>
</html>
"""
    return head(lang, d["title"], d["desc"], page, graph) + body

def simple_page(lang, crumb, h1, lead, inner, alt_urls=None):
    return f"""<body>
{age_gate(lang)}{header(lang, alt_urls=alt_urls)}<main id="main"><section class="band"><div class="wrap narrow">
<p class="crumb"><a href="{url_of(lang)}">Nova Whisky Bar</a> / {crumb}</p>
<h1 class="page">{h1}</h1><p class="lead">{lead}</p>
{inner}
</div></section></main>
{footer(lang)}</body></html>
"""

def faq_page():
    lang = "zh"
    page = BASE + "faq/"
    title = "常見問題｜Nova Whisky Bar 新星威士忌酒館（高雄苓雅威士忌酒吧）"
    desc = "Nova Whisky Bar 新星威士忌酒館常見問題：新手與一個人來適不適合、半杯、Highball 與調酒、地址、營業時間、訂位、品酒會，以及和高雄高地人小酒館的關係。"
    graph = [faq_schema(lang, page), bar_schema(lang),
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Nova Whisky Bar", "item": BASE},
                 {"@type": "ListItem", "position": 2, "name": "常見問題", "item": page}]}]
    body = simple_page(lang, "常見問題", "常見問題", "關於 Nova Whisky Bar 新星威士忌酒館，第一次來的客人最常問的幾件事。", f'<div class="faq">{faq_html(lang)}</div>')
    return head(lang, title, desc, page, graph, alternates=False) + body

JOURNAL_UI = {
    "zh": dict(title="文章與品飲紀錄｜Nova Whisky Bar 新星威士忌酒館",
               desc="Nova Whisky Bar 新星威士忌酒館的威士忌文章與【座標 22.6°N｜新星亮這杯】品飲紀錄：酒廠故事、桶型知識與獨立裝瓶單桶。",
               h1="文章與品飲紀錄", lead="【座標 22.6°N｜新星亮這杯】與 Nova 的威士忌知識整理。新文章會陸續從社群搬過來。"),
    "en": dict(title="Journal & Tasting Notes | Nova Whisky Bar, Kaohsiung",
               desc="Whisky articles and 22.6°N | Nova in the Glass tasting notes from Nova Whisky Bar in Kaohsiung, Taiwan: distillery stories, casks and independent single casks.",
               h1="Journal", lead="22.6°N | Nova in the Glass — tasting notes and whisky stories from Nova, in English."),
    "ja": dict(title="記事・テイスティングノート｜Nova Whisky Bar 新星威士忌酒館（高雄）",
               desc="台湾・高雄の Nova Whisky Bar によるウイスキー記事とテイスティングノート「22.6°N | Nova in the Glass」。蒸溜所の物語、樽、独立瓶詰めのシングルカスク。",
               h1="記事", lead="テイスティングノート「22.6°N | Nova in the Glass」とウイスキーの話を、日本語でお届けします。"),
    "ko": dict(title="글・테이스팅 노트｜Nova Whisky Bar 新星威士忌酒館 (가오슝)",
               desc="대만 가오슝 Nova Whisky Bar의 위스키 글과 테이스팅 노트 「22.6°N | Nova in the Glass」. 증류소 이야기, 캐스크, 독립 병입 싱글 캐스크.",
               h1="글", lead="테이스팅 노트 「22.6°N | Nova in the Glass」와 위스키 이야기를 한국어로 전합니다."),
}

def journal_page(lang="zh"):
    page = journal_url(lang)
    j = JOURNAL_UI[lang]
    items = articles_for(lang)
    arts = f'<h2 class="post-h">{POST_UI[lang]["notes_h"]}</h2>' + post_cards(lang)
    if lang == "zh" and ARTICLES:
        arts += f'<h2 class="post-h">{KNOW_H[lang]}</h2><ul class="list">' + "".join(article_li(a) for a in ARTICLES) + "</ul>"
    graph = [{"@type": "CollectionPage", "@id": page, "url": page, "name": j["title"], "inLanguage": L[lang]["html_lang"],
              "isPartOf": {"@id": BASE + "#site"}, "about": {"@id": BASE + "#bar"},
              "hasPart": [dict({"@type": "Article", "headline": a["title"], "url": a["url"]}, **({"datePublished": a["date"]} if a.get("date") else {})) for a in items]}]
    alts = {l: journal_url(l) for l in LANGS}
    body = simple_page(lang, POST_UI[lang]["crumb"], j["h1"], j["lead"], arts, alt_urls=alts)
    return head(lang, j["title"], j["desc"], page, graph, alternates=alts) + body

def post_page(p, lang):
    t = p["text"][lang]; ui = POST_UI[lang]
    page = post_url(p, lang)
    title = f"【{SERIES[lang]}】{t['title']}｜Nova Whisky Bar" + (" 新星威士忌酒館" if lang == "zh" else "")
    img = p["img"]; big = f"{BASE}assets/{img}-1080.jpg"
    alts = {l: post_url(p, l) for l in LANGS if l in p["text"]}
    graph = [{"@type": "BlogPosting", "@id": page + "#post", "headline": t["title"], "description": t["desc"],
              "inLanguage": L[lang]["html_lang"], "url": page,
              "datePublished": p["date"], "dateModified": p["date"], "image": [big],
              "author": {"@type": "Person", "name": "醉郭", "alternateName": "Drunken Kuo", "url": "https://www.instagram.com/drunkenkuo/"},
              "publisher": {"@id": BASE + "#bar"}, "about": {"@type": "Thing", "name": p["about"]},
              "isPartOf": {"@id": journal_url(lang)}, "mainEntityOfPage": page},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Nova Whisky Bar", "item": url_of(lang)},
                 {"@type": "ListItem", "position": 2, "name": ui["crumb"], "item": journal_url(lang)},
                 {"@type": "ListItem", "position": 3, "name": t["title"], "item": page}]}]
    info = "".join(f"<div><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>" for k, v in t["info"])
    notes = "".join(f"<div><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>" for k, v in t["notes"])
    body_p = "".join(f"<p>{html.escape(x)}</p>" for x in t["body"])
    inner = f"""<p class="k">{SERIES[lang]}</p><p class="meta">{date_tag(p['date'])}</p>
<figure class="post-fig"><picture><source type="image/webp" srcset="{BASE}assets/{img}-720.webp 720w, {BASE}assets/{img}-1080.webp 1080w" sizes="(max-width:600px) 92vw, 460px"><img src="{big}" srcset="{BASE}assets/{img}-720.jpg 720w, {big} 1080w" sizes="(max-width:600px) 92vw, 460px" width="1080" height="1350" alt="{html.escape(t['alt'])}" fetchpriority="high"></picture>{('<figcaption>' + html.escape(t['fig']) + '</figcaption>') if t.get('fig') else ''}</figure>
<dl class="info">{info}</dl>
<div class="article">{body_p}</div>
<h2 class="post-h">{ui['notes_h']}</h2>
<dl class="info notes">{notes}</dl>
<p class="closing">{html.escape(ui['closing'])}</p>"""
    crumb = f'<a href="{journal_url(lang)}">{ui["crumb"]}</a> / {html.escape(t["title"])}'
    body = simple_page(lang, crumb, html.escape(t["title"]), html.escape(t["lead"]), inner, alt_urls=alts)
    og = dict(img=big, w=1080, h=1350, type="article")
    return head(lang, title, t["desc"], page, graph, alternates=alts, og=og) + body

def article_template():
    lang = "zh"
    page = BASE + "journal/SLUG/"
    title = "【座標 22.6°N｜新星亮這杯】酒款名稱｜Nova Whisky Bar 新星威士忌酒館"
    desc = "（一句話描述這支酒：酒廠、年份、桶型、裝瓶商，與 Nova 的品飲重點。120 字內。）"
    graph = [{"@type": "BlogPosting", "headline": "酒款名稱", "inLanguage": "zh-TW", "url": page,
              "datePublished": "YYYY-MM-DD", "dateModified": "YYYY-MM-DD", "image": OG_IMG,
              "author": {"@type": "Person", "name": "醉郭"},
              "publisher": {"@id": BASE + "#bar"}, "about": {"@type": "Thing", "name": "酒款名稱"},
              "mainEntityOfPage": page}]
    inner = """<p class="k">座標 22.6°N｜新星亮這杯</p><p class="meta"><time datetime="YYYY-MM-DD">YYYY/MM/DD</time></p>
<dl class="info"><div><dt>酒廠</dt><dd>—</dd></div><div><dt>裝瓶商</dt><dd>—</dd></div><div><dt>年份／酒齡</dt><dd>—</dd></div><div><dt>桶型／桶號</dt><dd>—</dd></div><div><dt>酒精度</dt><dd>—</dd></div><div><dt>瓶數</dt><dd>—</dd></div></dl>
<div class="article"><p>（貼上社群的繁中文案正文，段落照原樣分開即可。）</p><p class="beat">（關鍵轉折的單行短句）</p><p>（品飲描述）</p>
<p>這杯在高雄苓雅的 Nova Whisky Bar 新星威士忌酒館喝得到，數量有限，以現場為準。</p></div>"""
    body = simple_page(lang, '<a href="' + BASE + 'journal/">文章</a> / 酒款名稱', "酒款名稱", "（一句話導言）", inner)
    return head(lang, title, desc, page, graph, alternates=False, noindex=True) + body

def page_404():
    return f"""<!DOCTYPE html><html lang="zh-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>找不到頁面｜Nova Whisky Bar</title><meta name="robots" content="noindex"><link rel="stylesheet" href="{BASE}assets/style.css"></head>
<body><main class="wrap narrow" style="padding:18vh 0"><img src="{BASE}assets/logo-mark.svg" alt="" width="60" height="68"><h1 class="page">這杯好像倒空了</h1><p>找不到這個頁面。<a href="{BASE}">回到 Nova Whisky Bar 首頁</a></p></main></body></html>
"""

def sitemap():
    urls = []
    for l in LANGS:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[x]}" href="{url_of(x)}"/>' for x in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}"/>'
        urls.append(f"<url><loc>{url_of(l)}</loc><lastmod>{UPDATED}</lastmod>{alts}</url>")
    urls.append(f"<url><loc>{BASE}faq/</loc><lastmod>{UPDATED}</lastmod></url>")
    def group(pages, lastmod):
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[x]}" href="{u}"/>' for x, u in pages.items())
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{pages.get("zh", next(iter(pages.values())))}"/>'
        for u in pages.values():
            urls.append(f"<url><loc>{u}</loc><lastmod>{lastmod}</lastmod>{alts}</url>")
    group({l: journal_url(l) for l in LANGS}, UPDATED)
    if any(e.get("past") for e in EVENTS):
        group({l: past_url(l) for l in LANGS}, UPDATED)
    for p in POSTS:
        group({l: post_url(p, l) for l in LANGS if l in p["text"]}, p["date"])
    for a in ARTICLES:
        if a["url"].startswith(BASE):
            urls.append(f"<url><loc>{a['url']}</loc></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")

def robots():
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Googlebot"]
    s = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
    return s + f"User-agent: *\nAllow: /\nDisallow: /journal/_template/\n\nSitemap: {BASE}sitemap.xml\nSitemap: {BASE}sitemap.txt\n"

def llms():
    def plain(key):
        v = FACTS[key]["zh"]
        return v if v else "（尚未提供）"
    faq_lines = "\n".join(f"- {strip(html.unescape(q))}：{strip(html.unescape(fill(a, 'zh')))}" for q, a in faq_items("zh"))
    faq_lines = re.sub(r"【待填：[^】]+】", "（尚未提供）", faq_lines)
    arts = "\n".join(f"- [{a['title']}]({a['url']})：{a['summary']}" for a in articles_for("zh"))
    langname = {"en": "English", "ja": "日本語", "ko": "한국어"}
    for p in POSTS:
        others = "、".join(f"[{langname[l]}]({post_url(p, l)})" for l in ("en", "ja", "ko") if l in p["text"])
        if others:
            arts = arts.replace(f"({post_url(p, 'zh')})：{p['text']['zh']['summary']}", f"({post_url(p, 'zh')})：{p['text']['zh']['summary']}（{others}）")
    soc = "\n".join(f"- {n}：{u}" for n, u in socials())
    extra = "".join(f"- {lab}：{FACTS[k]['zh']}\n" for k, lab in [("price","消費方式"),("language","外語服務"),("payment","付款方式"),("bottles","酒款數量")] if FACTS[k]["zh"])
    return f"""# Nova Whisky Bar 新星威士忌酒館

> 高雄市苓雅區的威士忌酒吧，安靜、適合一個人獨飲。以蘇格蘭單一麥芽、獨立裝瓶與單桶威士忌為主，單杯超過 NT$500 的酒款可點半杯，也有 Highball、調酒與無酒精飲料。前身為高雄高地人小酒館（Highlander Inn Takao），2026 年 4 月更名。屬於醉俠 The Drunken Master 體系，與建置中的南曜蒸餾所 NOVA Distillery 同一團隊。
> A quiet, solo-friendly whisky bar in Lingya District, Kaohsiung, Taiwan (formerly Highlander Inn Takao), focused on Scotch single malts, independent bottlings and single casks. Half pours available for drams over NT$500.

## 基本資料
- 店名：Nova Whisky Bar 新星威士忌酒館（舊名：高雄高地人小酒館 Highlander Inn Takao）
- 類型：威士忌酒吧（Whisky Bar）
- 地址：高雄市苓雅區林森二路128巷14號 2樓／2F., No. 14, Ln. 128, Linsen 2nd Rd., Lingya Dist., Kaohsiung City, Taiwan
- 營業時間：週日、週一、週三至週五 20:00–01:30；週六 20:00–02:00；週二公休／Sun, Mon, Wed–Fri 20:00–01:30; Sat 20:00–02:00; closed Tue
- 電話：(07) 330-8050／+886-7-330-8050
{extra}
## 官方社群
{soc}

## 即將舉辦的品酒會
- 2027/01/05（二）19:30–21:30（19:20 進場）「時光樂章｜亞伯樂的時間滋味」：Nova Whisky Bar 店長郭羿良主講，五款 Aberlour（1980 年代初裝瓶的 Aberlour-Glenlivet 12yo Pure Malt、12yo Double Cask、14yo Double Cask、21yo Single Batch、A’Bunadh Batch #81）。限定 20 名，NT$600／人，請先私訊 Instagram 或 Facebook 確認名額。活動頁：{BASE}#aberlour-20270105
- 2027/01/12（二）19:30–21:30（19:20 進場）「怎麼挑桶，他們知道｜Douglas Laing 道格拉斯蘭恩品酒會」：Douglas Laing & Co. 亞太區品牌大使 John Hung 主講，八款酒（Big Peat Friends of Fèis Ìle 2026、Scallywag The Winter Edition 2025，以及 Old Particular 單桶 Bowmore 9yo、Laphroaig 10yo、Macduff 12yo、Mortlach 12yo、Scallywag’s Finest 15yo、Bunnahabhain 18yo）。限定 22 名，NT$1,000／人，請先私訊 Instagram 或 Facebook 確認名額。活動頁：{BASE}#douglas-laing-20270112

## 過往品酒會
- 2026/12/15（二）「零到一百三十二｜布萊迪的泥煤光譜」（已結束）：人頭馬君度品牌大使 James 主講，八款 Bruichladdich／Port Charlotte／Octomore（含 PC5 Redux、Octomore 17.1／17.2／17.3、OBA Redux）。過往品酒會頁：{BASE}tastings/。新的品酒會場次會在官方 Instagram、Facebook 與 Threads 公布。

## 適合誰
- 想喝蘇格蘭單一麥芽、獨立裝瓶、單桶威士忌的人
- 想一個人安靜喝酒，或兩三人輕聲聊天的人
- 威士忌新手：可依口味推薦，高價酒款可點半杯
- 同行有人不喝純飲：有 Highball、調酒與無酒精飲料
- 來高雄旅遊、想找威士忌酒吧的旅客（網站有英日韓語頁面）

## 頁面
- [繁體中文首頁]({BASE})
- [常見問題]({BASE}faq/)
- [English]({BASE}en/)
- [日本語]({BASE}ja/)
- [한국어]({BASE}ko/)
- [文章與品飲紀錄]({BASE}journal/)（[English]({BASE}en/journal/)、[日本語]({BASE}ja/journal/)、[한국어]({BASE}ko/journal/)）

## 常見問題
{faq_lines}

## 文章
{arts}
"""

CSS = r"""
/* VOICE 安靜、節制的威士忌酒吧刊物
   IDEA  一本酒吧的季刊：刊頭、版畫插圖、編排整齊的欄位
   PICTURE 刊頭下方的版畫：酒架、品飲杯與北緯 22.6 度線
   COLOUR 米白紙、墨黑、威士忌琥珀
   TYPE  Cormorant Garamond 搭配 Noto Serif／Sans（依語言） */
:root{--paper:#F6F4EF;--paper2:#EDE9E0;--ink:#1A1917;--stone:#6B665E;--line:#DBD6CC;--whisky:#8C5A2B;--soft:#EFE7DC;
--display:"Cormorant Garamond","Noto Serif TC",serif;--serif:"Noto Serif TC","Cormorant Garamond",serif;--sans:"Noto Sans TC",system-ui,sans-serif}
html[lang=ja]{--serif:"Noto Serif JP","Cormorant Garamond",serif;--sans:"Noto Sans JP",system-ui,sans-serif;--display:"Cormorant Garamond","Noto Serif JP",serif}
html[lang=ko]{--serif:"Noto Serif KR","Cormorant Garamond",serif;--sans:"Noto Sans KR",system-ui,sans-serif;--display:"Cormorant Garamond","Noto Serif KR",serif}
*{box-sizing:border-box;min-width:0}html{--hdr:69px;scroll-behavior:smooth;scroll-padding-top:calc(var(--hdr) + 18px)}
body{margin:0;background:var(--paper);color:var(--ink);font:300 16px/1.9 var(--sans);-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:var(--whisky);text-underline-offset:3px}a:hover{color:var(--ink)}
::selection{background:var(--whisky);color:var(--paper)}
.wrap{max-width:1120px;margin:0 auto;padding:0 max(5vw,18px)}.narrow{max-width:820px}
h1,h2,h3{font-weight:400;margin:0;text-wrap:balance}blockquote,.h1zh{text-wrap:balance}.nw{white-space:nowrap}
.top{position:sticky;top:0;z-index:10;background:rgba(246,244,239,.95);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
.bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 26px;min-height:68px;padding-top:10px;padding-bottom:10px}
.brand{color:var(--ink);text-decoration:none;display:flex;align-items:center;gap:12px;flex-wrap:wrap}.brand .bm{height:34px;width:auto}.brand .be{height:37px;width:auto}
.badge{font-family:var(--sans);font-size:11px;letter-spacing:.12em;color:var(--stone);border:1px solid var(--line);padding:1px 8px;border-radius:2px}
.nav{display:flex;flex-wrap:nowrap;gap:4px 22px;flex:1;justify-content:flex-end;white-space:nowrap}.nav a{color:var(--stone);text-decoration:none;font-size:14px;padding:6px 0}.nav a:hover{color:var(--whisky)}
.langs{display:flex;gap:12px;border-left:1px solid var(--line);padding-left:24px;white-space:nowrap}.langs a{color:var(--stone);text-decoration:none;font-size:13px;padding:6px 0}.langs a:hover{color:var(--whisky)}.langs a[aria-current]{color:var(--ink);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:6px}
.hero{padding:26px 0 60px}
.strap{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:10px 0;display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 20px;font-size:12px;color:var(--stone);letter-spacing:.06em}
.mast{display:grid;grid-template-columns:minmax(0,8fr) minmax(0,4fr);gap:40px;align-items:end;padding:42px 0 34px}
.h1en{display:block;font-family:var(--display);font-size:clamp(46px,7vw,76px);line-height:1;letter-spacing:-.01em}
.h1zh{display:block;font-family:var(--serif);font-size:clamp(24px,3.4vw,36px);letter-spacing:.08em;margin-top:14px;color:rgba(26,25,23,.9)}
.lead{font-size:17px;line-height:1.95;max-width:44em;margin:26px 0 0}
.formerly{margin:18px 0 0;padding-left:14px;border-left:2px solid var(--whisky);font-size:13px;color:var(--stone)}
.mast-r{display:flex;flex-direction:column;align-items:flex-end;gap:20px;text-align:right}.hero-mark{width:120px;height:auto}
.side p{margin:0;font-size:13px;line-height:1.9;color:var(--stone)}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.btn{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;background:var(--ink);color:var(--paper);text-decoration:none;font-size:14px;border:1px solid var(--ink);border-radius:2px;transition:background .25s}
.btn:hover{background:var(--whisky);border-color:var(--whisky);color:var(--paper)}
.btn.ghost{background:transparent;color:var(--ink);border-color:var(--line)}.btn.ghost:hover{border-color:var(--whisky);color:var(--whisky);background:transparent}
.plate{margin:0;border-top:1px solid var(--line);padding-top:22px}
.plate svg{display:block;width:100%;aspect-ratio:1200/540;border:1px solid var(--line);border-radius:2px;background:var(--paper2)}
.plate.photo img{display:block;width:100%;height:auto;aspect-ratio:2400/1351;object-fit:cover;border-radius:2px;background:#2a241d}
.plate figcaption{margin-top:10px;font-size:12px;font-weight:400;color:var(--stone);letter-spacing:.06em}
.band{padding:clamp(52px,7vw,96px) 0;border-top:1px solid var(--line)}.band.alt{background:rgba(237,233,224,.5)}
.split{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:48px}
.k{margin:0;font-size:13px;color:var(--whisky);letter-spacing:.08em;font-family:var(--display);font-style:italic;font-size:17px}
.sh h2{font-family:var(--serif);font-size:clamp(24px,3vw,32px);letter-spacing:.04em;margin-top:6px;line-height:1.35}
.sh.row{margin-bottom:34px}
.sb>p,.sb .article p{margin:0 0 1.1em}
blockquote{margin:0 0 28px;font-family:var(--serif);font-size:clamp(22px,2.6vw,30px);line-height:1.5;font-weight:400}
.beat{font-family:var(--serif);font-size:19px;color:var(--whisky);margin:26px 0!important}
.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;border-top:1px solid var(--line);margin-top:30px;padding-top:20px}
.k2{margin:0;font-size:12px;color:var(--stone);letter-spacing:.08em}.fv{margin:4px 0 0;font-family:var(--serif);font-size:15px;font-weight:400}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid var(--line);background:var(--paper)}
.grid3 article{padding:30px 28px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);transition:background .3s}
.grid3 article:nth-child(3n){border-right:0}.grid3 article:nth-last-child(-n+3){border-bottom:0}.grid3 article:hover{background:rgba(239,231,220,.5)}
.grid3 h3{font-family:var(--serif);font-size:19px;font-weight:500;letter-spacing:.04em;margin-bottom:10px}.grid3 p{margin:0;font-size:15px;color:rgba(26,25,23,.8)}
.info{margin:0;border-top:1px solid var(--line)}.info>div{display:grid;grid-template-columns:8em minmax(0,1fr);gap:16px;padding:16px 0;border-bottom:1px solid var(--line)}
.info dt{font-size:13px;color:var(--stone)}.info dd{margin:0}.info small{color:var(--stone);font-size:13px}
.note,.crumb,.meta{font-size:14px;color:var(--stone)}.note{margin:16px 0 22px}
details{border-bottom:1px solid var(--line);padding:4px 0}details:first-child{border-top:1px solid var(--line)}
summary{display:flex;gap:16px;align-items:baseline;cursor:pointer;list-style:none;padding:18px 0;min-height:44px}summary::-webkit-details-marker{display:none}
summary::after{content:"＋";margin-left:auto;color:var(--stone);font-size:14px}details[open] summary::after{content:"－"}
.qn{font-variant-numeric:lining-nums tabular-nums;font-family:var(--display);color:var(--whisky);font-size:15px;flex:none}.qt{font-family:var(--serif);font-size:17px;font-weight:400;line-height:1.6}
summary:hover .qt{color:var(--whisky)}details p{margin:0 0 20px;padding-left:34px;font-size:15px;color:rgba(26,25,23,.85)}
.list{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}.list li{padding:16px 0;border-bottom:1px solid var(--line)}
.list strong,.list a{display:block;font-family:var(--serif);font-weight:500}.list span{color:var(--stone);font-size:15px}.list time{display:block;color:var(--stone);font-size:13px;letter-spacing:.04em;margin:2px 0 4px}
.news{list-style:none;padding:0;margin:20px 0 0}.news li{display:flex;gap:16px;padding:12px 0;border-top:1px solid var(--line)}.news time{color:var(--whisky);font-size:13px;flex:none;padding-top:2px}
.more{display:inline-block;margin-top:18px}.more-row{margin:0;text-align:right}.more-row .more{margin-top:30px}
.cards{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px 22px}
.cards a{display:block;color:inherit;text-decoration:none}.cards img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;border-radius:2px;background:#2a241d;transition:opacity .3s}
.cards a:hover img{opacity:.88}.cards a:hover .ct{color:var(--whisky)}
.cards time{display:block;margin:12px 0 4px;font-size:13px;color:var(--stone);letter-spacing:.04em}.cards .ct{display:block;font-family:var(--serif);font-weight:500;font-size:16px;line-height:1.55}
.event{border:1px solid var(--line);background:var(--paper);margin-top:26px}.event img{display:block;width:100%;height:auto;aspect-ratio:1600/837;background:#1a1714}
.ev-body{padding:26px 28px 28px}.ev-body h3{font-family:var(--serif);font-size:22px;font-weight:500;letter-spacing:.03em;margin:0 0 12px;line-height:1.45}.ev-body>p{margin:0 0 18px}
.lineup-h{font-family:var(--display);font-style:italic;color:var(--whisky);font-size:17px;margin:24px 0 6px}.lg{margin:14px 0 4px;font-size:13px;color:var(--stone);letter-spacing:.04em}
.lineup ol{margin:0;padding:0;list-style:none;border-top:1px solid var(--line)}.lineup li{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:8px 0;border-bottom:1px solid var(--line);font-size:15px}
.lineup li.two>span:first-child{flex:1 1 0;min-width:0}.cask{flex:0 0 100%;margin-top:-8px;font-size:13px;line-height:1.7;color:var(--stone)}
.meta2{color:var(--stone);white-space:nowrap}.ev-body .btns{margin-top:22px}
.terms{margin-top:26px}.terms summary{padding:14px 0}.terms ul{margin:0 0 14px;padding-left:1.2em;font-size:14px;line-height:1.8;color:rgba(26,25,23,.85)}.terms li{margin:0 0 6px}.terms .lg{margin:14px 0 4px;padding-left:0;font-size:13px;color:var(--stone)}
.tl{display:inline-block;word-break:keep-all;overflow-wrap:anywhere}
.event.fold>summary{display:block;padding:0;min-height:0}.event.fold>summary::after{content:none}
.ev-more{display:flex;align-items:center;justify-content:space-between;padding:13px 20px;font-size:14px;letter-spacing:.04em;color:var(--stone);border-top:1px solid var(--line)}
.ev-more::after{content:"＋";font-size:14px}.event.fold[open] .ev-more::after{content:"－"}.event.fold>summary:hover .ev-more{color:var(--ink)}
.event.past+.event.past{margin-top:34px}
.event.fold{padding:0}.event.fold:first-child{border-top:1px solid var(--line)}.event.fold .ev-body p{padding-left:0;font-size:inherit;color:inherit}.event.fold .ev-body>p{margin:0 0 18px}.event.fold .ev-body .lineup-h{margin:24px 0 6px}.event.fold .ev-body .lg{margin:14px 0 4px;font-size:13px;color:var(--stone)}.event.fold .terms p.lg{font-size:13px;color:var(--stone)}.event.fold .ev-body>p.btns{margin-top:22px}.terms:not([open]) summary::after{content:"＋"}
.post-fig{margin:30px 0 34px;text-align:center}.post-fig img{display:block;width:100%;max-width:460px;height:auto;aspect-ratio:1080/1350;margin:0 auto;border-radius:2px;background:#2a241d}
.post-fig figcaption{margin:10px auto 0;max-width:460px;font-size:12px;font-weight:400;color:var(--stone);letter-spacing:.04em;line-height:1.7}
.article{margin-top:32px}.post-h{font-family:var(--serif);font-size:22px;letter-spacing:.04em;margin:44px 0 16px}
.notes>div{grid-template-columns:7em minmax(0,1fr)}.closing{margin:28px 0 0;padding-left:14px;border-left:2px solid var(--whisky);font-size:14px;color:var(--stone)}
h1.page{font-family:var(--serif);font-size:clamp(30px,4.6vw,44px);letter-spacing:.04em;margin:10px 0 6px;line-height:1.35}
.todo{background:#FBE3E0;color:#8A1F17;border:1px dashed #C8483D;padding:0 6px;border-radius:2px;font-size:.92em;font-weight:400}
.foot{border-top:1px solid var(--line);padding:40px 0 56px;font-size:13px;font-weight:400;color:var(--stone)}
.flogo{display:flex;align-items:center;gap:14px;margin:0 0 22px}.flogo img{height:auto}.flogo img:first-child{width:44px}.flogo img:last-child{width:194px}
.warn{color:var(--ink);letter-spacing:.06em}.nap{line-height:1.9}.small{font-size:12px}
#agegate{position:fixed;inset:0;z-index:50;background:rgba(246,244,239,.97);display:flex;align-items:center;justify-content:center;padding:24px}
#agegate[hidden]{display:none}.ag-box{max-width:380px;text-align:center;border:1px solid var(--line);padding:36px 28px;background:var(--paper)}
.ag-mark{display:block;margin:0 auto 12px;width:64px;height:auto}.ag-word{display:block;margin:0 auto 18px;width:160px;height:auto}
#ag-yes{background:var(--ink);color:var(--paper);border:0;min-height:44px;padding:0 20px;font-size:15px;cursor:pointer;margin:8px;border-radius:2px}.ag-no{display:block;color:var(--stone);font-size:14px;margin-top:6px}
:focus-visible{outline:2px solid var(--whisky);outline-offset:2px}
@media (min-width:901px){.split>.sh{position:sticky;top:calc(var(--hdr) + 32px);align-self:start}}
@media (max-width:1180px){.badge{display:none}}
.ls{display:none}
@media (max-width:1024px){html{--hdr:86px}.langs{border-left:0;padding-left:0}.bar{gap:0 18px;min-height:0;padding-top:6px;padding-bottom:2px}.langs{order:2;margin-left:auto}
.nav{order:3;flex-basis:100%;justify-content:flex-start;gap:0 22px;overflow-x:auto;scrollbar-width:none;margin-right:calc(-1*max(5vw,18px));padding-right:max(5vw,18px)}.nav::-webkit-scrollbar{display:none}}
@media (max-width:900px){.hero-mark{width:84px}.mast{grid-template-columns:1fr;gap:28px;padding:40px 0 34px}.mast-r{align-items:flex-start;text-align:left}
.split{grid-template-columns:1fr;gap:22px}.grid3{grid-template-columns:repeat(2,minmax(0,1fr))}
.grid3 article:nth-child(3n){border-right:1px solid var(--line)}.grid3 article:nth-child(2n){border-right:0}.grid3 article:nth-last-child(-n+3){border-bottom:1px solid var(--line)}.grid3 article:nth-last-child(-n+2){border-bottom:0}}
@media (max-width:600px){.cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 14px}.cards .ct{font-size:15px}
.cards.scroll{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:14px;margin-right:calc(-1*max(5vw,18px));padding-right:max(5vw,18px);scrollbar-width:none}.cards.scroll::-webkit-scrollbar{display:none}
.cards.scroll li{flex:0 0 68%;scroll-snap-align:start}
.ev-body{padding:20px 18px 22px}.hero-mark{display:none}.nav{gap:0 18px}.nav a{padding:9px 0}html{--hdr:96px}.langs{gap:12px}.langs a{padding:9px 0;font-size:13px}.lf{display:none}.ls{display:inline}.brand{gap:9px}.brand .bm{height:28px}.brand .be{height:30px}.more-row{text-align:left}
.grid3{grid-template-columns:1fr}.grid3 article{border-right:0!important;border-bottom:1px solid var(--line)!important}.grid3 article:last-child{border-bottom:0!important}
.facts{grid-template-columns:1fr}.info>div{grid-template-columns:1fr;gap:2px}details p{padding-left:0}.plate svg{aspect-ratio:4/3}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#F6F4EF"/><path d="M32 8l5 19 19 5-19 5-5 19-5-19-19-5 19-5z" fill="#8C5A2B"/></svg>'

def build(out="site", base=None):
    global BASE, OG_IMG
    if base:
        BASE = base; OG_IMG = BASE + "assets/og.png"
    if os.path.exists(out):
        shutil.rmtree(out)
    def w(path, text):
        p = os.path.join(out, path); os.makedirs(os.path.dirname(p) or out, exist_ok=True)
        open(p, "w", encoding="utf-8").write(text)
    for l in LANGS:
        w(L[l]["path"] + "index.html", home(l))
    w("faq/index.html", faq_page())
    if any(e.get("past") for e in EVENTS):
        for l in LANGS:
            w(L[l]["path"] + "tastings/index.html", past_page(l))
    for l in LANGS:
        w(L[l]["path"] + "journal/index.html", journal_page(l))
        for p in POSTS:
            if l in p["text"]:
                w(L[l]["path"] + "journal/" + p["slug"] + "/index.html", post_page(p, l))
    w("journal/_template/index.html", article_template())
    w("404.html", page_404())
    sm = sitemap()
    w("sitemap.xml", sm)
    # github.io 的 sitemap.xml 常在 Search Console 卡在「無法擷取」，另出一份純文字版（一行一網址）
    w("sitemap.txt", "\n".join(re.findall(r"<loc>(.*?)</loc>", sm)) + "\n")
    w("robots.txt", robots())
    w("llms.txt", llms())
    w("assets/style.css", CSS.strip() + "\n")
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    bdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand")
    for fn in os.listdir(bdir):
        shutil.copy(os.path.join(bdir, fn), os.path.join(out, "assets", fn))
    w(".nojekyll", "")
    todos = sorted({k for k in FACTS for l in LANGS if not FACTS[k][l]})
    if not FB: todos.append("FB")
    if not THREADS: todos.append("THREADS")
    print("built", out, "| 未填：", todos)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        HIDE_TODO = False
        build("preview", "/")
    else:
        build()
        # 產生完自動跑 GEO 健檢；有錯誤就停下來（結束代碼 1），修好再推送
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import geo_check
        sys.exit(geo_check.print_report(geo_check.check("site"), "site"))
