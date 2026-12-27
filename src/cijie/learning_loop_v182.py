# -*- coding: utf-8 -*-
"""v1.82 学段成长路径与听说训练引擎。

定位：把 v1.81 的 300 词 6 周旗舰课程，扩展为覆盖小学低/中/高、小初衔接、初中、高中的
原创学段能力路径，并提供离线“听音选词 / 听句选义 / 听写”训练数据与写作阶梯。

边界：
- 学段路径是项目原创的能力梯度设计，不是官方课标、不是教材目录，也不声称官方覆盖率；
- 听力训练只调用设备本地 speechSynthesis，不随包分发音频，不做语音识别或跟读评分；
- 全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false）；
- 不包含真实学生数据，不宣称学习效果或提分。
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

from . import __version__
from .learning_loop_v181 import build_launch_pack_v181

STAGE_PACK_SCHEMA = "cijie-stage-pack-1.0"
STAGE_APP_SCHEMA = "cijie-stage-paths-1.0"
STAGE_PROGRESS_SCHEMA = "cijie-stage-progress-1.0"
BOUNDARY = (
    "学段路径为项目原创的能力梯度设计，不是官方课标或教材目录，不声称官方覆盖率；"
    "听力训练只调用设备本地语音，不随包分发音频；全部内容为项目原创或 AI 辅助原创"
    "（synthetic=true / human_review=false），仍待真人教师复核与真实试点；不宣称学习效果或提分。"
)

# 六个原创学段路径；grade_bands 与主词库 G 段一一对应且互不重叠，合计 15,753 词。
STAGE_PATHS: List[Dict[str, Any]] = [
    {
        "code": "primary_low",
        "name_zh": "小学低年级",
        "short_name": "小低",
        "grade_bands": ["G1"],
        "lexicon_words": 400,
        "cefr_hint": "Pre-A1（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 10,
        "focus": ["听音辨词", "字母音与自然拼读", "高频词认读", "跟读模仿", "简单问候与表达"],
        "modules": ["听音选词", "听句选义", "字母音/拼读提示", "单词听写", "句型仿说", "每周亲子展示"],
        "can_do": [
            "听到常见单词能选出对应的英文词或中文意思",
            "认读并拼写本学段高频词中的基础词",
            "用 2–4 个词说出一句完整的话",
            "在图片和动作提示下理解简短指令",
        ],
        "exit_criteria": [
            "听音选词正确率稳定达到 80% 左右（仅作下一步学习建议，不是测评成绩）",
            "能独立拼写本阶段已练词的大多数",
            "能完成每周一次的口头展示或亲子朗读",
        ],
        "sample_topics": ["问候与名字", "颜色形状", "数字年龄", "家人宠物", "食物口味", "身体动作",
                          "教室文具", "玩具位置", "天气衣服", "星期作息", "农场动物", "我的小书展示"],
        "placement_rule": "12 题定级结果落在 G1，或零基础且未系统学过英语。",
        "notes": "先听后读、先说后写；每次只学少量词，重视发音兴趣与成功体验。",
    },
    {
        "code": "primary_mid",
        "name_zh": "小学中年级",
        "short_name": "小中",
        "grade_bands": ["G2"],
        "lexicon_words": 400,
        "cefr_hint": "A1（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 12,
        "focus": ["拼读与拼写", "基础句型", "分级短文", "听写习惯", "简单书面表达"],
        "modules": ["听音选词", "听句选义", "拼写诊断与错因提示", "10 词听写", "5 句卡写作", "朗读自查"],
        "can_do": [
            "听懂常见词与短句并选出正确意思",
            "根据中文释义或读音拼写已学单词",
            "仿写 5 句左右的小段落",
            "朗读分级短文并回查不确定的词",
        ],
        "exit_criteria": [
            "听音选词与听写正确率稳定在 75%–80% 左右",
            "能完成每周 5 句卡并对照检查清单自评",
            "读完本阶段推荐短文并能说出大意",
        ],
        "sample_topics": ["我的学校", "我的一天", "朋友与游戏", "家庭周末", "食物与健康", "我的房间",
                          "节日与礼物", "季节变化", "交通方式", "兴趣与运动", "小小故事", "学期作品展示"],
        "placement_rule": "12 题定级结果落在 G2，或已认读基础高频词但拼写不稳定。",
        "notes": "把拼写错误当作线索，不做机械抄写；每周保留一次口语或写作输出。",
    },
    {
        "code": "primary_high",
        "name_zh": "小学高年级",
        "short_name": "小高",
        "grade_bands": ["G3"],
        "lexicon_words": 1579,
        "cefr_hint": "A1–A2（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 15,
        "focus": ["拼写准确", "阅读理解", "句型扩展", "听写", "周输出任务"],
        "modules": ["听音选词", "听句选义", "10 词听写", "分层阅读", "周输出任务", "家长一页纸"],
        "can_do": [
            "在短文中找到关键信息并完成 2–3 道理解题",
            "用本阶段词写出结构完整的小段落",
            "听写常见词并利用错因分类订正",
            "围绕熟悉话题做 1 分钟口头表达",
        ],
        "exit_criteria": [
            "能完成 6 周或 12 周课程中的多数周输出任务",
            "听写与拼写正确率稳定在 80% 左右",
            "能独立阅读分级短文并复述 2–3 句",
        ],
        "sample_topics": ["校园生活", "城市与社区", "自然观察", "旅行计划", "科学小发现", "健康习惯",
                          "环保行动", "传统节日", "中外故事", "职业想象", "阅读分享", "成果发布会"],
        "placement_rule": "12 题定级结果落在 G3，或能认读基础词但阅读与输出需要加强。",
        "notes": "与 v1.81 的 300 词 6 周旗舰课程直接衔接；可先走 6 周营，再进入 12 周路径。",
    },
    {
        "code": "bridge",
        "name_zh": "小初衔接",
        "short_name": "衔接",
        "grade_bands": ["G4"],
        "lexicon_words": 1608,
        "cefr_hint": "A2（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 15,
        "focus": ["话题词汇", "句型与语法在语境中的使用", "阅读策略", "句段写作", "听写巩固"],
        "modules": ["听句选义", "词族与搭配", "阅读策略", "句段写作", "周输出任务", "复习诊断"],
        "can_do": [
            "读懂 200 词左右的适龄短文并完成理解题",
            "用连接词写出 5–8 句连贯段落",
            "辨认常见词性、时态和固定搭配",
            "听完短句后抓住关键信息并完成选择",
        ],
        "exit_criteria": [
            "完成一份原创小报或口头汇报作为阶段作品",
            "阅读与听句正确率稳定在 75%–80% 左右",
            "写作自评清单中大部分项目可以独立完成",
        ],
        "sample_topics": ["新学期计划", "友谊与沟通", "家乡变化", "科技与生活", "运动与团队", "饮食与营养",
                          "文学与电影", "自然灾害与安全", "志愿服务", "世界文化", "未来职业", "项目展示"],
        "placement_rule": "12 题定级结果落在 G4，或小学毕业准备进入初中系统学习。",
        "notes": "不刷偏题怪题；把语法和词汇放回真实句子与任务中。",
    },
    {
        "code": "junior",
        "name_zh": "初中",
        "short_name": "初中",
        "grade_bands": ["G5", "G6"],
        "lexicon_words": 6279,
        "cefr_hint": "A2–B1（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 20,
        "focus": ["话题词汇网络", "构词法", "阅读与完形", "句段与篇章写作", "听说综合"],
        "modules": ["听句选义", "词根词缀与词族", "阅读/完形策略", "句段写作", "周输出任务", "阶段复盘"],
        "can_do": [
            "围绕校园、社会、科技、文化等话题表达观点并给出理由",
            "利用词根词缀和上下文猜测生词",
            "完成 250–300 词短文的阅读与推理",
            "写出一段结构清楚、衔接自然的短文",
        ],
        "exit_criteria": [
            "能完成 12 周路径的阶段作品与自评",
            "阅读、听力与写作三项都形成稳定周节奏",
            "错词本与复习计划可以独立维护",
        ],
        "sample_topics": ["自我管理", "校园社团", "城市交通", "网络与媒体", "环境保护", "科学探索",
                          "文化差异", "健康与压力", "职业体验", "文学阅读", "公共安全", "综合展示"],
        "placement_rule": "12 题定级结果落在 G5–G6，或初中在读需要系统梳理词汇与阅读。",
        "notes": "强调可理解输入与输出并重；不宣称覆盖任何考试大纲。",
    },
    {
        "code": "senior",
        "name_zh": "高中",
        "short_name": "高中",
        "grade_bands": ["G7"],
        "lexicon_words": 5487,
        "cefr_hint": "B1–B2（参考）",
        "weeks": 12,
        "weekly_days": 5,
        "daily_minutes": 20,
        "focus": ["学术词汇", "长难句与篇章逻辑", "阅读策略", "议论文与说明文写作", "听说综合表达"],
        "modules": ["听句选义", "词根词缀与学术词族", "长难句拆解", "篇章写作", "周输出任务", "阶段复盘"],
        "can_do": [
            "阅读并分析说明文、议论文和科普文章的结构与观点",
            "使用学术词汇与连接手段写出清晰段落",
            "听懂较长句子并抓住主旨与关键细节",
            "围绕社会、科技、文化议题进行有依据的口头或书面表达",
        ],
        "exit_criteria": [
            "完成一份项目式阶段作品（小论文/报告/演讲提纲）",
            "能独立用错词本和复习计划管理持续学习",
            "阶段自评中阅读、写作、听说均有可复核作品",
        ],
        "sample_topics": ["学习与认知", "科技伦理", "媒体素养", "环境与可持续发展", "文化传承与交流", "社会参与",
                          "经济与消费", "科学前沿", "艺术与审美", "全球议题", "职业规划", "研究性展示"],
        "placement_rule": "12 题定级结果落在 G7，或高中阶段需要系统提升学术阅读与表达。",
        "notes": "以真实议题和篇章表达为核心；不承诺考试分数或升学结果。",
    },
]

PHONICS_SUPPORT: List[Dict[str, Any]] = [
    {"error_type": "vowel_confusion", "label": "元音混淆", "focus": "短元音 / 长元音对比",
     "tips": ["先听清元音，再看拼写", "用最小对立词对练习，如 bit / beat", "按音节慢读一遍再默写"],
     "practice": "听音圈出元音字母，再写出完整单词。"},
    {"error_type": "missing_letter", "label": "少写字母", "focus": "字母组合与音节切分",
     "tips": ["把单词按音节切开读", "标出容易漏掉的字母组合", "写完逐字母回读"],
     "practice": "听音后先数音节，再分块拼写。"},
    {"error_type": "extra_letter", "label": "多写字母", "focus": "不发音字母与双写规则",
     "tips": ["读一遍检查每个字母是否发音", "记住常见不发音字母", "对照音节切分删掉多余字母"],
     "practice": "圈出多写的字母，再读一遍正确拼写。"},
    {"error_type": "transposition", "label": "相邻字母写反", "focus": "字母顺序与常见组合",
     "tips": ["按发音顺序写字母", "用手在空中写一遍", "重点练容易颠倒的字母组合"],
     "practice": "打乱字母卡后按发音顺序重新排列。"},
    {"error_type": "letter_substitution", "label": "字母替换", "focus": "易混辅音与清浊音",
     "tips": ["对比清浊辅音", "比较发音位置", "把易混字母放入词中朗读"],
     "practice": "听辨一对易混辅音，再改写单词。"},
    {"error_type": "consonant_confusion", "label": "其他", "focus": "综合听辨与复查",
     "tips": ["放慢播放速度", "先整词听一遍再逐字母确认", "把错词加入错词本"],
     "practice": "隔天复听一次，连续两次写对再移出错词本。"},
    {"error_type": "multiple_errors", "label": "多处差异", "focus": "整词重学",
     "tips": ["回到词卡重看音标和例句", "分音节重写两遍", "第二天再做一次听写"],
     "practice": "把单词放进例句里朗读，再默写整词。"},
]

WRITING_PROGRESSION: List[Dict[str, Any]] = [
    {"level": 1, "name": "句型仿写", "stages": ["primary_low", "primary_mid"],
     "goal": "照着范例替换词，写出 1 句正确的话",
     "prompt": "观察例句，替换其中 1–2 个词，写出你自己的句子。",
     "self_check": ["句首大写", "句末标点", "至少有一个主语和一个动词", "目标词意思用对"]},
    {"level": 2, "name": "看图写句", "stages": ["primary_mid", "primary_high"],
     "goal": "围绕图片或情境写 3–5 句",
     "prompt": "选一张图片或回忆一个场景，用本周 3 个词写 3–5 句。",
     "self_check": ["句子完整", "目标词用对", "句子之间有顺序", "大小写和标点正确", "读一遍是否通顺"]},
    {"level": 3, "name": "句段成篇", "stages": ["primary_high", "bridge", "junior"],
     "goal": "用连接词写出 5–8 句连贯段落",
     "prompt": "围绕本周主题写一个小段落，开头点题，中间给细节，结尾收束。",
     "self_check": ["有主题句", "细节支持主题", "使用连接词", "时态基本一致", "目标词至少用对 5 个"]},
    {"level": 4, "name": "篇章表达", "stages": ["bridge", "junior", "senior"],
     "goal": "写出有观点、有依据的说明或议论段落",
     "prompt": "针对一个真实问题提出观点，用理由和例子支持，并写出结论。",
     "self_check": ["观点清楚", "理由和例子对应", "逻辑连接自然", "词汇准确", "完成后朗读并修改一处"]},
]

WEEK_PHASES = [
    (1, 4, "打基础", "听音、认读、拼写"),
    (5, 8, "扩展", "语境阅读、句型与搭配"),
    (9, 11, "综合", "周输出与复盘"),
    (12, 12, "展示", "阶段作品与自评"),
]

OUTPUT_TASKS_CYCLE = [
    {"type": "口语展示", "title": "1 分钟口头展示", "prompt": "用本周 5 个词说 5 句话，并读给家人或同学听。"},
    {"type": "五句卡", "title": "五句卡", "prompt": "从本周学过的词里选 5 个，写 5 句围绕主题的话。"},
    {"type": "听写挑战", "title": "听写小挑战", "prompt": "请家人读或使用设备语音，完成 10 词听写并订正。"},
    {"type": "图文小卡", "title": "图文小卡", "prompt": "为本周主题画一张小卡，配上 4–6 句英文说明。"},
]


def stage_path(code: str) -> Dict[str, Any]:
    for s in STAGE_PATHS:
        if s["code"] == code:
            return dict(s)
    raise KeyError(f"unknown stage code: {code}")


def stage_paths() -> List[Dict[str, Any]]:
    return [dict(s) for s in STAGE_PATHS]


def placement_to_stage(level: str) -> str:
    """把定级结果 G1–G7 映射到原创学段路径编码。"""
    lv = (level or "").strip().upper()
    mapping = {"G1": "primary_low", "G2": "primary_mid", "G3": "primary_high", "G4": "bridge",
               "G5": "junior", "G6": "junior", "G7": "senior"}
    return mapping.get(lv, "primary_mid")


def build_stage_plan(code: str) -> Dict[str, Any]:
    """生成某学段的 12 周原创学习计划（不依赖任何教材目录）。"""
    stage = stage_path(code)
    topics = stage["sample_topics"]
    weeks = []
    for w in range(1, 13):
        phase = next((name for a, b, name, _ in WEEK_PHASES if a <= w <= b), "综合")
        phase_focus = next((focus for a, b, _, focus in WEEK_PHASES if a <= w <= b), "")
        task = OUTPUT_TASKS_CYCLE[(w - 1) % len(OUTPUT_TASKS_CYCLE)]
        weeks.append({
            "week": w,
            "phase": phase,
            "phase_focus": phase_focus,
            "theme": topics[w - 1],
            "new_words_hint": "少量多次，按每日 10–15 分钟安排" if code in ("primary_low", "primary_mid")
            else "按每日 15–20 分钟安排，优先掌握高频与主题相关词",
            "daily_loop": ["复习到期词", "听音/拼读热身", "学习少量新词", "拼写或听写", "读/说/写输出"],
            "output_task": {"type": task["type"], "title": task["title"], "prompt": task["prompt"]},
            "checkpoint": w in (4, 8, 12),
        })
    return {
        "schema": "cijie-stage-plan-1.0",
        "version": __version__,
        "stage": code,
        "stage_name": stage["name_zh"],
        "weeks": 12,
        "weekly_days": stage["weekly_days"],
        "daily_minutes": stage["daily_minutes"],
        "grade_bands": list(stage["grade_bands"]),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": BOUNDARY,
        "weeks_detail": weeks,
    }


def _option_indexes(i: int, n: int, k: int = 3) -> List[int]:
    """确定性地为第 i 张卡挑 k 个不同卡索引作为干扰项。"""
    out = []
    step = 37
    x = (i + step) % n
    while len(out) < k and x != i:
        if x not in out:
            out.append(x)
        x = (x + step) % n
    if len(out) < k:
        for j in range(n):
            if j != i and j not in out:
                out.append(j)
                if len(out) == k:
                    break
    return out


def build_listening_lab(pack: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """从 300 词学习包生成听音选词、听句选义、听写三类离线训练数据。"""
    pack = dict(pack or build_launch_pack_v181())
    cards = pack["cards"]
    n = len(cards)
    items = []
    for i, c in enumerate(cards):
        opts = _option_indexes(i, n, 3)
        # 听音选词：英文选项打乱顺序，答案位置记录在 answer 字段
        word_opts = [cards[j]["w"] for j in opts] + [c["w"]]
        rot = i % 4
        word_opts = word_opts[rot:] + word_opts[:rot]
        word_answer = word_opts.index(c["w"])
        # 听句选义：中文译文选项
        zh_opts = [cards[j]["ex_zh"] for j in opts] + [c["ex_zh"]]
        rot2 = (i + 1) % 4
        zh_opts = zh_opts[rot2:] + zh_opts[:rot2]
        zh_answer = zh_opts.index(c["ex_zh"])
        items.append({
            "id": f"L{i + 1:03d}",
            "word": c["w"],
            "zh": c["zh"],
            "band": c["band"],
            "sentence": c["ex"],
            "sentence_zh": c["ex_zh"],
            "listen_word": {"prompt": "听单词，选出你听到的英文词", "speak_text": c["w"],
                            "options": word_opts, "answer": word_answer},
            "listen_sentence": {"prompt": "听句子，选出最接近的中文意思", "speak_text": c["ex"],
                                "options": zh_opts, "answer": zh_answer},
            "dictation": {"prompt": "听单词，写出正确拼写", "speak_text": c["w"], "answer": c["w"],
                          "letter_count": len(c["w"]), "hint": c["w"][0] + "_" * (len(c["w"]) - 1),
                          "meaning_zh": c["zh"], "example": c["ex"]},
        })
    return {
        "schema": "cijie-listening-lab-1.0",
        "version": __version__,
        "source_pack_version": pack.get("version"),
        "item_count": len(items),
        "modes": ["listen_word", "listen_sentence", "dictation"],
        "audio_policy": {
            "engine": "device_speechSynthesis_only",
            "bundled_audio_files": 0,
            "rights_status": "no_bundled_audio; device TTS voice availability and quality vary by browser/OS",
            "not_pronunciation_assessment": True,
        },
        "items": items,
    }


def summarize_stage_progress(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """汇总学段路径离线应用的本机匿名练习记录（不含真实学生身份）。"""
    st = dict(state or {})
    stage_code = st.get("stage") or "primary_mid"
    try:
        stage = stage_path(stage_code)
    except KeyError:
        stage_code = "primary_mid"
        stage = stage_path(stage_code)
    modes = ("listen_word", "listen_sentence", "dictation")
    raw = st.get("modes") if isinstance(st.get("modes"), Mapping) else {}
    per_mode = {}
    total_a = total_c = 0
    for m in modes:
        d = raw.get(m) if isinstance(raw.get(m), Mapping) else {}
        a = max(0, int(d.get("attempts") or 0))
        c = min(a, max(0, int(d.get("correct") or 0)))
        total_a += a; total_c += c
        per_mode[m] = {"attempts": a, "correct": c, "accuracy_pct": round(c / a * 100, 1) if a else None}
    acc = round(total_c / total_a * 100, 1) if total_a else None
    if total_a < 10:
        next_step = "先完成 10 次听音练习，建立本学段听辨基线。"
    elif per_mode["dictation"]["attempts"] >= 3 and (per_mode["dictation"]["accuracy_pct"] or 0) < 70:
        next_step = "听写正确率偏低：先回到拼读提示和错词本，隔天再听写一次。"
    elif acc is not None and acc < 80:
        next_step = "继续本周主题，重点复听错题并朗读例句。"
    else:
        next_step = "按 12 周计划进入下一周主题，并完成本周输出任务。"
    return {
        "schema": STAGE_PROGRESS_SCHEMA,
        "version": __version__,
        "stage": stage_code,
        "stage_name": stage["name_zh"],
        "modes": per_mode,
        "total_attempts": total_a,
        "total_correct": total_c,
        "accuracy_pct": acc,
        "writing_checks": int((st.get("writing") or {}).get("checks_done") or 0),
        "next_step": next_step,
        "not_standardized_assessment": True,
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def build_stage_pack_v182() -> Dict[str, Any]:
    """构建 v1.82 离线学段与听说训练包（供 HTML 应用与审计使用）。"""
    pack181 = build_launch_pack_v181()
    lab = build_listening_lab(pack181)
    plans = {s["code"]: build_stage_plan(s["code"]) for s in STAGE_PATHS}
    return {
        "schema": STAGE_PACK_SCHEMA,
        "version": __version__,
        "app_schema": STAGE_APP_SCHEMA,
        "kind": "stage_paths_and_listening_v182",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "calibrated": False,
        "not_official_curriculum": True,
        "boundary": BOUNDARY,
        "source_pack_version": pack181["version"],
        "source_cards": len(pack181["cards"]),
        "stage_paths": stage_paths(),
        "stage_plans": plans,
        "listening_lab": lab,
        "phonics_support": [dict(x) for x in PHONICS_SUPPORT],
        "writing_progression": [dict(x) for x in WRITING_PROGRESSION],
    }