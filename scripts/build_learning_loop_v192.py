# -*- coding: utf-8 -*-
"""构建 v1.92 学习应用 6.2：三层词量口径、三线定位、学制/起点路径与词性/词序治理面板。"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import cijie  # noqa: E402
from build_learning_loop_v188 import make_icon, png_size  # noqa: E402
from cijie.learning_loop_v192 import (  # noqa: E402
    PWA_POLICY_V192,
    build_learning_pack_v192,
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def volume_panel_html(volume: dict) -> str:
    rows = []
    for s in volume["stages"]:
        rows.append(
            f"<tr><td>{s['name_zh']}</td><td>{s['total_words']}</td>"
            f"<td>{s['cumulative_words_if_core_only']}</td><td>{s['cumulative_words']}</td>"
            f"<td>{s['function_words_cumulative']}</td><td><b>{s['total_equivalent_words']}</b></td>"
            f"<td>{s['mastery_adjusted_target']['stable_content_words_target']}</td>"
            f"<td>{s['week_words']}</td><td>{s['weeks']}</td><td>{s['school_weeks_reference']}</td>"
            f"<td>{s['sync_week_words']}</td><td>{s['daily_minutes']}</td>"
            f"<td>{s['school_grades_default'][0]}–{s['school_grades_default'][-1]}</td>"
            f"<td>{s['school_grades_third_grade_start'][0]}–{s['school_grades_third_grade_start'][-1]}</td>"
            f"<td>{s['position_label']}</td></tr>"
        )
    table = (
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>新内容词</th><th>仅基础段累计</th><th>内容词累计</th>'
        '<th>功能词累计</th><th>等效总词目</th><th>稳定掌握目标</th>'
        '<th>每周</th><th>学习周</th><th>学校同步周</th><th>同步周词量</th><th>每天分钟</th>'
        '<th>默认年级</th><th>三年级起点</th><th align="left">三线定位</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></div>"
    )
    counting = "".join(f"<li>{x}</li>" for x in volume.get("counting_layers") or [])
    names = {x["stage"]: x["name_zh"] for x in volume["stages"]}
    school = "".join(
        f"<li><b>{v['name_zh']}</b>：{v['note']}（同步周参考："
        + "、".join(f"{names.get(k, k)} {n} 周" for k, n in v["school_weeks"].items())
        + "）</li>"
        for k, v in (volume.get("school_systems") or {}).items()
    )
    paths = "".join(
        f"<li><b>{p['name_zh']}</b>（{p['system']} / {p['start_stage']}）："
        f"小学出口 {p['primary_exit_content_words']} 内容词 ≈ {p['primary_exit_total_equivalent_words']} 等效总词目；"
        f"后续完整路径按初中→高中→大学四级→大学六级推进。{p['note']}</li>"
        for p in volume.get("grade_pathways") or []
    )
    positions = "".join(
        f"<li><b>{v['label']}</b>（{v['standard_reference']}）：项目 {v['project_content_words']} 内容词 ≈ {v['project_total_equivalent_words']} 等效总词目，{v['position']}。</li>"
        for k, v in (volume.get("attainment_positions") or {}).items()
    )
    mastery = volume.get("mastery_policy") or {}
    pos_pol_raw = volume.get("pos_balance_policy") or {}
    pos_pol = {"note": pos_pol_raw.get("actual_note", "") + " " + (pos_pol_raw.get("primary_low") or {}).get("note", "")}
    order_pol = volume.get("ordering_policy") or {}
    wl = (volume.get("pace_policy") or {}).get("weekly_load_policy") or {}
    fn = volume.get("function_word_inventory") or {}
    ph = volume.get("phrase_inventory") or {}
    pos_rows = "".join(
        f"<tr><td>{s['name_zh']}</td><td>{s['total_words']}</td>"
        f"<td>{s.get('pos_pct', {}).get('noun', 0)}%</td><td>{s.get('pos_pct', {}).get('verb', 0)}%</td>"
        f"<td>{s.get('pos_pct', {}).get('adj', 0)}%</td><td>{s.get('pos_pct', {}).get('adv', 0)}%</td>"
        f"<td>{s.get('first_week_pos_count', 0)}（{', '.join(s.get('first_week_pos', []))}）</td>"
        f"<td>{s.get('phrases_in_stage', 0)}</td><td>{s.get('unique_phrases_in_stage', 0)}</td></tr>"
        for s in volume["stages"]
    )
    pos_table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">学段</th><th>内容词</th><th>名词</th><th>动词</th><th>形容词</th><th>副词</th>'
        '<th>首周词性（种数）</th><th>本学段短语卡</th><th>去重短语</th></tr></thead><tbody>'
        + pos_rows + "</tbody></table>"
    )
    labels = "；".join(f"{k} → {v['name_zh']}（{v['role']}）" for k, v in volume["track_labels"].items())
    milestones = []
    for s in volume["stages"]:
        ms = "；".join(
            f"{m['label']}（第 {m['stage_week']} 周，累计 {m.get('cumulative_words', '')} 内容词 / ≈{m.get('cumulative_total_equivalent_words', '')} 总词目）"
            for m in s.get("milestones") or []
        )
        milestones.append(f"<li><b>{s['name_zh']}</b>：{ms}</li>")
    opt = "".join(
        f"<li><b>{b['name_zh']}</b>：{b['note']}</li>" for b in volume.get("optional_branches") or []
    )
    presets = "".join(
        f"<tr><td>{p['preset']}</td><td>{p['preset_total_words']}</td>"
        f"<td>{p['eligible_content_words']}</td><td>{p.get('function_and_closed_words', 0)}</td>"
        f"<td>{p.get('other_filtered_words', 0)}</td><td><b>{p.get('total_equivalent_words', 0)}</b></td></tr>"
        for p in volume.get("preset_accounting") or []
    )
    preset_table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        '<thead><tr><th align="left">累计预设</th><th>预设总词目</th><th>可入课内容词</th>'
        '<th>功能词/封闭类</th><th>其他被过滤词</th><th>等效总词目</th></tr></thead><tbody>'
        + presets + "</tbody></table>"
    )
    bench_items = []
    for b in volume["benchmarks"]:
        bench_items.append(
            f"<li><b>{b['label']}</b>：{b['range'][0]:,}–{b['range'][1]:,} 词量级。"
            f"{b.get('note', '')} {b.get('position', '')}</li>"
        )
    align = volume["preset_alignment"]
    c4 = align['cet4_vs_cet4_core']; c6 = align['cet6_vs_cet6_core']; c6c4 = align['cet6_vs_cet4_core']
    pa = (
        f"小学高阶段累计 {align['primary_high_vs_primary_core']['prefix_words']} 内容词中，"
        f"{align['primary_high_vs_primary_core']['overlap_all']} 词落在 primary_core 预设（{align['primary_high_vs_primary_core']['overlap_all_pct']}%）；"
        f"初中累计与 junior_core 直接重合 {align['junior_vs_junior_core']['overlap_all']}/{align['junior_vs_junior_core']['prefix_words']} 词"
        f"（该预设过滤后内容词被课程 100% 覆盖）；"
        f"高中累计与 senior_core 直接重合 {align['senior_vs_senior_core']['overlap_all']}/{align['senior_vs_senior_core']['prefix_words']} 词，"
        f"并且 100% 落在 senior_elective 预设内；"
        f"大学四级累计 {c4['prefix_words']} 内容词落在 cet4_core 预设（{c4['overlap_all_pct']}%），覆盖其过滤后可入课池 {c4['eligible_coverage_pct']}%；"
        f"大学六级累计 {c6['prefix_words']} 内容词落在 cet6_core 预设（{c6['overlap_all_pct']}%），覆盖其过滤后可入课池 {c6['eligible_coverage_pct']}%；"
        f"六级累计对 cet4_core 可入课池覆盖 {c6c4['eligible_coverage_pct']}%。"
    )
    filt = volume["filter_policy"]
    pace = volume["pace_policy"]
    return (
        "<h3>三层词量口径</h3><ul>" + counting + "</ul>"
        "<h3>三线定位（达标参考 / 拓展满配 / 项目拔高）</h3><ul>" + positions + "</ul>"
        "<h3>学制与起点路径（六三制 / 五四制 × 一年级 / 三年级起点）</h3><ul>" + paths + "</ul>"
        "<h3>基础段 / 提升段口径</h3><p class=\"muted\">"
        + labels + "。" + volume["completion_note"] + " 完整累计是“基础段+提升段”都完成后的路径目标；仅基础段累计远低于学段目标。</p>"
        + table
        + "<h3>八学段词量、等效总词目与词性/短语结构</h3>"
        + pos_table
        + "<p class=\"muted\"><b>词性治理：</b>" + pos_pol.get("note", "") + " <b>排序治理：</b>" + order_pol.get("note", "") + "</p>"
        + "<h3>稳定掌握目标</h3><p class=\"muted\">" + mastery.get("note", "") + "</p>"
        + "<h3>学段里程碑</h3><ul>" + "".join(milestones) + "</ul>"
        + ('<h3>可选分支</h3><ul>' + opt + "</ul>" if opt else "")
        + "<h3>学校同步节奏与每周负荷</h3><p class=\"muted\">" + pace["note"] + " " + wl.get("note", "") + "</p><ul>" + school + "</ul>"
        + "<p class=\"muted\">各学段按六三制学校约 36 周/学年折算："
        + "；".join(f"{s['name_zh']} 约 {s['school_weeks_reference']} 周 / 每周 {s['sync_week_words']} 词" for s in volume["stages"]) + "。</p>"
        + "<h3>11 档自有累计预设口径换算</h3>" + preset_table
        + '<p class="muted">预设总词目含功能词、数词、专名、屈折形式与高敏感词；可入课内容词才是课程选词池。等效总词目 = 可入课内容词 + 功能词/封闭类基础词，用于与课标/四六级总词目量级对照，不等同官方词表。</p>'
        + "<h3>课标量级对照（仅作对照，不是官方词表覆盖声明）</h3><ul>" + "".join(bench_items) + "</ul>"
        + "<h3>课程包与累计预设对齐</h3><p class=\"muted\">" + pa + "</p>"
        + "<h3>功能词与短语清单</h3><p class=\"muted\">累计功能词/封闭类基础词 "
        + str(fn.get("total_unique_words", 0)) + " 个（含 a/I 等单字母；不计入 5,600 内容词，但计入等效总词目）；累计短语卡 "
        + str(ph.get("total_phrase_entries", 0)) + " 条、去重短语 " + str(ph.get("unique_phrases", 0)) + " 条，单独计数。</p>"
        + "<p class=\"muted\">功能词示例（前 60 个）：" + "、".join(fn.get("sample_words", [])[:60]) + "。</p>"
        + '<h3>起点诊断边界</h3><p class="muted">' + volume["placement_policy"]["purpose"] + " " + volume["placement_policy"]["prerequisite_note"] + "</p>"
        + '<h3>四六级官方词表口径</h3><p class="muted">' + volume["official_cet_note"] + "</p>"
        + "<h3>新词配额过滤口径</h3><p class=\"muted\">"
        + f"不计入新词配额：功能词/数词/代词/限定词/介词/连词/助动词/缩写（{len(filt['excluded_pos'])} 类）、"
        + f"封闭类副词与应答词（{len(filt['excluded_closed_class_words'])} 个）、"
        + f"专名/缩写/屈折词条（{', '.join(filt['excluded_entry_types'])}）、"
        + f"不规则屈折形式（{filt['irregular_forms_blocked']} 个）与高/中敏感内容词。"
        + "功能词由每周句型、词境读本与短语承担，不占新词配额；功能词清单已单列，计入等效总词目。</p>"
        + "<p class=\"muted\">边界：词表来自项目自有词库与原创累计预设；全部为 synthetic=true / human_review=false，"
          "仍待真人教师复核与真实学生试点；不宣称提分或绝对零法律风险。</p>"
    )


def build_pwa(built_html: str, pwa_dir: Path) -> dict:
    inject = ('<link rel="manifest" href="manifest.webmanifest">\n'
              '<meta name="theme-color" content="#0f5c5c">\n'
              '<link rel="apple-touch-icon" href="icons/icon-192.png">\n')
    if "</head>" not in built_html:
        raise SystemExit("html missing </head>")
    index_html = built_html.replace("</head>", inject + "</head>", 1)
    write(pwa_dir / "index.html", index_html)

    manifest = {
        "name": PWA_POLICY_V192["name"],
        "short_name": PWA_POLICY_V192["short_name"],
        "description": "词阶 CiJie 原创英语分级学习离线应用（synthetic=true / human_review=false；不是官方课标或标准化测评）",
        "id": "./",
        "start_url": PWA_POLICY_V192["start_url"],
        "scope": PWA_POLICY_V192["scope"],
        "display": PWA_POLICY_V192["display"],
        "orientation": PWA_POLICY_V192["orientation"],
        "theme_color": PWA_POLICY_V192["theme_color"],
        "background_color": PWA_POLICY_V192["background_color"],
        "lang": PWA_POLICY_V192["lang"],
        "icons": PWA_POLICY_V192["icons"],
    }
    write(pwa_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    cache_name = PWA_POLICY_V192["cache_name"]
    sw = f'''/* 词阶 CiJie PWA Service Worker v{cijie.__version__}（项目原创，无第三方脚本） */
const CACHE_NAME = "{cache_name}";
const ASSETS = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"];

self.addEventListener("install", (event) => {{
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener("activate", (event) => {{
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(
      keys.filter((k) => k.startsWith("cijie-pwa-") && k !== CACHE_NAME).map((k) => caches.delete(k))
    )).then(() => self.clients.claim())
  );
}});

self.addEventListener("fetch", (event) => {{
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(
    caches.match(req).then((hit) => {{
      if (hit) return hit;
      return fetch(req).then((res) => {{
        if (res && res.ok && url.origin === self.location.origin) {{
          const copy = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {{}});
        }}
        return res;
      }}).catch(() => {{
        if (req.mode === "navigate") return caches.match("./index.html");
        return new Response("离线状态下该资源不可用。", {{ status: 503, headers: {{ "Content-Type": "text/plain; charset=utf-8" }} }});
      }});
    }})
  );
}});
'''
    write(pwa_dir / "sw.js", sw)
    icon192 = pwa_dir / "icons" / "icon-192.png"
    icon512 = pwa_dir / "icons" / "icon-512.png"
    make_icon(icon192, 192)
    make_icon(icon512, 512)
    write(pwa_dir / "安装说明.txt", (
        "词阶 CiJie 学习应用 6.2（PWA 离线包）\n"
        "====================================\n"
        "1. 把整个 cijie-pwa-v1.92 文件夹放到任意 HTTPS 静态空间（或本机 localhost 静态服务器）。\n"
        "2. 用 Chrome / Edge 打开 index.html；地址栏出现“安装”图标，或菜单 → 安装应用。\n"
        "3. iPhone / iPad Safari：分享 → 添加到主屏幕。\n"
        "4. 安装后离线可用；学习记录只保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）。\n"
        "5. 换设备请在应用内“导出本机学习记录 JSON”，在新设备“导入学习记录”。\n\n"
        "边界：三层词量口径（内容词/等效总词目/稳定掌握）；synthetic=true / human_review=false；真实学生数据 0；随包音频 0；不是官方课标或标准化测评。\n"
    ))
    return {
        "dir": str(pwa_dir.relative_to(ROOT)).replace("\\", "/"),
        "index": str((pwa_dir / "index.html").relative_to(ROOT)).replace("\\", "/"),
        "index_sha256": sha256(pwa_dir / "index.html"),
        "index_bytes": (pwa_dir / "index.html").stat().st_size,
        "manifest_sha256": sha256(pwa_dir / "manifest.webmanifest"),
        "sw_sha256": sha256(pwa_dir / "sw.js"),
        "icons": {"192": {"sha256": sha256(icon192), "bytes": icon192.stat().st_size, "size": png_size(icon192)},
                  "512": {"sha256": sha256(icon512), "bytes": icon512.stat().st_size, "size": png_size(icon512)}},
        "manifest": manifest,
        "cache_name": cache_name,
        "precache": PWA_POLICY_V192["precache"],
    }


def main() -> int:
    pack = build_learning_pack_v192()
    if pack["version"] != cijie.__version__:
        raise SystemExit(f"learning pack version mismatch: {pack['version']} != {cijie.__version__}")
    reports = ROOT / "reports" / "v1.18"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v192.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")
    write(reports / "curriculum_volume_v192.json", json.dumps(pack["curriculum_volume_v192"], ensure_ascii=False, indent=2) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v192.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    if "<!--__VOLUME_PANEL__-->" not in html:
        raise SystemExit("template missing volume panel placeholder")
    volume = pack["curriculum_volume_v192"]
    html = html.replace("<!--__VOLUME_PANEL__-->", volume_panel_html(volume), 1)
    out_html = dist / "cijie-learning-loop-v1.92.html"
    write(out_html, html)

    pwa_dir = dist / "cijie-pwa-v1.92"
    pwa = build_pwa(html, pwa_dir)

    build = {
        "version": cijie.__version__,
        "kind": "learning_app_build_v192",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.92.html",
        "html_bytes": out_html.stat().st_size,
        "html_sha256": sha256(out_html),
        "schema": pack["schema"], "app_schema": pack["app_schema"],
        "stage_count": len(pack["stage_course_packs"]),
        "stages": list(pack["stage_course_packs"].keys()),
        "core_words_total": pack["course_summary"]["core_words_total"],
        "advanced_words_total": pack["course_summary"]["advanced_words_total"],
        "total_course_words": pack["course_summary"]["total_course_words"],
        "core_weeks_total": pack["course_summary"]["core_weeks_total"],
        "advanced_weeks_total": pack["course_summary"]["advanced_weeks_total"],
        "total_weeks": pack["course_summary"]["total_weeks"],
        "weekly_reader_rows": pack["course_summary"]["weekly_reader_rows"],
        "anchor_stories_unique": pack["course_summary"]["anchor_stories_unique"],
        "anchor_story_assignments": pack["course_summary"]["anchor_story_assignments"],
        "audio_manifest_rows": pack["audio_manifest_summary"]["rows"],
        "bundled_audio_files": 0,
        "storage_contract": pack["storage_contract"],
        "pwa_contract": pack["pwa_contract"],
        "pwa": pwa,
        "curriculum_volume": {
            "total_words": volume["total_words"],
            "total_equivalent_words": volume["total_equivalent_words"],
            "function_words_total_unique": volume["function_word_inventory"]["total_unique_words"],
            "phrase_entries_total": volume["phrase_inventory"]["total_phrase_entries"],
            "total_weeks": volume["total_weeks"],
            "preset_alignment": volume["preset_alignment"],
            "cumulative": volume["cumulative"],
            "cumulative_targets": [x["cumulative_words"] for x in volume["cumulative"]],
            "cumulative_total_equivalent_targets": [x["cumulative_total_equivalent_words"] for x in volume["cumulative"]],
            "stage_word_targets": {s["stage"]: s["total_words"] for s in volume["stages"]},
            "stage_equivalent_targets": {s["stage"]: s["total_equivalent_words"] for s in volume["stages"]},
            "grade_pathways": volume["grade_pathways"],
            "attainment_positions": volume["attainment_positions"],
            "mastery_policy": volume["mastery_policy"],
            "pos_balance_policy": volume["pos_balance_policy"],
            "ordering_policy": volume["ordering_policy"],
            "weekly_load_policy": volume["pace_policy"]["weekly_load_policy"],
            "weekly_load": volume["weekly_load"],
        },
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v192.json", json.dumps(build, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "version": cijie.__version__,
        "html": build["html_path"], "bytes": build["html_bytes"], "sha256": build["html_sha256"],
        "pwa_index_sha256": pwa["index_sha256"], "pwa_dir": pwa["dir"],
        "total_words": build["total_course_words"], "total_equivalent_words": volume["total_equivalent_words"],
        "total_weeks": build["total_weeks"], "readers": build["weekly_reader_rows"],
        "audio_rows": build["audio_manifest_rows"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
