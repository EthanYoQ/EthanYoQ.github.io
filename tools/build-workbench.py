#!/usr/bin/env python3
"""Rebuild the Pagekin author workbench pages (zh-CN and en) around their exercises.

    python3 tools/build-workbench.py          # rewrite the 22 workbench pages
    python3 tools/build-workbench.py --check  # exit 1 if a page is out of date

Each exercise page keeps its interactive part (the form, the result box and the
"read the example" section) between <!--tool--> and <!--/tool--> markers. Edit
that part directly in the page. Everything else (head, navigation, the guidance
sections, related links) comes from PAGES below; edit it here and rerun.

Claims in "pagekin" must match the desktop app. The heading rules match
electron/controllers/import-controller.ts in Pagekin 1.5.3–1.5.5, and
workbench.js uses the same pattern.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.orz.md"
UPDATED = "2026-12-11"
BASE = {"zh": "/ai-novel-writer/workbench/", "en": "/en/ai-novel-writer/workbench/"}
PRODUCT = {"zh": "/ai-novel-writer/", "en": "/en/ai-novel-writer/"}
LANG = {"zh": "zh-CN", "en": "en"}

UI = {
    "zh": {
        "home": "书童 Pagekin", "workbench": "作者练习室", "switch": "English", "crumbs": "当前位置",
        "when": "什么时候用", "rules": "检查规则与局限", "pagekin": "在书童桌面版里",
        "related": "接着做", "index": "全部练习", "offline": "到 GitHub 取本练习的离线版和示例",
        "desktop": "下载书童 Pagekin 桌面版（Windows / macOS，免费开源）",
        "privacy": "练习只在当前浏览器页里运行，不调用模型，也不上传文字。",
        "updated": "更新于 2026 年 12 月 11 日 · 作者 Ethan（EthanYoQ）",
        "free": "免费，在浏览器中运行",
    },
    "en": {
        "home": "Pagekin", "workbench": "Author workbench", "switch": "中文", "crumbs": "You are here",
        "when": "When to use it", "rules": "What the check does and does not do", "pagekin": "In the Pagekin desktop app",
        "related": "Next steps", "index": "All exercises", "offline": "Get this offline exercise and its worked example on GitHub",
        "desktop": "Download Pagekin for Windows or macOS (free and open source)",
        "privacy": "The exercise runs in this browser tab. It calls no model and uploads no text.",
        "updated": "Updated December 11, 2026 · by Ethan (EthanYoQ)",
        "free": "Free, runs in your browser",
    },
}

# Order follows the writing workflow: prepare → plan → continuity → revise → export.
ORDER = ["heading-audit", "number-headings", "scene-blueprint", "custody-ledger", "character-knowledge",
         "timeline-order", "thread-payoffs", "revision-comparison", "revision-brief", "export-order"]

STAGES = {
    "zh": [("准备旧稿", ["heading-audit", "number-headings"]), ("规划场景", ["scene-blueprint"]),
           ("检查连续性", ["custody-ledger", "character-knowledge", "timeline-order", "thread-payoffs"]),
           ("修稿", ["revision-comparison", "revision-brief"]), ("导出", ["export-order"])],
    "en": [("Prepare a manuscript", ["heading-audit", "number-headings"]), ("Plan scenes", ["scene-blueprint"]),
           ("Check continuity", ["custody-ledger", "character-knowledge", "timeline-order", "thread-payoffs"]),
           ("Revise", ["revision-comparison", "revision-brief"]), ("Export", ["export-order"])],
}

CONTINUITY_ZH = ('书童会根据已定稿的章节建立<strong>人物时间线</strong>。写后面的章节前，点“<strong>检查后续蓝图</strong>”，'
                 '它会用你配置的模型对照时间线，找出与已写内容冲突的蓝图安排；建议需要作者确认，蓝图不会被自动修改。'
                 '<a href="/ai-novel-writer/#long-form-continuity">看《灰灯客栈》连续性检查实录</a>。')
CONTINUITY_EN = ('Pagekin builds a <strong>character timeline</strong> from finalized chapters. Before drafting later chapters, '
                 'choose <strong>Check later blueprints</strong>: your configured model compares the upcoming blueprints with the '
                 'timeline and lists conflicts. Nothing changes until you accept a suggestion. '
                 '<a href="/en/ai-novel-writer/chapter-continuity/">Follow the chapter continuity tutorial</a>.')

PAGES = {
    "heading-audit": {
        "zh": {
            "desc": "把 Word 稿另存为 TXT 后，粘贴进来，列出书童导入时会当作章标题的行和行号。只有标题、没有“第N章”的行不会分章。",
            "lead": "Word 用标题样式显示章名，另存为纯文本后样式就没了。把准备导入的 TXT 粘贴进来，这里按书童的导入规则列出会被当作章标题的行和行号。",
            "when": "准备把 Word 写的旧稿导入书童时用。Word 用标题样式显示章名，但另存为纯文本后样式会消失，只剩文字。导入前先确认哪些行还能被认成新的一章，免得几十章被合成一章。",
            "rules": [
                "去掉行首行尾空格后，以“第…章”（如“第1章”“第十二章”）、英文 Chapter 加阿拉伯数字，或者 #、##、### 加这两种写法开头的行，算作章标题。这与书童 1.5.3–1.5.5 导入 TXT 和 Markdown 时的规则相同。",
                "“第一节”“第一回”、只有章名的行（如“渡口收据”）不算章标题。",
                "只列出标题和行号，不检查章号是否连续。第一个章标题之前的文字（书名页、目录）导入时会多出一章，需要自己删掉。",
            ],
            "pagekin": "在练习用的书里打开导入窗口，选“我的原稿”，再选择 TXT。预览会列出识别到的每一章和字数，确认前不会保存任何内容。",
            "related": [("../number-headings/", "给只有章名的旧稿批量加编号"), ("/en/ai-novel-writer/word-chapter-breaks/", "Word 分章导入说明与两份示例稿（英文）")],
        },
        "en": {
            "desc": "Paste the TXT you saved from Word to list the lines Pagekin will treat as chapter headings, with line numbers. Title-only lines do not start a new chapter.",
            "lead": "Word shows a chapter title with a heading style, but the style is gone once you save as plain text. Paste the TXT you plan to import to list the lines Pagekin's import rules treat as chapter headings, with their line numbers.",
            "when": "Use it before importing a Word manuscript into Pagekin. Word shows chapter titles with heading styles, but a plain-text copy keeps only the words. Check which lines still start a chapter, so dozens of chapters do not collapse into one.",
            "rules": [
                "After trimming spaces, a line counts as a heading if it starts with Chapter and a number in digits, with 第…章, or with a #, ## or ### Markdown heading holding either. These are the rules Pagekin 1.5.3–1.5.5 uses to split imported TXT and Markdown files.",
                "Chapter One, Chapter IV, Part 2 and lines holding only a title (such as The Ferry Receipt) are not headings.",
                "It lists headings and line numbers only. It does not check that the numbers run in order. Text before the first heading, such as a title page or contents list, imports as an extra chapter, so delete it first.",
            ],
            "pagekin": "In a practice book, open the import dialog, choose My manuscript and select the TXT. The preview lists every chapter it found with its word count, and nothing is saved until you confirm.",
            "related": [("../number-headings/", "Number title-only chapter headings"), ("/en/ai-novel-writer/word-chapter-breaks/", "Keep Word chapter breaks: rules and two example manuscripts")],
        },
    },
    "number-headings": {
        "zh": {
            "when": "旧稿的章名只有标题、没有“第N章”时用。书童导入时只按编号标题分章，手动给几十个章名加编号容易漏掉或改到正文。",
            "rules": [
                "只改以“## ”（两个井号加空格）开头的行，按出现顺序改成“第1章 标题”“第2章 标题”。",
                "其他行原样保留，包括空行、对话和场景分隔线。",
                "只给章名加 ##，不要给场景小标题加，否则它们也会变成独立的章。",
            ],
            "pagekin": "输出的标题格式正是书童导入预览能识别的写法。另存为 UTF-8 编码的 TXT，再在导入窗口里核对章数和顺序。",
            "related": [("../heading-audit/", "导入前检查哪些章标题还在"), ("../../chapter-file-assembler/", "把多个章节文件合并成一份带章号的稿件")],
        },
        "en": {
            "when": "Use it when your chapter headings are titles without numbers. Pagekin splits an imported manuscript only at numbered headings, and numbering dozens of titles by hand risks skipping one or editing the prose.",
            "rules": [
                "Only lines that start with “## ” (two hash marks and a space) change. They become Chapter 1: title, Chapter 2: title and so on, in the order they appear.",
                "Every other line stays exactly as it was, including blank lines, dialogue and scene breaks.",
                "Add ## to chapter titles only. A scene subheading marked with ## would become a chapter of its own.",
            ],
            "pagekin": "The output uses the heading format Pagekin's import preview recognises. Save it as a UTF-8 TXT file and check the chapter count and order in the import dialog.",
            "related": [("../heading-audit/", "Check which headings survived a Word export"), ("../../chapter-file-assembler/", "Combine chapter files into one numbered manuscript")],
        },
    },
    "scene-blueprint": {
        "zh": {
            "when": "章纲只写了“这一章要到哪里”，却不知道中间怎么写的时候用。给视角人物一个目标、一个阻碍、一个选择和一个会带进下一场的变化，草稿就有了推进力。",
            "rules": [
                "每行四栏：目标 | 阻碍 | 决定 | 结果变化，用 | 分隔。任何一栏空着，整张表都不会生成。",
                "每一行生成一张场景卡，可以下载成 TXT。",
                "不判断场景之间是否衔接。把上一张卡的“结果变化”和下一张卡的“目标”放在一起读，接不上就先改衔接。",
            ],
            "pagekin": '书童为每一章保存一份章节蓝图，生成草稿时以蓝图为依据。<a href="../../chapter-blueprint/">看章节大纲模板和首章蓝图实例</a>。',
            "related": [("../../chapter-blueprint/", "章节大纲模板与首章蓝图实例"), ("../thread-payoffs/", "为伏笔建一张埋设与回收表")],
        },
        "en": {
            "when": "Use it when a chapter outline says where the story should end up but not how to get there. Give the viewpoint character a goal, an obstacle, a choice and a change that carries into the next scene, and the draft has something to push against.",
            "rules": [
                "Each line needs four columns separated by |: goal | obstacle | decision | consequence. If any column is empty, no cards are made.",
                "Each line becomes a scene card that you can download as TXT.",
                "It does not judge whether scenes connect. Read each card's consequence beside the next card's goal; if they do not connect, fix the transition first.",
            ],
            "pagekin": 'Pagekin keeps a blueprint for every chapter and drafts from it. <a href="/en/ai-novel-writer/watch/grayglass/">Watch a chapter blueprint in the 50-second Grayglass demo</a>.',
            "related": [("/en/ai-novel-writer/watch/grayglass/", "Grayglass demo: from a story idea to chapter two"), ("../thread-payoffs/", "Match planted clues with their payoffs")],
        },
    },
    "custody-ledger": {
        "zh": {
            "when": "钥匙、信件、凶器这类道具在多章之间传递时用。修改前面的章节后，后面常会出现一个“不该在他手里”的物品。",
            "rules": [
                "每行一次交接：场景 | 道具 | 交出人 | 接收人。",
                "工具记住每件道具最后一个有依据的持有人。如果下一次交出的人不是他，就标出“核对交接”，并继续以原持有人为准。",
                "人名和道具名必须完全一致，“铜钥匙”和“钥匙”会被当成两件东西。道具第一次出现时不做检查。",
            ],
            "pagekin": CONTINUITY_ZH,
            "related": [("../character-knowledge/", "核对角色是不是提前知道了秘密"), ("../timeline-order/", "检查场景时间是否倒退")],
        },
        "en": {
            "when": "Use it when a key, letter or weapon passes between characters across chapters. After you revise an early chapter, a later scene often hands over an object the character should no longer hold.",
            "rules": [
                "One handoff per line: scene | item | giver | receiver.",
                "The ledger remembers each item's last supported holder. If the next giver is someone else, it flags the handoff and keeps the earlier holder.",
                "Names must match exactly: brass key and key count as two items. An item's first appearance is accepted as written.",
            ],
            "pagekin": CONTINUITY_EN,
            "related": [("../character-knowledge/", "Check whether a character can know a fact yet"), ("../timeline-order/", "Check a timeline for backwards jumps")],
        },
    },
    "character-knowledge": {
        "zh": {
            "when": "写悬疑、群像或多视角小说时用。一件事在故事里是真的，不代表这个视角人物已经知道；人物提前用上还没得知的信息，读者会觉得不对劲。",
            "rules": [
                "每行一条：场景 | 人物 | 得知 或 使用 | 信息。第三栏只能填“得知”或“使用”。",
                "人物在“得知”之前就“使用”某条信息时，标出“缺少得知途径”。",
                "按人物分别记录：甲得知不代表乙也知道。信息名称必须写得完全一致。",
            ],
            "pagekin": CONTINUITY_ZH,
            "related": [("../custody-ledger/", "查出跨章道具交接中缺失的一步"), ("../thread-payoffs/", "为伏笔建一张埋设与回收表")],
        },
        "en": {
            "when": "Use it for mysteries and multi-viewpoint novels. A fact can be true in the story and still be unknown to a viewpoint character, and readers notice when someone acts on information they have not learned yet.",
            "rules": [
                "One event per line: scene | person | learn or use | fact. Column three must be learn or use.",
                "When a person uses a fact before a line where they learn it, the result reports a missing source.",
                "Knowledge is tracked per person: one character learning a fact does not cover another. Write each fact label exactly the same way.",
            ],
            "pagekin": CONTINUITY_EN,
            "related": [("../custody-ledger/", "Find a missing object handoff"), ("../thread-payoffs/", "Match planted clues with their payoffs")],
        },
    },
    "timeline-order": {
        "zh": {
            "when": "多条线索交替推进、或者插入回忆的长篇里用。读者按章节顺序阅读，故事时间却可能悄悄倒退，而作者自己很难察觉。",
            "rules": [
                "每行一场：YYYY-MM-DD HH:MM | 地点 | 动作。时间格式不对或日期不存在（如 2 月 30 日）会直接提示。",
                "按你输入的阅读顺序，比较每一场和紧挨着的上一场；时间更早就标出“早于上一场”。",
                "所有时间应使用同一个故事时区。有意的倒叙也会被标出，保留即可，但要给读者明确的提示。",
            ],
            "pagekin": CONTINUITY_ZH,
            "related": [("../custody-ledger/", "查出跨章道具交接中缺失的一步"), ("../character-knowledge/", "核对角色是不是提前知道了秘密")],
        },
        "en": {
            "when": "Use it in novels with interleaved plotlines or flashbacks. Readers move through chapters in order, but story time can slip backwards without the author noticing.",
            "rules": [
                "One scene per line: YYYY-MM-DD HH:MM | location | action. A malformed time or an impossible date (such as February 30) is reported.",
                "Scenes are kept in the reading order you enter. Each one is compared with the scene just before it, and an earlier time is flagged.",
                "Use one fictional time zone throughout. Deliberate flashbacks are flagged too; keep them, but give the reader a clear cue.",
            ],
            "pagekin": CONTINUITY_EN,
            "related": [("../custody-ledger/", "Find a missing object handoff"), ("../character-knowledge/", "Check whether a character can know a fact yet")],
        },
    },
    "thread-payoffs": {
        "zh": {
            "when": "伏笔越埋越多的时候用。连载写到后面，容易忘了哪些线索还没回收，或者让一个从没交代过的线索突然收尾。",
            "rules": [
                "每行一条：场景 | 埋设 或 回收 | 线索名。",
                "标出三种情况：同一线索重复埋设、回收的线索此前没有记录、写到最后仍未回收的线索。",
                "线索名必须写得完全一致。未回收不一定是错误，是否保留由作者决定。",
            ],
            "pagekin": "书童的“<strong>剧情与伏笔</strong>”页可以新建和编辑线索，也会列出 AI 建议的伏笔。在作品设定里可以设置“伏笔沉寂提醒”的章数，线索超过这个章数没有推进时会提醒你。",
            "related": [("../character-knowledge/", "核对角色是不是提前知道了秘密"), ("../scene-blueprint/", "把章节目标拆成场景蓝图")],
        },
        "en": {
            "when": "Use it once clues start to pile up. In a long or serialized novel it is easy to forget which setups are still open, or to pay off a clue that was never planted.",
            "rules": [
                "One line per event: scene | plant or resolve | clue.",
                "It reports three things: a clue planted twice, a payoff with no recorded setup, and setups still open at the end.",
                "Clue names must match exactly. An open thread is a writing decision, not automatically an error.",
            ],
            "pagekin": "Pagekin's <strong>Plot &amp; threads</strong> page lets you create and edit threads and lists threads suggested by the AI. In the book setup you can set a <strong>Dormant thread reminder</strong> in chapters, so you are reminded when a thread has not moved for that many chapters.",
            "related": [("../character-knowledge/", "Check whether a character can know a fact yet"), ("../scene-blueprint/", "Turn a scene goal into a chapter blueprint")],
        },
    },
    "revision-comparison": {
        "zh": {
            "when": "拿到 AI 或编辑的修改稿后用。修改稿往往不止改了你要求的那一处，逐段对照才能看出哪些段落被顺手改掉了。",
            "rules": [
                "段落之间空一行。上面填原稿，下面填修改稿。",
                "按顺序配对没有变化的段落，只显示删除（−）和新增（+）的段落；中间插入一段，不会让后面所有段落都显示为改过。",
                "段落里只要改了一个字，就会显示为删除一段、新增一段，需要自己读出差别。一次只对照一个场景。",
            ],
            "pagekin": '书童的整章修订会按你的指示和选中的审稿意见生成修改稿，并逐段显示差异，由作者决定采用哪些段落。<a href="../../demo/">看审稿与改稿实录</a>。',
            "related": [("../revision-brief/", "把审稿意见整理成修稿单"), ("../export-order/", "检查导出阅读本的章节顺序")],
        },
        "en": {
            "when": "Use it when an AI or an editor returns a revised scene. Revisions often change more than you asked for, and a paragraph-level comparison shows which passages were rewritten along the way.",
            "rules": [
                "Separate paragraphs with a blank line. Put the original in the first box and the revision in the second.",
                "Unchanged paragraphs are matched in order, and only removed (−) and added (+) paragraphs are shown, so one inserted paragraph does not mark every later one as changed.",
                "A paragraph with a single changed word appears as one removal and one addition, so read the pair to see the difference. Compare one scene at a time.",
            ],
            "pagekin": 'Pagekin revises a whole chapter to your instructions and the review notes you select, then shows the result paragraph by paragraph for you to accept. <a href="/en/ai-novel-writer/chapter-continuity/">See it in the chapter continuity tutorial</a>.',
            "related": [("../revision-brief/", "Turn review notes into a revision brief"), ("../export-order/", "Verify chapter order in an exported copy")],
        },
    },
    "revision-brief": {
        "zh": {
            "when": "审稿意见很多、不想一次全部交给 AI 改的时候用。把意见分成这次要改的、先放一放的、还要核实的三类，每条附上理由，修稿就不会跑偏。",
            "rules": [
                "每行一条：采用、暂缓 或 待核实 | 修改内容 | 依据或理由。第一栏只能填这三个词。",
                "按三类分组输出，可以下载成 TXT，作为本轮修稿的说明。",
                "不判断意见对不对，也不会把内容发给任何模型。",
            ],
            "pagekin": '书童审稿后，可以逐条选择要采用的审稿意见，再加上自己的修改要求修订整章。<a href="../../demo/">看选审稿意见、逐段合并的实录</a>。',
            "related": [("../revision-comparison/", "逐段对比修稿前后"), ("../scene-blueprint/", "把章节目标拆成场景蓝图")],
        },
        "en": {
            "modified": "2026-12-21",
            "updated": "Updated December 21, 2026 · by Ethan (EthanYoQ)",
            "when": "A selective revision brief tells an editor which changes to make in this draft, which to leave for later and which need evidence. For example, if chapter one ends with Mara holding the key, your brief for chapter two could read: “Correct the scene so Mara still holds the key. Keep the repeated word ‘shook’ for rhythm. Check the chapter outline before marking the scene goal complete.”",
            "rules": [
                "One note per line: apply, defer or verify | proposed edit | evidence or reason. Column one must be one of those three words.",
                "The output groups the notes by decision and can be downloaded as TXT to use as this pass's instructions.",
                "It does not judge the notes and sends nothing to a model.",
            ],
            "pagekin": 'In Pagekin, select only the notes you put in the apply group. Add any details the rewrite must preserve, then compare the draft with the original. To practice with a local model, <a href="https://github.com/EthanYoQ/Pagekin/blob/master/docs/examples/author-field-kit/local-dialogue/README.md">try the B17 dialogue exercise</a> and check who holds the ticket at each point. <a href="/en/ai-novel-writer/chapter-continuity/">See this in the chapter continuity tutorial</a>.',
            "related": [("../revision-comparison/", "Compare two scene drafts paragraph by paragraph"), ("../scene-blueprint/", "Turn a scene goal into a chapter blueprint")],
        },
    },
    "export-order": {
        "zh": {
            "when": "把书稿导出给试读者或排版之前用。导出文件里缺一章、重复一章或顺序错乱，读者往往比作者先发现。",
            "rules": [
                "上面填预期的章名，下面粘贴阅读器显示的目录，每行一个。",
                "标出缺少的章、重复出现的章（附位置）、位置不对的章，以及目录里多出来的条目。",
                "章名必须和阅读器显示的完全一致。只比较目录，不检查正文；标题一致后，仍要在阅读器里抽查分段。",
            ],
            "pagekin": "书童可以把作品导出为合并 Markdown、分章 Markdown 或纯文本 TXT。导出后在阅读器里打开，把目录粘贴到上面的第二个框里核对。",
            "related": [("../revision-comparison/", "逐段对比修稿前后"), ("../../beta-reader-packet/", "制作不剧透的小说试读包")],
        },
        "en": {
            "when": "Use it before sending a manuscript to beta readers or a typesetter. A missing, repeated or misplaced chapter in an export is often spotted by readers before the author.",
            "rules": [
                "Enter the intended chapter titles in the first box and paste the contents list shown by your reader in the second, one title per line.",
                "It reports missing chapters, repeated chapters with their positions, chapters in the wrong place, and extra entries.",
                "Titles must match the reader's spelling exactly. Only the contents list is compared; once it matches, still spot-check paragraph breaks in the reader.",
            ],
            "pagekin": "Pagekin exports a book as merged Markdown, one Markdown file per chapter, or plain text. Open the export in a reader and paste its contents list into the second box above.",
            "related": [("../revision-comparison/", "Compare two scene drafts paragraph by paragraph"), ("../../beta-reader-packet/", "Create a spoiler-free beta reader packet")],
        },
    },
}

INDEX = {
    "zh": {
        "title": "长篇小说作者练习室：10 个免费的分章、连续性与修稿检查 | Pagekin",
        "h1": "长篇小说作者练习室",
        "desc": "10 个在浏览器里完成的小练习：导入前检查章标题、规划场景、核对道具交接、人物知情、时间线和伏笔，对照修稿并检查导出目录。不调用模型，不上传文字。",
        "lead": "这些练习把长篇写作里最容易出错的检查拆成小表格：导入旧稿前的章标题、场景规划、道具和信息在人物之间的流动、时间顺序、伏笔回收、修稿差异和导出目录。每个练习都附示例，可以下载结果，也可以到 GitHub 取离线版。",
        "more": "相关说明",
    },
    "en": {
        "title": "Author workbench: 10 free checks for chapters, continuity and revisions | Pagekin",
        "h1": "Author workbench for long-form fiction",
        "desc": "Ten browser exercises for novelists: check chapter headings before import, plan scenes, track objects, character knowledge, timelines and clues, compare revisions and verify an export. No model calls, no uploads.",
        "lead": "These exercises turn the checks that most often go wrong in a long novel into small tables: chapter headings before an import, scene planning, how objects and information move between characters, story time, clue payoffs, revision differences and the exported contents list. Each comes with a worked example, a downloadable result and an offline copy on GitHub.",
        "more": "Related guides",
    },
}
INDEX_MORE = {
    "zh": [("../chapter-file-assembler/", "把多个 TXT 或 Markdown 章节合并成带章号的小说稿"),
           ("../private-draft-models/", "导入私密小说前，检查哪些 AI 设置会发送稿件"),
           ("../beta-reader-packet/", "制作不剧透的小说试读包，另存作者底稿")],
    "en": [("../word-chapter-breaks/", "Keep Word chapter breaks when importing a novel"),
           ("../chapter-file-assembler/", "Combine chapter files into one numbered novel manuscript"),
           ("../private-draft-models/", "Check where an AI writing workflow sends your draft"),
           ("../beta-reader-packet/", "Create a spoiler-free beta reader packet for a novel")],
}


def esc(value):
    return html.escape(value, quote=True)


def page_path(lang, key=None):
    return BASE[lang] + (key + "/" if key else "")


def file_for(lang, key=None):
    return ROOT / page_path(lang, key).strip("/") / "index.html"


def head(lang, key, title, desc, ld):
    url = SITE + page_path(lang, key)
    other = "en" if lang == "zh" else "zh"
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        f'<!doctype html><html lang="{LANG[lang]}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{esc(title)}</title><meta name=\"description\" content=\"{esc(desc)}\">"
        f'<meta name="robots" content="index, follow, max-snippet:-1">'
        f'<link rel="canonical" href="{url}">'
        f'<link rel="alternate" hreflang="{LANG[lang]}" href="{url}">'
        f'<link rel="alternate" hreflang="{LANG[other]}" href="{SITE + page_path(other, key)}">'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="Pagekin">'
        f'<meta property="og:locale" content="{"zh_CN" if lang == "zh" else "en_US"}">'
        f'<meta property="og:url" content="{url}"><meta property="og:title" content="{esc(title)}">'
        f'<meta property="og:description" content="{esc(desc)}">'
        f'<meta property="og:image" content="{SITE}/assets/icons/pagekin-icon-256.png">'
        f'<link rel="icon" href="/assets/icons/pagekin-icon-256.png" type="image/png">'
        f'<link rel="stylesheet" href="/ai-novel-writer/workbench/workbench.css?v=20261211">'
        f'<script type="application/ld+json">{ld_json}</script>'
        f"</head>"
    )


def breadcrumbs(lang, key, name):
    items = [(UI[lang]["home"], PRODUCT[lang]), (UI[lang]["workbench"], page_path(lang))]
    if key:
        items.append((name, page_path(lang, key)))
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items, 1)]}


def nav(lang, key):
    other = "en" if lang == "zh" else "zh"
    crumbs = f'<a href="{PRODUCT[lang]}">{UI[lang]["home"]}</a> › <a href="{page_path(lang)}">{UI[lang]["workbench"]}</a>'
    switch = f'<a href="{page_path(other, key)}" hreflang="{LANG[other]}" lang="{LANG[other]}">{UI[lang]["switch"]}</a>'
    return f'<nav aria-label="{UI[lang]["crumbs"]}"><span>{crumbs}</span>{switch}</nav>'


def title_of(lang, key):
    """Read the exercise title from the current page so it stays as written."""
    text = file_for(lang, key).read_text(encoding="utf-8")
    return html.unescape(re.search(r"<h1>(.*?)</h1>", text).group(1))


def tool_block(lang, key):
    text = file_for(lang, key).read_text(encoding="utf-8")
    marked = re.search(r"<!--tool-->(.*?)<!--/tool-->", text, re.S)
    if marked:
        return marked.group(1)
    first = text.index("<section>")
    last = text.rindex("</section>") + len("</section>")
    return text[first:last]


def old_desc(lang, key):
    text = file_for(lang, key).read_text(encoding="utf-8")
    return html.unescape(re.search(r'<meta name="description" content="([^"]*)"', text).group(1))


def render_page(lang, key):
    c = PAGES[key][lang]
    ui = UI[lang]
    name = title_of(lang, key)
    desc = c.get("desc") or old_desc(lang, key)
    i = ORDER.index(key)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": name, "url": SITE + page_path(lang, key), "description": desc,
         "inLanguage": LANG[lang], "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "dateModified": c.get("modified", UPDATED),
         "author": {"@type": "Person", "name": "Ethan", "alternateName": "EthanYoQ", "url": SITE + "/"},
         "isPartOf": {"@type": "CollectionPage", "name": ui["workbench"], "url": SITE + page_path(lang)}},
        breadcrumbs(lang, key, name)]}
    rules = "".join(f"<li>{esc(r)}</li>" for r in c["rules"])
    related = list(c["related"])
    if i + 1 < len(ORDER):
        nxt = ORDER[i + 1]
        related.append((f"../{nxt}/", title_of(lang, nxt)))
    seen = {}
    for u, t in related:
        seen.setdefault(u, t)
    related_html = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in seen.items())
    related_html += f'<li><a href="{page_path(lang)}">{ui["index"]}</a></li>'
    lead = c.get("lead") or html.unescape(re.search(r"</h1><p>(.*?)</p>", file_for(lang, key).read_text(encoding="utf-8"), re.S).group(1))
    return (
        head(lang, key, f"{name} | Pagekin", desc, ld)
        + f"<body>{nav(lang, key)}<main><h1>{esc(name)}</h1><p>{esc(lead)}</p>"
        + f'<p><small>{ui["free"]} · {ui["privacy"]}</small></p>'
        + f'<section><h2>{ui["when"]}</h2><p>{esc(c["when"])}</p></section>'
        + f"<!--tool-->{tool_block(lang, key)}<!--/tool-->"
        + f'<section><h2>{ui["rules"]}</h2><ul>{rules}</ul></section>'
        + f'<section><h2>{ui["pagekin"]}</h2><p>{c["pagekin"]}</p><p><a href="{PRODUCT[lang]}">{ui["desktop"]}</a></p></section>'
        + f'<section><h2>{ui["related"]}</h2><ul>{related_html}</ul></section>'
        + f'<p><a href="https://github.com/EthanYoQ/Pagekin/tree/master/docs/examples/fiction-workbench/{key}">{ui["offline"]}</a></p>'
        + f'<p><small>{c.get("updated", ui["updated"])}</small></p>'
        + '</main><script src="/ai-novel-writer/workbench/workbench.js?v=20261211"></script>'
        + '<script defer src="/ai-novel-writer/outbound.js?v=20261227"></script></body></html>'
    )


def render_index(lang):
    ui, c = UI[lang], INDEX[lang]
    groups = []
    items = []
    for stage, keys in STAGES[lang]:
        lis = []
        for key in keys:
            name = title_of(lang, key)
            desc = PAGES[key][lang].get("desc") or old_desc(lang, key)
            lis.append(f'<li><a href="{key}/">{esc(name)}</a><br><small>{esc(desc)}</small></li>')
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "url": SITE + page_path(lang, key)})
        groups.append(f"<h2>{stage}</h2><ul>{''.join(lis)}</ul>")
    more = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in INDEX_MORE[lang])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": c["h1"], "url": SITE + page_path(lang), "description": c["desc"],
         "inLanguage": LANG[lang], "dateModified": UPDATED,
         "mainEntity": {"@type": "ItemList", "itemListElement": items}},
        breadcrumbs(lang, None, None)]}
    return (
        head(lang, None, c["title"], c["desc"], ld)
        + f"<body>{nav(lang, None)}<main><h1>{esc(c['h1'])}</h1><p>{esc(c['lead'])}</p>"
        + f'<p><small>{ui["free"]} · {ui["privacy"]}</small></p>'
        + "".join(groups)
        + f"<h2>{c['more']}</h2><ul>{more}</ul>"
        + f'<p><a href="{PRODUCT[lang]}">{ui["desktop"]}</a></p><p><small>{ui["updated"]}</small></p>'
        + "</main></body></html>"
    )


def main():
    outputs = {}
    for lang in ("zh", "en"):
        for key in ORDER:
            outputs[file_for(lang, key)] = render_page(lang, key)
        outputs[file_for(lang)] = render_index(lang)
    stale = [p for p, s in outputs.items() if p.read_text(encoding="utf-8") != s]
    if "--check" in sys.argv:
        if stale:
            print("out of date:", *[str(p.relative_to(ROOT)) for p in stale], "- run python3 tools/build-workbench.py")
            sys.exit(1)
        return
    for path in stale:
        path.write_text(outputs[path], encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
