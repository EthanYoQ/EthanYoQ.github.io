#!/usr/bin/env python3
"""Render the homepage in both languages from one template.

    python3 tools/build-home.py          # writes index.html (zh-CN) and en/index.html (en)
    python3 tools/build-home.py --check  # exit 1 if either file is out of date

Sources: tools/home.template (markup) and i18n.js (all copy, zh and en).
Never edit index.html or en/index.html directly; they are overwritten.
Facts in PRODUCTS below feed the structured data (JSON-LD). Keep them in line
with each product's README and latest GitHub release.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.orz.md"
TEMPLATE = ROOT / "tools" / "home.template"
OUTPUTS = {"zh": ROOT / "index.html", "en": ROOT / "en" / "index.html"}
PATHS = {"zh": "/", "en": "/en/"}
HTML_LANG = {"zh": "zh-CN", "en": "en"}
OG_LOCALE = {"zh": "zh_CN", "en": "en_US"}

PERSON_ID = SITE + "/#person"
PRODUCTS = [
    {
        "name": "Pagekin", "alt": ["书童", "书童 Pagekin", "AI Novel Writer", "AI 小说作家"],
        "url": {"zh": "/ai-novel-writer/", "en": "/en/ai-novel-writer/"},
        "repo": "https://github.com/EthanYoQ/Pagekin",
        "os": "Windows, macOS", "category": "DesktopApplication",
        "license": "https://www.gnu.org/licenses/gpl-3.0.html",
        "desc": {
            "zh": "免费开源的 AI 长篇小说写作桌面软件：人物与世界观、章节蓝图、草稿、审稿与逐段修订放在同一个项目里。模型自行配置，支持云端接口和本机 Ollama。",
            "en": "Free, open-source desktop software for writing long novels with AI. Characters, worldbuilding, chapter blueprints, drafts, review and paragraph-level revision live in one project. Connect a cloud model or a local Ollama model.",
        },
    },
    {
        "name": "InvoiceFlowAI", "alt": ["Invoice-Downloader", "发票一键整理"],
        "url": {"zh": "/invoice-downloader/", "en": "/invoice-downloader/"},
        "repo": "https://github.com/EthanYoQ/Invoice-Downloader",
        "os": "Windows, macOS", "category": "BusinessApplication",
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "desc": {
            "zh": "从 QQ 或 163 邮箱批量收集 PDF、OFD、XML 电子发票，用智谱 GLM 识别、去重、分类，并生成 Excel 报销汇总。",
            "en": "Collects PDF, OFD and XML e-invoices from a QQ or 163 mailbox, reads them with Zhipu GLM, removes duplicates, sorts them and builds an Excel expense summary.",
        },
    },
    {
        "name": "Whisper Input", "alt": ["轻语输入", "AI 语音输入法"],
        "url": {"zh": "/whisper-input/", "en": "/whisper-input/"},
        "repo": "https://github.com/EthanYoQ/whisper-input",
        "os": "Windows", "category": "UtilitiesApplication",
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "desc": {
            "zh": "Windows 中文 AI 语音输入：按全局快捷键说话，经你配置的云端语音识别和大模型整理成文字，插入当前光标。",
            "en": "Chinese AI voice input for Windows: press a global shortcut, speak, and the cloud speech-recognition and language models you configure turn it into clean text at your cursor.",
        },
    },
    {
        "name": "小红书图文工作台", "alt": ["Xiaohongshu Workbench", "agent-xiaohongshu-workbench", "AI 小红书工作台"],
        "url": {"zh": "/xiaohongshu-workbench/", "en": "/xiaohongshu-workbench/"},
        "repo": "https://github.com/EthanYoQ/agent-xiaohongshu-workbench",
        "os": "Windows, macOS", "category": "BusinessApplication",
        "license": "https://opensource.org/license/mit",
        "desc": {
            "zh": "小红书图文内容的 Agent 工作流：账号定位、热点研究、原创文稿、配图、完整预览，最后由人确认发布。推理由本机 Codex Agent 完成。",
            "en": "An agent workflow for Xiaohongshu image posts: account positioning, trend research, original copy, images and a full preview, with a person confirming before publishing. Reasoning runs through the local Codex agent.",
        },
    },
]


def load_copy():
    text = (ROOT / "i18n.js").read_text(encoding="utf-8")
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def esc(value, quote=False):
    return html.escape(value, quote=quote)


def faq_pairs(d):
    pairs = []
    n = 1
    while f"faqQ{n}" in d:
        parts = [d[k] for k in sorted(d) if re.fullmatch(fr"faqA{n}(_\d+)?", k)]
        pairs.append((d[f"faqQ{n}"], " ".join(parts)))
        n += 1
    return pairs


def head(lang, d):
    url = SITE + PATHS[lang]
    title, desc = esc(d["pageTitle"]), esc(d["pageDescription"], True)
    alts = "\n".join(
        f'  <link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE}{PATHS[l]}">' for l in PATHS
    ) + f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}/">'
    return f"""  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <meta name="author" content="Ethan (EthanYoQ)">
  <meta name="theme-color" content="#1b5be0">
  <link rel="canonical" href="{url}">
{alts}
  <meta property="og:type" content="profile">
  <meta property="og:site_name" content="EthanYoQ">
  <meta property="og:locale" content="{OG_LOCALE[lang]}">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{esc(d['pageTitle'], True)}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{SITE}/assets/brand/ethan.png">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{esc(d['pageTitle'], True)}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{SITE}/assets/brand/ethan.png">
