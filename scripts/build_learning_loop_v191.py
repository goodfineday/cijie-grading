# -*- coding: utf-8 -*-
"""构建 v1.91 学习应用 6.1：八学段（新增 CET-4 / CET-6）课程包、累计预设对齐与词量口径面板。"""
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
from cijie.learning_loop_v191 import (  # noqa: E402
    PWA_POLICY_V191,
    STAGE_ORDER_V191,
    STAGE_SPECS_V191,
    build_learning_pack_v191,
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
            f"<td>{s['week_words']}</td><td>{s['weeks']}</td><td>{s['school_weeks_reference']}</td>"
            f"<td>{s['sync_week_words']}</td><td>{s['daily_minutes']}</td>"
            f"<td>{s['curriculum_range']}</td></tr>"
        )
    table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        "<thead><tr><th align=\"left\">学段</th><th>新词</th><th>仅基础段累计</th><th>完整累计</th>"
        "<th>每周</th><th>学习周</th><th>学校同步周</th><th>同步周词量</th><th>每天分钟</th>"
        "<th align=\"left\">定位</th></tr></thead><tbody>"
        + "".join(rows) + "</tbody></table>"
    )
    labels = "；".join(f"{k} → {v['name_zh']}（{v['role']}）" for k, v in volume["track_labels"].items())
    milestones = []
    for s in volume["stages"]:
        ms = "；".join(f"{m['label']}（第 {m['stage_week']} 周）" for m in s.get("milestones") or [])
        milestones.append(f"<li><b>{s['name_zh']}</b>：{ms}</li>")
    opt = "".join(
        f"<li><b>{b['name_zh']}</b>：{b['note']}</li>" for b in volume.get("optional_branches") or []
    )
    presets = "".join(
        f"<tr><td>{p['preset']}</td><td>{p['preset_total_words']}</td>"
        f"<td>{p['eligible_content_words']}</td><td>{p['filtered_out_words']}</td></tr>"
        for p in volume.get("preset_accounting") or []
    )
    preset_table = (
        '<table style="width:100%;border-collapse:collapse;font-size:13px">'
        "<thead><tr><th align=\"left\">累计预设</th><th>预设总词目</th><th>可入课内容词</th><th>被过滤词</th></tr></thead><tbody>"
        + presets + "</tbody></table>"
    )
    bench = "".join(
        f"<li><b>{b['label']}</b>：{b['range'][0]:,}–{b['range'][1]:,} 词量级。{b['note']}</li>"
        for b in volume["benchmarks"]
    )
    align = volume["preset_alignment"]
    c4 = align['cet4_vs_cet4_core']; c6 = align['cet6_vs_cet6_core']; c6c4 = align['cet6_vs_cet4_core']
    pa = (
        f"小学高阶段累计 {align['primary_high_vs_primary_core']['prefix_words']} 词中，"
        f"{align['primary_high_vs_primary_core']['overlap_all']} 词落在 primary_core 预设（{align['primary_high_vs_primary_core']['overlap_all_pct']}%）；"
        f"初中累计与 junior_core 直接重合 {align['junior_vs_junior_core']['overlap_all']}/{align['junior_vs_junior_core']['prefix_words']} 词"
        f"（该预设过滤后内容词被课程 100% 覆盖）；"
        f"高中累计与 senior_core 直接重合 {align['senior_vs_senior_core']['overlap_all']}/{align['senior_vs_senior_core']['prefix_words']} 词，"
        f"并且 100% 落在 senior_elective 预设内；"
        f"大学四级累计 {c4['prefix_words']} 词落在 cet4_core 预设（{c4['overlap_all_pct']}%），覆盖其过滤后可入课池 {c4['eligible_coverage_pct']}%；"
        f"大学六级累计 {c6['prefix_words']} 词落在 cet6_core 预设（{c6['overlap_all_pct']}%），覆盖其过滤后可入课池 {c6['eligible_coverage_pct']}%；"
        f"六级累计对 cet4_core 可入课池覆盖 {c6c4['eligible_coverage_pct']}%（v1.91 已把剩余 CET-4 词优先补入 CET-6）。"
    )
    filt = volume["filter_policy"]
    pace = volume["pace_policy"]
    return (
        '<h3>基础段 / 提升段口径</h3><p class="muted">'
        + labels + "。" + volume["completion_note"] + " 完整累计是“基础段+提升段”都完成后的路径目标；仅基础段累计远低于学段目标。</p>"
        + table
        + '<h3>学段里程碑</h3><ul>' + "".join(milestones) + "</ul>"
        + ('<h3>可选分支</h3><ul>' + opt + "</ul>" if opt else "")
        + '<h3>学校同步节奏折算</h3><p class="muted">' + pace["note"] + " 各学段按学校约 36 周/学年折算："
          + "；".join(f"{s['name_zh']} 约 {s['school_weeks_reference']} 周 / 每周 {s['sync_week_words']} 词" for s in volume["stages"]) + "。</p>"
        + '<h3>11 档自有累计预设口径换算</h3>' + preset_table
          + '<p class="muted">预设总词目含功能词、数词、专名、屈折形式与高敏感词；可入课内容词才是课程选词池。因此本项目的 5,600 不能与官方大纲或教材总词目直接等同。</p>'
        + "<h3>课标量级对照（仅作对照，不是官方词表覆盖声明）</h3><ul>" + bench + "</ul>"
        + "<h3>课程包与累计预设对齐</h3><p class=\"muted\">" + pa + "</p>"
        + '<h3>起点诊断边界</h3><p class="muted">' + volume["placement_policy"]["purpose"] + " " + volume["placement_policy"]["prerequisite_note"] + "</p>"
        + '<h3>四六级官方词表口径</h3><p class="muted">' + volume["official_cet_note"] + "</p>"
        + "<h3>新词配额过滤口径</h3><p class=\"muted\">"
        + f"不计入新词配额：功能词/数词/代词/限定词/介词/连词/助动词/缩写（{len(filt['excluded_pos'])} 类）、"
        + f"封闭类副词与应答词（{len(filt['excluded_closed_class_words'])} 个）、"
        + f"专名/缩写/屈折词条（{', '.join(filt['excluded_entry_types'])}）、"
        + f"不规则屈折形式（{filt['irregular_forms_blocked']} 个）与高/中敏感内容词。"
        + "功能词由每周句型与词境读本承担，不占新词配额。</p>"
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
        "name": PWA_POLICY_V191["name"],
        "short_name": PWA_POLICY_V191["short_name"],
        "description": "词阶 CiJie 原创英语分级学习离线应用（synthetic=true / human_review=false；不是官方课标或标准化测评）",
        "id": "./",
        "start_url": PWA_POLICY_V191["start_url"],
        "scope": PWA_POLICY_V191["scope"],
        "display": PWA_POLICY_V191["display"],
        "orientation": PWA_POLICY_V191["orientation"],
        "theme_color": PWA_POLICY_V191["theme_color"],
        "background_color": PWA_POLICY_V191["background_color"],
        "lang": PWA_POLICY_V191["lang"],
        "icons": PWA_POLICY_V191["icons"],
    }
    write(pwa_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    cache_name = PWA_POLICY_V191["cache_name"]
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
        "词阶 CiJie 学习应用 6.1（PWA 离线包）\n"
        "====================================\n"
        "1. 把整个 cijie-pwa-v1.91 文件夹放到任意 HTTPS 静态空间（或本机 localhost 静态服务器）。\n"
        "2. 用 Chrome / Edge 打开 index.html；地址栏出现“安装”图标，或菜单 → 安装应用。\n"
        "3. iPhone / iPad Safari：分享 → 添加到主屏幕。\n"
        "4. 安装后离线可用；学习记录只保存在本机浏览器（localStorage + IndexedDB + 最近 5 份自动快照）。\n"
        "5. 换设备请在应用内“导出本机学习记录 JSON”，在新设备“导入学习记录”。\n\n"
        "边界：synthetic=true / human_review=false；真实学生数据 0；随包音频 0；不是官方课标或标准化测评。\n"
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
        "precache": PWA_POLICY_V191["precache"],
    }


