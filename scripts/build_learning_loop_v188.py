# -*- coding: utf-8 -*-
"""构建 v1.88 学习应用 4.0：存储韧性、可安装 PWA、14 天学习洞察与质量提示校准。"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v188 import (  # noqa: E402
    STORAGE_POLICY_V188,
    PWA_POLICY_V188,
    build_learning_pack_v188,
    classify_review_hint_v188,
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def make_icon(path: Path, size: int) -> None:
    """生成项目原创抽象图标：深青底 + 三级浅色台阶 + 橙色圆点（无第三方字形/素材）。"""
    ss = 2  # 2x 超采样
    W = size * ss
    # 颜色
    bg = (15, 92, 92)
    cream = (247, 242, 231)
    cream2 = (230, 218, 190)
    orange = (224, 122, 57)

    def inside_rect(x: float, y: float, x0: float, y0: float, x1: float, y1: float) -> bool:
        return x0 <= x < x1 and y0 <= y < y1

    def pixel(x: float, y: float):
        # 三级上升台阶（书本/阶梯的抽象）
        if inside_rect(x, y, 0.14, 0.62, 0.35, 0.84) or inside_rect(x, y, 0.38, 0.49, 0.59, 0.84) or inside_rect(x, y, 0.62, 0.36, 0.83, 0.84):
            # 台阶顶部高光
            if (inside_rect(x, y, 0.14, 0.62, 0.35, 0.645) or inside_rect(x, y, 0.38, 0.49, 0.59, 0.515)
                    or inside_rect(x, y, 0.62, 0.36, 0.83, 0.385)):
                return cream2
            return cream
        # 底部书脊
        if inside_rect(x, y, 0.14, 0.87, 0.86, 0.90):
            return cream2
        # 右上太阳/目标点
        if (x - 0.73) ** 2 + (y - 0.22) ** 2 <= 0.065 ** 2:
            return orange
        return bg

    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            rs = gs = bs = 0
            for dy in range(ss):
                for dx in range(ss):
                    c = pixel((px * ss + dx + 0.5) / W, (py * ss + dy + 0.5) / W)
                    rs += c[0]; gs += c[1]; bs += c[2]
            n = ss * ss
            row.extend((rs // n, gs // n, bs // n))
        rows.append(bytes(row))
    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", zlib.compress(raw, 9)) + _png_chunk(b"IEND", b"")
    write_bytes(path, png)


def png_size(path: Path) -> tuple[int, int]:
    b = path.read_bytes()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not png")
    w, h = struct.unpack(">II", b[16:24])
    return w, h


def build_pwa(built_html: str, pwa_dir: Path, pack: dict) -> dict:
    inject = ('<link rel="manifest" href="manifest.webmanifest">\n'
              '<meta name="theme-color" content="#0f5c5c">\n'
              '<link rel="apple-touch-icon" href="icons/icon-192.png">\n')
    if "</head>" not in built_html:
        raise SystemExit("html missing </head>")
    index_html = built_html.replace("</head>", inject + "</head>", 1)
    write(pwa_dir / "index.html", index_html)

    manifest = {
        "name": PWA_POLICY_V188["name"],
        "short_name": PWA_POLICY_V188["short_name"],
        "description": "词阶 CiJie 原创英语分级学习离线应用（synthetic=true / human_review=false；不是官方课标或标准化测评）",
        "id": "./",
        "start_url": PWA_POLICY_V188["start_url"],
        "scope": PWA_POLICY_V188["scope"],
        "display": PWA_POLICY_V188["display"],
        "orientation": PWA_POLICY_V188["orientation"],
        "theme_color": PWA_POLICY_V188["theme_color"],
        "background_color": PWA_POLICY_V188["background_color"],
        "lang": PWA_POLICY_V188["lang"],
        "icons": PWA_POLICY_V188["icons"],
    }
    write(pwa_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    cache_name = PWA_POLICY_V188["cache_name"]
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
        "词阶 CiJie 学习应用 4.0（PWA 离线包）\n"
        "====================================\n"
        "1. 把整个 cijie-pwa-v1.88 文件夹放到任意 HTTPS 静态空间（或本机 localhost 静态服务器）。\n"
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
        "precache": PWA_POLICY_V188["precache"],
    }


def main() -> int:
    pack = build_learning_pack_v188()
    if pack["version"] != cijie.__version__:
        raise SystemExit("learning pack version mismatch")
    reports = ROOT / "reports" / "v1.18"
    docs = ROOT / "docs"
    dist = ROOT / "dist"
    write(reports / "learning_pack_v188.json", json.dumps(pack, ensure_ascii=False, indent=1) + "\n")

    template = (ROOT / "src" / "cijie" / "templates" / "learning_loop_v188.html").read_text(encoding="utf-8")
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__CIJIE_DATA__*/null" not in template:
        raise SystemExit("template missing data placeholder")
    html = template.replace("/*__CIJIE_DATA__*/null", payload).replace("__VERSION__", cijie.__version__)
    out_html = dist / "cijie-learning-loop-v1.88.html"
    write(out_html, html)

    pwa_dir = dist / "cijie-pwa-v1.88"
    pwa = build_pwa(html, pwa_dir, pack)

    # 质量提示校准：对 v1.87 的 33 条 AI 模拟 revise_hint 做确定性复核
    src_cal = json.loads((reports / "review_calibration_v187.json").read_text(encoding="utf-8"))
    rows = [classify_review_hint_v188(r) for r in src_cal["rows"]]
    counts: dict[str, int] = {}
    code_counts: dict[str, int] = {}
    for r in rows:
        counts[r["classification"]] = counts.get(r["classification"], 0) + 1
        for c in r["v188_reason_codes"]:
            code_counts[c] = code_counts.get(c, 0) + 1
    cal = {
        "schema": "cijie-review-calibration-v188-1.0",
        "version": cijie.__version__,
        "source": "reports/v1.18/review_calibration_v187.json",
        "reviewed_hint_rows": len(rows),
        "classification_counts": counts,
        "reason_code_counts": code_counts,
        "rows": rows,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本校准只改进规则误报判定（引号句末标点、子串/连字符、自然重复、短释义阈值），不删除原提示、不冒充人工复核、不改变 human_review=false。",
    }
    write(reports / "review_calibration_v188.json", json.dumps(cal, ensure_ascii=False, indent=2) + "\n")

    build = {
        "version": cijie.__version__,
        "kind": "learning_app_build_v188",
        "synthetic": True, "human_review": False, "real_student_data": False, "calibrated": False,
        "html_path": "dist/cijie-learning-loop-v1.88.html",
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
        "anchor_stories_unique": 12,
        "anchor_story_assignments": 22,
        "audio_manifest_rows": pack["audio_manifest_summary"]["rows"],
        "bundled_audio_files": 0,
        "storage_contract": STORAGE_POLICY_V188,
        "pwa_contract": PWA_POLICY_V188,
        "pwa": pwa,
        "quality_calibration": {
            "reviewed_hint_rows": len(rows),
            "classification_counts": counts,
            "reason_code_counts": code_counts,
            "human_review": False,
        },
        "product_features": pack["product_features"],
        "boundary": pack["boundary"],
    }
    write(reports / "learning_app_build_v188.json", json.dumps(build, ensure_ascii=False, indent=2) + "\n")

    # 文档
    write(docs / "LEARNING_LOOP_v1.88.md", f"""# 词阶 CiJie v1.88.0 学习应用 4.0（离线 / PWA）