"""


def jsonld(lang, d):
    url = SITE + PATHS[lang]
    apps = []
    for i, p in enumerate(PRODUCTS, 1):
        apps.append({
            "@type": "ListItem", "position": i,
            "item": {
                "@type": "SoftwareApplication",
                "name": p["name"], "alternateName": p["alt"],
                "url": SITE + p["url"][lang],
                "description": p["desc"][lang],
                "applicationCategory": p["category"],
                "operatingSystem": p["os"],
                "license": p["license"],
                "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "downloadUrl": p["repo"] + "/releases/latest",
                "sameAs": p["repo"],
                "author": {"@id": PERSON_ID},
            },
        })
    graph = [
        {
            "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
            "name": "EthanYoQ", "alternateName": ["orz.md", "Ethan AI Lab"],
            "inLanguage": ["zh-CN", "en"], "publisher": {"@id": PERSON_ID},
        },
        {
            "@type": "ProfilePage", "@id": url + "#page", "url": url,
            "name": d["pageTitle"], "description": d["pageDescription"],
            "inLanguage": HTML_LANG[lang], "isPartOf": {"@id": SITE + "/#website"},
            "mainEntity": {"@id": PERSON_ID},
        },
        {
            "@type": "Person", "@id": PERSON_ID, "name": "Ethan", "alternateName": "EthanYoQ",
            "url": SITE + "/", "image": SITE + "/assets/brand/ethan.png",
            "jobTitle": "独立开发者" if lang == "zh" else "Independent developer",
            "sameAs": ["https://github.com/EthanYoQ"],
        },
        {"@type": "ItemList", "name": "EthanYoQ projects", "itemListElement": apps},
        {
            "@type": "FAQPage", "@id": url + "#faq", "inLanguage": HTML_LANG[lang],
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq_pairs(d)
            ],
        },
    ]
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    body = body.replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{body}\n  </script>\n'


def lang_switch(lang, d):
    links = []
    for l, label in (("zh", "中文"), ("en", "EN")):
        current = ' aria-current="page"' if l == lang else ""
        links.append(f'<a href="{PATHS[l]}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}"{current}>{label}</a>')
    return f'<div class="language-switch" aria-label="{esc(d["languageLabel"], True)}">{"".join(links)}</div>'


def render(lang, copy):
    d = copy[lang]
    s = TEMPLATE.read_text(encoding="utf-8")
    s = s[s.index("<!doctype html>"):]
    s = s.replace("<!--BUILD:LANG-->", HTML_LANG[lang])
    s = s.replace("<!--BUILD:HEAD-->\n", head(lang, d))
    s = s.replace("<!--BUILD:JSONLD-->\n", jsonld(lang, d))
    s = s.replace("<!--BUILD:LANGSWITCH-->", lang_switch(lang, d))

    def text(m):
        opening, _tag, is_html, key, _inner, closing = m.groups()
        if key not in d:
            raise SystemExit(f"missing {lang} copy for {key}")
        return opening + (d[key] if is_html else esc(d[key])) + closing

    s = re.sub(r'(<(\w+)\b[^>]*?\bdata-i18n(-html)?="([^"]+)"[^>]*>)(.*?)(</\2>)', text, s, flags=re.S)

    def attr(m, name, key):
        tag = m.group(0)
        value = esc(d[key], True)
        if re.search(fr'\b{name}="', tag):
            return re.sub(fr'\b{name}="[^"]*"', f'{name}="{value}"', tag, count=1)
        return tag[:-1] + f' {name}="{value}">'

    s = re.sub(r'<[^>]*\bdata-i18n-aria="([^"]+)"[^>]*>', lambda m: attr(m, "aria-label", m.group(1)), s)
    s = re.sub(r'<[^>]*\bdata-i18n-alt="([^"]+)"[^>]*>', lambda m: attr(m, "alt", m.group(1)), s)

    other = "en" if lang == "zh" else "zh"
    # Drop media written for the other language instead of hiding it with CSS.
    s = re.sub(fr'\s*<(figure|p)\b[^>]*data-media-language="{other}"[^>]*>.*?</\1>', "", s, flags=re.S)

    def contact(m):
        tag = re.sub(r"\s+hidden(?=[\s>])", "", m.group(0))
        return tag if m.group(1) == lang else tag[:-1] + " hidden>"

    s = re.sub(r'<[^>]*\bdata-contact="(\w+)"[^>]*>', contact, s)
    product = "/en/ai-novel-writer/" if lang == "en" else "/ai-novel-writer/"
    s = re.sub(r'(<a\b[^>]*\bhref=")[^"]*("[^>]*\bdata-pagekin-product)', fr"\g<1>{product}\2", s)
    s = re.sub(r'(<a\b[^>]*\bhref=")[^"]*("[^>]*\bdata-pagekin-guide)', fr"\g<1>{product}#demo\2", s)
    if lang == "en":
        s = re.sub(r'\s*<a\b[^>]*class="[^"]*pagekin-english-link[^"]*"[^>]*>.*?</a>', "", s, flags=re.S)
    return s


def main():
    copy = load_copy()
    stale = []
    for lang, out in OUTPUTS.items():
        rendered = render(lang, copy)
        if "--check" in sys.argv:
            if not out.exists() or out.read_text(encoding="utf-8") != rendered:
                stale.append(str(out.relative_to(ROOT)))
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(rendered, encoding="utf-8")
            print("wrote", out.relative_to(ROOT))
    if stale:
        print("out of date:", ", ".join(stale), "- run python3 tools/build-home.py")
        sys.exit(1)


if __name__ == "__main__":
    main()