def main() -> int:
    pack = build_learning_pack_v191()
    if pack["version"] != cijie.__version__:
        raise SystemExit(f"learning pack version mismatch: {pack['version']} != {cijie.__version__}")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v191.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")
    write(reports / "curriculum_volume_v191.json", json.dumps(pack["curriculum_volume_v191"], ensure_ascii=False, indent=2) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v191.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    if "<!--__VOLUME_PANEL__-->" not in html:
        raise SystemExit("template missing volume panel placeholder")
    html = html.replace("<!--__VOLUME_PANEL__-->", volume_panel_html(pack["curriculum_volume_v191"]), 1)
    out_html = dist / "cijie-learning-loop-v1.91.html"
    write(out_html, html)

    pwa_dir = dist / "cijie-pwa-v1.91"
    pwa = build_pwa(html, pwa_dir)

    build = {
        "version": cijie.__version__,
        "kind": "learning_app_build_v191",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.91.html",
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
            "total_words": pack["curriculum_volume_v191"]["total_words"],
            "total_weeks": pack["curriculum_volume_v191"]["total_weeks"],
            "preset_alignment": pack["curriculum_volume_v191"]["preset_alignment"],
            "stage_word_targets": {s["stage"]: s["total_words"] for s in pack["curriculum_volume_v191"]["stages"]},
        },
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v191.json", json.dumps(build, ensure_ascii=False, indent=2) + "\n")
    # 构建摘要打印，便于发布脚本收集
    print(json.dumps({
        "version": cijie.__version__,
        "html": build["html_path"], "bytes": build["html_bytes"], "sha256": build["html_sha256"],
        "pwa_index_sha256": pwa["index_sha256"], "pwa_dir": pwa["dir"],
        "total_words": build["total_course_words"], "total_weeks": build["total_weeks"],
        "readers": build["weekly_reader_rows"], "audio_rows": build["audio_manifest_rows"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())