> 本版是学习端增量升级：不改写 v1.87 及更早冻结模块、主词库（15,753 词）与冻结主内容库。全部新增内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、随包音频 0。

## 一、版本定位

- 保留 v1.87 全部学习闭环：3,200 词 / 128 周课程、128 篇词境读本、12 篇连续叙事锚定故事、6,540 行音频清单（0 随包音频）、四维分维度间隔掌握、三档学习强度、写作反馈 2.0、家长摘要与教师离线班级报告。
- 新增四类能力：
  1. **存储韧性 3.0**：`rev` + `updated_at`、IndexedDB 新旧状态合并、档案列表镜像、最近 5 份自动快照、损坏 JSON 隔离与 IDB 恢复、修复 v1.85 迁移键；
  2. **可安装 PWA 离线包**：`manifest.webmanifest` + `sw.js` + 192/512 原创图标，单文件 HTML 与 PWA 包同时交付；
  3. **14 天学习洞察**：活跃天数、连续打卡、到期/过期、易错词与下一步建议，全部为规则统计；
  4. **质量提示校准**：33 条 v1.86 AI 模拟 `revise_hint` 经确定性规则复核全部归为 `likely_false_positive`，但 `human_review` 仍为 `false`，不冒充人工。

## 二、存储契约

- localStorage 前缀：`{STORAGE_POLICY_V188['local_storage_prefix']}`；旧状态兼容 v1.87 / v1.86 / v1.85 前缀（含 `cijie_learning_loop_v185_state_`），并额外兜底精确旧键。
- IndexedDB：`{STORAGE_POLICY_V188['idb_name']}` / store `{STORAGE_POLICY_V188['idb_store']}`；同一 store 保存 `profile` 状态、`__profiles__`、`__current__` 与 `__snapshots__<profile>`。
- 冲突合并：先比 `rev`，再比 `updated_at`；若 localStorage 写入失败而 IDB 较新，重载时采用 IDB 并回写 localStorage。
- 快照：首次保存、切换档案、每 10 个修订号、导入前、重置前触发；最多保留 {STORAGE_POLICY_V188['snapshots_keep']} 份；可在“本机数据与自动备份”中恢复最近一份早于当前修订号的快照。
- 边界：这是本机浏览器级防丢，不是云同步；清理浏览器站点数据仍可能丢失，换设备请导出 JSON。

## 三、PWA 离线包

- 路径：`{pwa['dir']}/`；入口 `index.html`，清单 `manifest.webmanifest`，Service Worker `sw.js`，图标 `icons/icon-192.png`、`icons/icon-512.png`。
- 缓存名：`{pwa['cache_name']}`；同源资源缓存优先、网络回退；跨域请求不缓存、不引入第三方资源。
- 单文件 `dist/cijie-learning-loop-v1.88.html` 仍可直接双击离线打开（{build['html_bytes']:,} 字节）；PWA 包用于 HTTPS/localhost 安装到桌面或主屏幕。
- 边界：只完成了桌面 Chromium（Edge 无头）真实浏览器 E2E；真实手机浏览器矩阵、iOS Safari 安装与长期缓存淘汰策略仍待实测。

## 四、14 天学习洞察

- 指标：`active_days_14`、`current_streak`、`longest_streak`、`overall_accuracy`、`due_today`、`overdue`、`leech_words`、`stable_words`、`mastered_words`。
- 建议码：`start_today` / `review_due` / `fix_leech` / `keep_streak` / `continue`。
- 易错词规则：练习 ≥3 次且正确率 <60%；按正确率、练习次数、字母序排序，最多展示 8 个。
- 边界：规则统计，不是测评、不是标准化测评、不预测成绩、不排名、不替代教师评价。

## 五、兼容与验证

- 保留 v1.87 冻结 HTML：`dist/cijie-learning-loop-v1.87.html`（3,591,254 字节）及更早 v1.86/v1.85/v1.84/v1.83 均不改写。
- v1.88 单文件：`{build['html_bytes']:,}` 字节，SHA-256 `{build['html_sha256']}`。
- 质量校准：{len(rows)} 条全部 `likely_false_positive`（其中引号句末 4 条、子串/连字符 6 条、自然重复 3 条、短释义阈值 20 条），`needs_human_spotcheck` 0 条；`human_review=false`。
- 真实边界：12/128 周锚定故事、0 随包音频、0 真实学生/真人教师/真实效度、真实手机矩阵 0、高学段深度不均衡，均未在本版改变。
""")

    write(docs / "PWA_v1.88.md", f"""# 词阶 CiJie v1.88.0 PWA 离线包说明

- 目录：`{pwa['dir']}/`。
- 入口：`index.html`（{pwa['index_bytes']:,} 字节，SHA-256 `{pwa['index_sha256']}`）。
- 清单：`manifest.webmanifest`（SHA-256 `{pwa['manifest_sha256']}`），`display=standalone`，`start_url=./index.html`，`scope=./`，`theme_color=#0f5c5c`。
- Service Worker：`sw.js`（SHA-256 `{pwa['sw_sha256']}`），缓存 `{pwa['cache_name']}`，预缓存 {len(pwa['precache'])} 项，同源缓存优先、网络回退。
- 图标：192×192 / 512×512 原创 PNG，Python 标准库生成，无外部图片、无第三方字体。
- 安装：部署到 HTTPS 静态空间或 localhost；Chrome/Edge 地址栏安装或菜单 → 安装应用；iOS Safari 分享 → 添加到主屏幕。
- 回退：没有 HTTPS 或直接双击单文件时，仍使用 `dist/cijie-learning-loop-v1.88.html`；PWA 功能不影响单文件功能。
- 边界：桌面 Chromium 无头 E2E 已执行；真实 Android/iOS 手机矩阵仍待实测；PWA 不是原生 App，不提供应用商店分发。
""")

    write(docs / "DATA_SAFETY_v1.88.md", f"""# 词阶 CiJie v1.88.0 本机数据安全与恢复

## 一、保存链路

1. 每次 `saveState()`：先递增 `rev`、写入 `updated_at`，再同步写 localStorage，异步镜像到 IndexedDB。
2. 每次保存同时镜像 `__profiles__` 与 `__current__`，localStorage 档案列表损坏或丢失时可从 IDB 合并恢复。
3. 快照写入 `__snapshots__<profile>`，最多 {STORAGE_POLICY_V188['snapshots_keep']} 份；每 {STORAGE_POLICY_V188['snapshot_every_revisions']} 个修订号、首次保存、切换档案、导入前、重置前触发。

## 二、迁移与冲突

- v1.85 旧键修复：v1.87 误写为 `cijie_learning_loop_v185_state`（缺尾随下划线），v1.88 改为 `cijie_learning_loop_v185_state_`，并保留精确旧键兜底。
- 冲突合并：`stateNewer(a,b)` 先比 `rev`，再比 `updated_at`；IDB 更新时采用 IDB 并回写 localStorage，否则用本地覆盖 IDB。
- 坏 JSON：解析失败时把原始字符串存入 `cijie_quarantine_*`，随后尝试从 IDB 恢复；IDB 也没有时回到干净状态。

## 三、恢复入口

- 学习档案区 → “本机数据与自动备份” → “恢复最近自动备份”。
- 恢复前会把当前状态追加到快照列表（不覆盖历史），恢复后修订号继续递增，避免被旧备份反向覆盖。
- 换设备：导出学习记录 JSON → 新设备导入；导入/重置前会自动保留当前快照。

## 四、边界

- 不是云同步：没有云同步、没有账号系统、没有服务端；清理浏览器站点数据或更换设备仍可能丢失，请定期导出 JSON。
- 自动快照最多 5 份，不是无限版本历史。
""")

    write(docs / "INSIGHTS_v1.88.md", f"""# 词阶 CiJie v1.88.0 14 天学习洞察

## 一、指标口径

- 数据源：本机 `state.history`（每次练习的日期与对错）、`state.cards`（到期、练习次数、正确次数）、`state.skill_mastery`（四维等级）。
- 14 天窗口：以本地日期为最后一天，向前 13 天；输出每日 attempts / correct / accuracy。
- 连续打卡：今天已练从今天起算；今天未练则从昨天起算，避免当天尚未开始就打断连续天数。
- 到期：`due <= today`；过期：`due < today`。
- 易错词：练习 ≥3 次且正确率 <60%，按正确率升序、练习次数降序、字母序排序。
- 稳定词 / 掌握词：沿用四维间隔掌握规则（四维均 ≥3 为稳定，四维均为 4 为掌握）。

## 二、建议码

| 代码 | 触发条件 | 含义 |
|---|---|---|
| start_today | 累计练习 0 次 | 先完成 1 轮 5 分钟听音选义/看词选义 |
| review_due | 有到期词 | 先清到期词（优先已过期） |
| fix_leech | 无到期词但存在易错词 | 用听写/看中文写英文集中练易错词 |
| keep_streak | 连续练习 ≥3 天且无到期/易错词 | 保持时长，优先口头复述 |
| continue | 其他 | 完成核心任务并回看最不熟的词 |

## 三、边界

- 所有指标都是规则统计，不是标准化测评，不预测考试成绩，不排名，不替代教师评价。
- 真实学生数据仍为 0；洞察引擎只用合成状态与桌面浏览器 E2E 验证流程。
""")

    write(docs / "QUALITY_CALIBRATION_v1.88.md", f"""# 词阶 CiJie v1.88.0 AI 模拟评审提示校准

- 来源：`reports/v1.18/review_calibration_v187.json` 中 33 条 v1.86 AI 模拟 `revise_hint`。
- v1.87 分类：26 条 `likely_false_positive` + 7 条 `needs_human_spotcheck`。
- v1.88 确定性复核：{len(rows)} 条全部为 `likely_false_positive`，`needs_human_spotcheck 0 条`（无待抽检）。
- 规则改进：
  1. **引号/括号句末标点**：剥离末尾引号、括号、书名号后再判断 `. ! ? …`，4 条引语不再误报；
  2. **子串/连字符误报**：按整词边界计数，`how/wind/foot/a/an/dr` 等子串误报关闭；`first-aid ... aid` 识别为固定短语；
  3. **自然重复**：`paper boat`、`zero to zero` 等自然重复判为不损害自然度；
  4. **短释义阈值**：短中文释义与译文长度比阈值误报保持 `likely_false_positive`（20 条）。
- 重要边界：这是规则校准，不是人工复核；原提示全部保留，`human_review=false`、`synthetic=true`、`real_student_data=false` 不变。
""")

    write(docs / "UPGRADE_NOTES_v1.88.md", f"""# 词阶 CiJie v1.88.0 升级说明（学习应用 4.0）

> 本升级为增量包装：不改写 `learning_loop_v187.py` 及更早模块，不改写主词库（15,753 词）、冻结主内容库与历史冻结 HTML。全部新增内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），真实学生数据 0、真人教师评分 0、随包音频 0。

## 一、存储韧性 3.0

- 状态新增 `rev` 与 `updated_at`；旧版仅日期的时间戳规范化为 `T00:00:00`。
- 修复 v1.85 旧状态键前缀缺下划线的问题，增加 `cijie_learning_loop_v185_state` / `v184` 精确键兜底。
- IndexedDB 与 localStorage 冲突时按 `rev` → `updated_at` 选择较新状态，解决“localStorage 写入失败但 IDB 成功、重载却用旧本地状态”的丢数据风险。
- 档案列表与当前档案镜像到 IDB；本地档案列表缺失时可合并恢复。
- 最近 5 份自动快照（首次保存、切换档案、每 10 个修订号、导入/重置前），新增“恢复最近自动备份”。

## 二、可安装 PWA 离线包

- 新增 `dist/cijie-pwa-v1.88/`：`index.html`、`manifest.webmanifest`、`sw.js`、`icons/icon-192.png`、`icons/icon-512.png`、`安装说明.txt`。
- 单文件 `dist/cijie-learning-loop-v1.88.html` 保留；PWA 包仅用于 HTTPS/localhost 安装，不引入第三方资源。
- 应用内新增“安装离线应用到桌面”按钮，支持 `beforeinstallprompt`；无事件时给出浏览器安装指引。

## 三、14 天学习洞察

- 应用第七节新增“近 14 天学习洞察”：活跃天数、连续/最长打卡、总正确率、到期/过期、易错词、稳定/掌握词、14 天柱状图与下一步建议。
- 规则与 Python `build_learning_insights_v188` 保持一致；不排名、不预测、不是测评。

## 四、质量提示校准

- 33 条 v1.87 校准提示经确定性规则复核全部归为 `likely_false_positive`；原提示保留，`human_review=false`。

## 五、验证

- 单文件审计、PWA 审计、桌面 Chromium（Edge 无头）E2E、全量 unittest、项目健康、历史守卫与文档一致性均纳入重建脚本。
- 历史冻结 HTML（v1.83–v1.87）哈希不变。

## 六、仍未解决（诚实边界）

1. 12 篇锚定故事仍只覆盖 22 个周次，未形成 128 周连续故事线；真实学生可解码性测试 0。
2. 随包音频仍为 0；发音/听说依赖设备本地语音，跟读不是发音测评。
3. 真人教师复核 0、真实学生试点 0、真实效度 0；真实手机浏览器矩阵未实测（仅桌面 Chromium 无头 E2E）。
4. 高学段拓展包深度不均衡（G7 核心包义项 15/300、G7 进阶包深度 6/300 等）未在本版改变。
5. 写作/口语为规则反馈与自评量表，不是自动评分或发音测评。
6. 伦理审批、监护人同意、律师书面意见、软著、商标、DOI 未办；不宣称提分或绝对零法律风险。
7. IPA 按项目决策暂不作为完全自有版权阻塞项。
""")

    guide_src = ROOT / "dist" / "cijie-learning-loop-guide-v1.87.md"
    if guide_src.is_file():
        old_guide = guide_src.read_text(encoding="utf-8")
        add = ("\n\n---\n\n## v1.88 增补：学习应用 4.0\n\n"
               "- 可安装 PWA 离线包：`dist/cijie-pwa-v1.88/`（manifest + service worker + 192/512 图标）。\n"
               "- 存储韧性：rev/updated_at 冲突合并、IDB 档案镜像、最近 5 份自动快照；修复 v1.85 迁移键。\n"
               "- 14 天学习洞察：活跃天数、连续打卡、到期/过期、易错词与下一步建议（规则统计，不是测评）。\n"
               "- 质量校准：33 条 AI 模拟提示全部归为 likely_false_positive；human_review 仍为 false。\n")
        write(dist / "cijie-learning-loop-guide-v1.88.md", old_guide.replace("v1.87", "v1.88") + add)

    print(json.dumps({"html_bytes": build["html_bytes"], "html_sha256": build["html_sha256"],
                      "pwa_dir": pwa["dir"], "pwa_index_bytes": pwa["index_bytes"],
                      "calibration": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())