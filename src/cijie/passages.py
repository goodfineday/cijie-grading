"""原创分级短文、对话与听力脚本库（CGM-PASSAGES-1.0，v1.16；v1.64 扩充至 G1–G7 35 篇）。

所有文本均为本项目独立创作的虚构场景，不对应任何教材单元、课文、角色或练习；
话题与词汇难度按 G1–G7 梯度编写，可商用。v1.64 起每篇附原创中文译文。
生成器可输出 Markdown 与清单，并统计文本词数、词库覆盖率与平均 CJI，便于教师抽查与量化验收。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from .lemmatize import candidate_lemmas
from .passages_v164 import EXTRA_TEXTS, PASSAGE_ZH
from .passages_v165 import EXTRA_TEXTS_V165
from .passages_v166 import EXTRA_TEXTS_V166
from .passages_v167 import EXTRA_TEXTS_V167
from .passages_v168 import EXTRA_TEXTS_V168
from .text_profile import load_lexicon_rows

FRAMEWORK = "CGM-PASSAGES-1.0"
CONTENT_LICENSE = "CiJie-Original-Content-1.0"

TEXTS: List[Dict[str, Any]] = [
    {
        "id": "g1_garden_window",
        "grade_band": "G1",
        "kind": "passage",
        "title": "The Garden Window",
        "theme": "nature",
        "text": (
            "Mina looks out of the kitchen window. A small garden is behind the house. "
            "Green beans climb a thin stick. A red flower opens in the sun. Mina fills a blue can with water. "
            "She waters the beans and the flower. A bee comes to the red flower. "
            "Mina smiles and says, \"Good morning, little garden.\""
        ),
        "questions": [
            {"q": "Where is the small garden?", "answer": "Behind the house."},
            {"q": "What does Mina fill with water?", "answer": "A blue can."},
        ],
    },
    {
        "id": "g1_new_pencil",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "A New Pencil",
        "theme": "school",
        "text": (
            "Kai: Nora, do you have a red pencil?\n"
            "Nora: Yes, I have two. Here is one.\n"
            "Kai: Thank you! I want to draw a red sun.\n"
            "Nora: I can draw a yellow star. Let's make a picture together.\n"
            "Kai: Good idea. The sun can go above the hill.\n"
            "Nora: And my star can go beside the moon.\n"
            "Kai: Look, our picture is full of light!"
        ),
        "questions": [
            {"q": "What does Kai want to draw?", "answer": "A red sun."},
            {"q": "What does Nora want to draw?", "answer": "A yellow star."},
        ],
    },
    {
        "id": "g1_morning_sounds",
        "grade_band": "G1",
        "kind": "listening",
        "title": "Morning Sounds",
        "theme": "daily",
        "text": (
            "Good morning, children. Sit by the window and listen. "
            "First, you hear a bird on the roof. It sings three short notes. "
            "Next, a bus goes down the street. Then a door opens and closes. "
            "Last, a small bell rings by the gate. What sounds did you hear? "
            "Draw one picture for each sound."
        ),
        "questions": [
            {"q": "Where is the bird?", "answer": "On the roof."},
            {"q": "What goes down the street?", "answer": "A bus."},
            {"q": "How many sounds are there?", "answer": "Four."},
        ],
    },
    {
        "id": "g2_library_map",
        "grade_band": "G2",
        "kind": "passage",
        "title": "The Library Map",
        "theme": "school",
        "text": (
            "Toby opens a book from the library shelf. A folded paper falls out. "
            "It is a small map with a dotted path. The path starts at the window and turns left at the story books. "
            "Toby follows the dots to the reading corner. Under a soft cushion, he finds a card. "
            "It says, \"Keep exploring.\" Toby smiles and puts the map back in the book for another reader."
        ),
        "questions": [
            {"q": "Where does the dotted path start?", "answer": "At the window."},
            {"q": "What does the card say?", "answer": "Keep exploring."},
        ],
    },
    {
        "id": "g2_lost_umbrella",
        "grade_band": "G2",
        "kind": "dialogue",
        "title": "The Lost Umbrella",
        "theme": "school",
        "text": (
            "Lina: Sam, look at the rain. I cannot find my umbrella.\n"
            "Sam: I have a big blue one. We can walk together.\n"
            "Lina: Thank you. Is your home near the bus stop?\n"
            "Sam: Yes, just across the street. What about you?\n"
            "Lina: My home is behind the bakery. I can run from the stop.\n"
            "Sam: Then let's go now. The rain is getting stronger.\n"
            "Lina: Your umbrella is like a small roof for two!"
        ),
        "questions": [
            {"q": "What color is Sam's umbrella?", "answer": "Blue."},
            {"q": "Where is Lina's home?", "answer": "Behind the bakery."},
        ],
    },
    {
        "id": "g2_weekend_market",
        "grade_band": "G2",
        "kind": "listening",
        "title": "Weekend Market",
        "theme": "food",
        "text": (
            "Listen to Mia talk about her Saturday morning. "
            "Mia and her father walk to the market at eight o'clock. "
            "First they buy a basket of sweet peaches. Then they choose a warm loaf of bread. "
            "At the last stall, Mia buys a small jar of honey for her grandmother. "
            "They walk home by the river and share one peach under a tree."
        ),
        "questions": [
            {"q": "What time do Mia and her father go to the market?", "answer": "At eight o'clock."},
            {"q": "Who is the honey for?", "answer": "Mia's grandmother."},
            {"q": "Where do they share a peach?", "answer": "Under a tree by the river."},
        ],
    },
    {
        "id": "g3_science_fair_boat",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Science Fair Boat",
        "theme": "science",
        "text": (
            "Nora wants to make a boat for the science fair. She uses an old plastic bottle for the hull and a piece of cloth for the sail. "
            "At first, the boat turns over in the water tank. Nora watches closely and moves the sail a little to the left. "
            "Now the boat stays steady and moves forward. Nora writes down what she changed. "
            "On fair day, she tells her class, \"A small change can make a big difference.\""
        ),
        "questions": [
            {"q": "What does Nora use for the hull?", "answer": "An old plastic bottle."},
            {"q": "Why does Nora move the sail?", "answer": "To keep the boat steady."},
        ],
    },
    {
        "id": "g3_balcony_bird",
        "grade_band": "G3",
        "kind": "dialogue",
        "title": "A Bird on the Balcony",
        "theme": "animals",
        "text": (
            "Kai: Mom, there is a small bird on our balcony. It is not moving.\n"
            "Mom: Let's look from the door. Its wing looks hurt.\n"
            "Kai: Should we touch it?\n"
            "Mom: No, we should keep it quiet. I will call the animal helper.\n"
            "Kai: Can I put a box with air holes near it?\n"
            "Mom: Yes, that is a good idea. Add a soft cloth inside.\n"
            "Kai: The helper is coming soon. I hope the bird can fly again."
        ),
        "questions": [
            {"q": "Where is the bird?", "answer": "On the balcony."},
            {"q": "What does Kai put near the bird?", "answer": "A box with air holes and a soft cloth."},
        ],
    },
    {
        "id": "g3_school_concert",
        "grade_band": "G3",
        "kind": "listening",
        "title": "The School Concert",
        "theme": "music",
        "text": (
            "Listen to the announcement for the school concert. "
            "The concert begins on Friday at two o'clock in the school hall. "
            "The band will play three songs. The choir will sing one song in the middle. "
            "Please arrive ten minutes early and find your seat. "
            "After the concert, families can meet the students in the courtyard and share some cake."
        ),
        "questions": [
            {"q": "When does the concert begin?", "answer": "Friday at two o'clock."},
            {"q": "How many songs will the band play?", "answer": "Three."},
            {"q": "Where can families meet the students?", "answer": "In the courtyard."},
        ],
    },
    {
        "id": "g4_bridge_repair",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The Bridge Repair",
        "theme": "society",
        "text": (
            "After the storm, the footbridge across the stream was not safe. Three boards were loose, and the handrail was bent. "
            "Neighbors met on Saturday morning to repair it together. An aunt who works as an engineer checked every bolt and showed the children how to hold a tool safely. "
            "Some people carried wood, some painted the rail, and others brought warm tea. "
            "By late afternoon, the bridge was steady again. The children crossed it slowly, proud that their small hands had helped."
        ),
        "questions": [
            {"q": "What was broken after the storm?", "answer": "Three boards and the handrail of the footbridge."},
            {"q": "Who checked the bolts?", "answer": "An aunt who works as an engineer."},
            {"q": "Why were the children proud?", "answer": "Because their small hands had helped repair the bridge."},
        ],
    },
    {
        "id": "g4_repair_cafe",
        "grade_band": "G4",
        "kind": "dialogue",
        "title": "The Repair Café",
        "theme": "community",
        "text": (
            "Ben: This lamp stopped working last week. Can we fix it here?\n"
            "Volunteer: Let's take a look. The plug is fine, but this wire is loose.\n"
            "Ben: Is it dangerous to use?\n"
            "Volunteer: Yes, do not plug it in until it is fixed. I will show you how to tighten it safely.\n"
            "Ben: Should I unplug it first?\n"
            "Volunteer: Always. Good thinking. Now watch how the wire sits in place.\n"
            "Ben: It works! Thank you for teaching me instead of just doing it for me."
        ),
        "questions": [
            {"q": "What is wrong with the lamp?", "answer": "A wire is loose."},
            {"q": "What must Ben do before touching the lamp?", "answer": "Unplug it."},
        ],
    },
    {
        "id": "g4_weather_warning",
        "grade_band": "G4",
        "kind": "listening",
        "title": "A Weather Warning",
        "theme": "weather",
        "text": (
            "This is a weather notice for Saturday. Heavy rain and strong wind will arrive after lunch. "
            "The river may rise near the sports field, so please stay away from the water. "
            "Before the rain, bring small plants inside and close the windows. "
            "Charge your phone and keep a flashlight near the door. "
            "If you do not need to go out, stay home and read a book with your family."
        ),
        "questions": [
            {"q": "When will the heavy rain arrive?", "answer": "After lunch on Saturday."},
            {"q": "What should people do with small plants?", "answer": "Bring them inside."},
            {"q": "What should people keep near the door?", "answer": "A flashlight."},
        ],
    },
    {
        "id": "g5_tide_pool_survey",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Tide Pool Survey",
        "theme": "environment",
        "text": (
            "Every low tide, a group of student volunteers visits the rocky shore to survey the tide pools. "
            "They do not collect animals; instead, they count snails, watch hermit crabs, and record what they see on waterproof sheets. "
            "They also note any plastic bottles or fishing line caught between the rocks. "
            "Later, they map their findings and share them with the town's coastal group. "
            "The work is slow, but the records help everyone understand how the shore changes over the year."
        ),
        "questions": [
            {"q": "Why do the students visit the tide pools?", "answer": "To survey and record the animals and litter."},
            {"q": "Do they collect animals?", "answer": "No, they only count and watch them."},
            {"q": "Who receives their findings?", "answer": "The town's coastal group."},
        ],
    },
    {
        "id": "g5_choosing_project",
        "grade_band": "G5",
        "kind": "dialogue",
        "title": "Choosing a Project",
        "theme": "science",
        "text": (
            "Maya: We need one project for the science show. I like the solar car idea.\n"
            "Leo: It is exciting, but we have only two weeks and a small budget.\n"
            "Maya: What about a simple water filter? We can test it with sand and cloth.\n"
            "Leo: That sounds practical. We can measure how clear the water becomes.\n"
            "Maya: And we can explain why clean water matters to every family.\n"
            "Leo: Let's choose the filter. I will bring the bottles, and you make the checklist.\n"
            "Maya: Deal. A clear plan beats a fancy idea without time to finish."
        ),
        "questions": [
            {"q": "Why do they choose the water filter?", "answer": "It is practical and possible within their time and budget."},
            {"q": "What will Leo bring?", "answer": "The bottles."},
        ],
    },
    {
        "id": "g5_museum_night",
        "grade_band": "G5",
        "kind": "listening",
        "title": "The Museum Night",
        "theme": "arts",
        "text": (
            "Welcome to Museum Night. Your guide will meet you in the main hall at six thirty. "
            "First, visit the room of ancient pottery on the first floor. Please walk slowly and keep your voice low. "
            "At seven fifteen, the planetarium will show a short film about stars. "
            "The last activity starts at eight: a drawing class beside the whale room. "
            "Paper and pencils are free at the desk. The museum closes at nine."
        ),
        "questions": [
            {"q": "Where will the guide meet the visitors?", "answer": "In the main hall."},
            {"q": "What is on the first floor?", "answer": "The room of ancient pottery."},
            {"q": "When does the drawing class start?", "answer": "At eight."},
        ],
    },
    {
        "id": "g6_seed_library",
        "grade_band": "G6",
        "kind": "passage",
        "title": "The Seed Library",
        "theme": "community",
        "text": (
            "In a corner of the public library, a wooden cabinet holds rows of small paper packets. Each packet contains seeds for a local flower or vegetable. "
            "Readers may borrow a few packets in spring, plant them at home, and return fresh seeds in autumn. "
            "The cabinet is organized by volunteers who believe that a neighborhood becomes stronger when people share what grows well. "
            "This year, the library added a notebook for growers to describe the soil, weather, and harvest. "
            "Those simple notes now form a living guide for next season's gardeners."
        ),
        "questions": [
            {"q": "What does the cabinet hold?", "answer": "Small packets of local flower and vegetable seeds."},
            {"q": "What do borrowers return in autumn?", "answer": "Fresh seeds."},
            {"q": "What do the notebook notes become?", "answer": "A living guide for next season's gardeners."},
        ],
    },
    {
        "id": "g6_garden_interview",
        "grade_band": "G6",
        "kind": "dialogue",
        "title": "The Garden Internship Interview",
        "theme": "work",
        "text": (
            "Director: Why do you want to join our community garden team?\n"
            "Student: I enjoy growing vegetables, and I want to learn how to plan a garden for many families.\n"
            "Director: Have you organized any group work?\n"
            "Student: Yes. At school, I kept a cleaning schedule for our class and adjusted it when people were absent.\n"
            "Director: The work starts early, twice a week. Can you manage that with your studies?\n"
            "Student: Yes. I will finish my homework the night before and arrive on time.\n"
            "Director: Good. We value reliable people more than perfect answers."
        ),
        "questions": [
            {"q": "Why does the student join the garden team?", "answer": "To learn how to plan a garden for many families."},
            {"q": "How will the student manage the early schedule?", "answer": "By finishing homework the night before."},
        ],
    },
    {
        "id": "g6_council_meeting",
        "grade_band": "G6",
        "kind": "listening",
        "title": "The Council Meeting",
        "theme": "society",
        "text": (
            "This is a report from the town council meeting on Tuesday evening. "
            "A team of residents presented a plan for a narrow bicycle lane and twenty shade trees along Market Street. "
            "Supporters said the lane would make school trips safer. Shop owners asked how deliveries would continue during building work. "
            "The engineer replied that most work would be done on Sundays and that the street would stay open. "
            "The council did not vote that night. Members will study the cost and invite residents to a second meeting next week."
        ),
        "questions": [
            {"q": "What does the plan include?", "answer": "A narrow bicycle lane and twenty shade trees along Market Street."},
            {"q": "When will most building work be done?", "answer": "On Sundays."},
            {"q": "When will the council vote?", "answer": "Not that night; after a second meeting next week."},
        ],
    },
]

# v1.64：为原有 18 篇补齐原创中文译文，并扩充至 G1–G7 每学段 5 篇（共 35 篇）
for _item in TEXTS:
    if not _item.get("zh"):
        _item["zh"] = PASSAGE_ZH.get(_item["id"], "")
for _item in EXTRA_TEXTS:
    if not _item.get("zh"):
        _item["zh"] = PASSAGE_ZH.get(_item["id"], "")
TEXTS.extend(EXTRA_TEXTS)

# v1.65：每学段再加 2 篇原创文本，共 49 篇（G1–G7 每学段 7 篇）；译文随条目直接提供。
TEXTS.extend(EXTRA_TEXTS_V165)

# v1.66：每学段再加 2 篇原创文本，共 63 篇（G1–G7 每学段 9 篇）；低学段控制超纲词。
TEXTS.extend(EXTRA_TEXTS_V166)

# v1.67：每学段再加 2 篇原创文本，共 77 篇（G1–G7 每学段 11 篇）；覆盖科技、环境、媒体与公民议题。
TEXTS.extend(EXTRA_TEXTS_V167)

# v1.68：每学段再加 2 篇原创文本，共 91 篇（G1–G7 每学段 13 篇）；强化低学段控词与高学段议题深度。
TEXTS.extend(EXTRA_TEXTS_V168)


def _word_stats(text: str, lexicon_rows: Sequence[Dict[str, str]]) -> Dict[str, Any]:
    import re

    lex = {str(r.get("word", "")).strip().lower(): r for r in lexicon_rows if r.get("word")}
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    tokens = [w.lower().strip("'-") for w in words]
    tokens = [t for t in tokens if t]
    matched = []
    unmatched = []
    for token in tokens:
        cand = [token] + candidate_lemmas(token)
        hit = next((c for c in cand if c in lex), None)
        if hit:
            matched.append(hit)
        else:
            unmatched.append(token)
    cjis = [float(lex[w]["cji"]) for w in matched if lex[w].get("cji")]
    return {
        "word_tokens": len(tokens),
        "unique_words": len(set(tokens)),
        "lexicon_coverage": round(len(matched) / len(tokens), 4) if tokens else 0.0,
        "mean_cji_covered": round(sum(cjis) / len(cjis), 2) if cjis else None,
        "unmatched_words": sorted(set(unmatched)),
    }


def build_passages(
    out_dir: str | Path,
    lexicon_path: str | Path,
    *,
    grade_band: Optional[str] = None,
) -> Dict[str, Any]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = load_lexicon_rows(str(lexicon_path))
    selected = [t for t in TEXTS if not grade_band or t["grade_band"] == grade_band.upper()]
    manifest: Dict[str, Any] = {
        "framework": FRAMEWORK,
        "content_license": CONTENT_LICENSE,
        "originality": "全部短文、对话与听力脚本均为本项目独立创作；不对应任何教材单元、课文或角色。",
        "grade_note": "G1–G7 是原创文本复杂度梯度（篇幅、句式与话题），不是词级 CJI 的严格等距；词级平均 CJI 仅温和上升，语法复杂度不由 CJI 单独测量。",
        "n_texts": len(selected),
        "items": [],
    }
    for item in selected:
        folder = out / item["grade_band"]
        folder.mkdir(parents=True, exist_ok=True)
        stats = _word_stats(item["text"], rows)
        md = [
            f"# {item['title']}",
            "",
            f"- 学段（原创建议）：{item['grade_band']}",
            f"- 类型：{item['kind']}",
            f"- 主题：{item['theme']}",
            f"- 文本许可：{CONTENT_LICENSE}（原创；可商用，需署名）",
            "",
            "## 文本",
            "",
            item["text"],
            "",
        ]
        if item.get("zh"):
            md += ["## 中文译文（原创辅助译文）", "", item["zh"], ""]
        md += [
            "## 理解题",
            "",
        ]
        for i, q in enumerate(item.get("questions", []), 1):
            md.append(f"{i}. {q['q']}  ")
            md.append(f"   参考答案：{q['answer']}")
        md += [
            "",
            "## 文本统计",
            "",
            f"- 词数：{stats['word_tokens']}",
            f"- 不同词数：{stats['unique_words']}",
            f"- 词库覆盖率：{stats['lexicon_coverage'] * 100:.1f}%",
            f"- 覆盖词平均 CJI：{stats['mean_cji_covered']}",
            "",
        ]
        path = folder / f"{item['kind']}_{item['id'].split('_', 1)[1]}.md"
        path.write_text("\n".join(md), encoding="utf-8")
        manifest["items"].append(
            {
                "id": item["id"],
                "grade_band": item["grade_band"],
                "kind": item["kind"],
                "title": item["title"],
                "title_zh": item.get("title_zh", ""),
                "theme": item["theme"],
                "has_zh": bool(item.get("zh")),
                "file": str(path.relative_to(out)).replace("\\", "/"),
                "stats": stats,
            }
        )
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest