# -*- coding: utf-8 -*-
"""v2.0 PWA / 存储韧性 / 学习洞察真实浏览器 E2E。

实现方式：本机 HTTP 服务 + Microsoft Edge 无头 --dump-dom。
测试页通过一个被服务端挂起的资源确保 --dump-dom 等待全部异步检查完成；
iframe 同源加载 PWA，真实执行 Service Worker、IndexedDB、localStorage 与 DOM 交互。

用法：python scripts/e2e_pwa_v200.py
输出：reports/v1.18/pwa_e2e_v200.json
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PWA_DIR = ROOT / "dist" / "cijie-pwa-v2.0"
REPORT = ROOT / "reports" / "v1.18" / "pwa_e2e_v200.json"
EDGE_CANDIDATES = [
    os.environ.get("EDGE_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
EDGE = next((p for p in EDGE_CANDIDATES if p and Path(p).is_file()), None)
if not EDGE:
    raise SystemExit("No Edge/Chrome browser found for E2E.")
if not (PWA_DIR / "index.html").is_file():
    raise SystemExit("PWA build missing: run python scripts/build_learning_loop_v200.py first.")

DONE_EVENT = threading.Event()
HOLD_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d49444154789c6360606060000000050001a5f645400000000049454e44ae426082"
)

LEGACY_STATE = {
    "stage": "primary_mid", "track": "core", "week": 1, "load_level": "standard",
    "cards": {}, "history": [],
    "writing": {"checks_done": 0, "draft": "", "saved": {}},
    "reading_answers": {}, "speaking": {"sessions": 0, "ratings": []},
    "mistake_stats": {}, "ratings": {}, "skill_mastery": {}, "updated": "2026-12-20",
}

HARNESS_HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>v2.0 E2E harness</title></head>
<body>
<pre id="result">RUNNING</pre>
<img id="hold" src="/__hold.png" alt="" style="display:none">
<iframe id="app" src="index.html" style="width:1200px;height:800px;border:1px solid #ccc"></iframe>
<script>
(function () {
  "use strict";
  var checks = [];
  function chk(name, ok, detail) {
    checks.push({ name: name, ok: !!ok, detail: typeof detail === "string" ? detail : JSON.stringify(detail === undefined ? "" : detail) });
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  var frame = document.getElementById("app");
  function W() { return frame.contentWindow; }
  function D() { return frame.contentDocument; }
  async function waitFor(fn, timeout, label) {
    timeout = timeout || 10000;
    var end = Date.now() + timeout, last = null;
    while (Date.now() < end) {
      try { var v = await fn(); if (v) return v; } catch (e) { last = e; }
      await sleep(120);
    }
    throw new Error("waitFor timeout: " + (label || "") + (last ? " :: " + last.message : ""));
  }
  async function ready() {
    await waitFor(function () {
      var d = D();
      return d && d.readyState === "complete" && d.getElementById("dataStatusBox") && d.getElementById("insightsBox");
    }, 15000, "app ready");
    await sleep(500);
  }
  function nav(src) {
    return new Promise(function (resolve) { frame.onload = function () { frame.onload = null; resolve(true); }; frame.src = src; });
  }
  function readState() {
    var raw = localStorage.getItem("cijie_learning_loop_v200_state_default");
    if (!raw) return null;
    try { return JSON.parse(raw); } catch (e) { return null; }
  }
  async function idbGet(key) {
    return new Promise(function (resolve) {
      var q = indexedDB.open("cijie_learning_v200", 1);
      q.onupgradeneeded = function () { if (!q.result.objectStoreNames.contains("state")) q.result.createObjectStore("state"); };
      q.onerror = function () { resolve(null); };
      q.onsuccess = function () {
        var db = q.result;
        var rq = db.transaction("state", "readonly").objectStore("state").get(key);
        rq.onsuccess = function () { var v = rq.result || null; db.close(); resolve(v); };
        rq.onerror = function () { db.close(); resolve(null); };
      };
    });
  }
  async function run() {
    await ready();
    // 01-03 标题 / manifest / 图标
    var title = D().title;
    chk("01 page title v2.0", title.indexOf("2.0.0") >= 0, title);
    chk("02 manifest link", !!D().querySelector('link[rel="manifest"][href="manifest.webmanifest"]'));
    var manifest = await fetch("manifest.webmanifest").then(function (r) { return r.json(); });
    chk("03 manifest fields", manifest.display === "standalone" && manifest.icons.length === 2 && manifest.start_url === "./index.html" && manifest.theme_color === "#0f5c5c",
      { name: manifest.name, short_name: manifest.short_name, display: manifest.display, icons: manifest.icons.length, start_url: manifest.start_url, theme_color: manifest.theme_color, scope: manifest.scope });
    var iconsOk = [];
    for (var ii = 0; ii < 2; ii++) {
      var iu = ["icons/icon-192.png", "icons/icon-512.png"][ii];
      var ir = await fetch(iu); var ib = await ir.blob();
      iconsOk.push([ir.ok, ib.type, ib.size]);
    }
    chk("04 icons reachable", iconsOk.every(function (x) { return x[0] && x[1] === "image/png" && x[2] > 400; }), iconsOk);

    // 05-07 Service Worker 与缓存
    var swState = await (async function () {
      if (!("serviceWorker" in W().navigator)) return { supported: false };
      var reg = await Promise.race([W().navigator.serviceWorker.ready, new Promise(function (r) { setTimeout(function () { r(null); }, 9000); })]);
      if (!reg || !reg.active) return { supported: true, active: false };
      await sleep(400);
      var keys = await caches.keys();
      var cached = false, entries = 0;
      for (var i = 0; i < keys.length; i++) {
        var c = await caches.open(keys[i]);
        if (await c.match("./index.html")) cached = true;
        entries += (await c.keys()).length;
      }
      return { supported: true, active: true, keys: keys, cached: cached, entries: entries };
    })();
    chk("05 service worker active", swState.supported && swState.active, swState);
    chk("06 cache contains offline shell", swState.cached && swState.keys.indexOf("cijie-pwa-v2.0.0") >= 0, swState);
    var pwaStatus1 = await waitFor(function () {
      var t = D().getElementById("dataStatusBox").textContent;
      return t.indexOf("PWA") >= 0 ? t : null;
    }, 9000, "pwa status");
    chk("07 PWA status shown", pwaStatus1.indexOf("PWA") >= 0, pwaStatus1);

    // 08-10 练习保存 / rev / 快照 / 状态
    var clicked1 = D().querySelector("#practiceBox .opt");
    if (clicked1) clicked1.click();
    await sleep(900);
    var saved1 = readState();
    chk("08 practice click saved rev", !!clicked1 && !!saved1 && saved1.rev >= 1 && !!saved1.updated_at && saved1.history.length >= 1,
      saved1 ? { rev: saved1.rev, updated_at: saved1.updated_at, history: saved1.history.length, schema: saved1.version } : null);
    var snaps = await idbGet("__snapshots__default");
    var snapCount = Array.isArray(snaps) ? snaps.length : -1;
    chk("09 auto snapshot written", snapCount >= 1 && snapCount <= 5, { snapCount: snapCount });
    var status1 = D().getElementById("dataStatusBox").textContent;
    chk("10 data status shows rev+snapshot", /rev\s+\d+/.test(status1) && /自动快照 [1-5]\/5/.test(status1), status1);

    // 11 旧版 v1.85 迁移键（尾随下划线）
    await nav("/__test_migrate.html");
    await waitFor(function () {
      return W().location.pathname.indexOf("index.html") >= 0 && D().readyState === "complete" && D().getElementById("insightsBox");
    }, 12000, "migrate index ready");
    await sleep(700);
    var optM = D().querySelector("#practiceBox .opt");
    if (optM) optM.click();
    await sleep(800);
    var migrated = readState();
    chk("11 v1.85 legacy key migration", !!migrated && migrated.stage === "primary_mid" && migrated.rev >= 1,
      migrated ? { stage: migrated.stage, rev: migrated.rev, history: migrated.history.length } : null);

    // 12-13 换一题并完成第二次练习，再恢复最近自动备份
    D().getElementById("nextQuestion").click();
    await sleep(150);
    var opt2 = D().querySelector("#practiceBox .opt");
    if (opt2) opt2.click();
    await sleep(800);
    var beforeRestore = readState();
    W().confirm = function () { return true; };
    D().getElementById("restoreSnapshot").click();
    await sleep(1800);
    var restoreMsg = D().getElementById("backupMsg").textContent;
    var afterRestore = readState();
    chk("12 snapshot restore works", restoreMsg.indexOf("已恢复") >= 0 && afterRestore.rev > beforeRestore.rev,
      { beforeRev: beforeRestore.rev, afterRev: afterRestore.rev, history: afterRestore.history.length, msg: restoreMsg });
    chk("13 restore kept current in backup", afterRestore.history.length >= 1 && (await idbGet("__snapshots__default") || []).length >= 2,
      { snapshotCount: ((await idbGet("__snapshots__default")) || []).length });

    // 14 损坏 localStorage → 隔离并从 IndexedDB 恢复（通过引导页在应用启动前写入坏 JSON）
    await nav("/__corrupt.html");
    await waitFor(function () {
      return W().location.pathname.indexOf("index.html") >= 0 && D().readyState === "complete" && !!D().getElementById("dataStatusBox");
    }, 12000, "corrupt recovery ready");
    await sleep(900);
    var recovered = await waitFor(function () {
      var s = readState();
      if (!s) return null;
      return { stage: s.stage, rev: s.rev, quarantined: Object.keys(localStorage).filter(function (k) { return k.indexOf("cijie_quarantine_") === 0; }).length };
    }, 9000, "recovered state");
    chk("14 corrupt local state recovered from IDB", recovered.stage === "primary_mid" && recovered.rev >= 3 && recovered.quarantined >= 1, recovered);

    // 15-16 学习洞察
    var insightText = D().getElementById("insightsBox").textContent;
    chk("15 insights rendered", insightText.indexOf("近 14 天活跃") >= 0 && insightText.indexOf("下一步建议") >= 0 && insightText.indexOf("不是标准化测评") >= 0, insightText.slice(0, 220));
    chk("16 14-day bars rendered", D().querySelectorAll("#insightsBox .spark .bar").length === 14);

    // 17 Service Worker 离线回退：请求 /index.html?offline=1，服务端直接断开；SW 应回退缓存 index.html
    var controlled = !!W().navigator.serviceWorker.controller;
    if (!controlled) { await nav("index.html"); await ready(); controlled = !!W().navigator.serviceWorker.controller; }
    chk("17a service worker controls page", controlled);
    var offlineOk = false, offlineDetail = "";
    try {
      await nav("index.html?offline=1");
      await ready();
      var txt = D().getElementById("insightsBox").textContent;
      offlineOk = txt.indexOf("近 14 天活跃") >= 0 && D().title.indexOf("2.0.0") >= 0;
      offlineDetail = txt.slice(0, 120);
    } catch (e) { offlineDetail = e.message; }
    chk("17 offline fallback from SW cache", offlineOk, offlineDetail);

    // 18 v2.0 口径与治理面板渲染
    var allText = D().body ? D().body.textContent : "";
    chk("18 v2.0 volume panel rendered", allText.indexOf("学段词量口径面板（v2.0）") >= 0 && allText.indexOf("四层词量口径") >= 0
      && allText.indexOf("动态参考达标线") >= 0 && allText.indexOf("认读 / 产出双目标") >= 0
      && allText.indexOf("AI 模拟教研面板") >= 0 && allText.indexOf("课程走完 ≠ 学段达标") >= 0,
      { panel: allText.indexOf("学段词量口径面板（v2.0）") >= 0, fourLayers: allText.indexOf("四层词量口径") >= 0 });
    chk("18b v2.0 six-line governance panels rendered",
      allText.indexOf("三线目标：保底 / 标准 / 拓展") >= 0
      && allText.indexOf("连续已会率诊断敏感性") >= 0
      && allText.indexOf("年级—学期负荷矩阵") >= 0
      && allText.indexOf("高学段内容深度补齐队列") >= 0
      && allText.indexOf("低龄读本改写队列") >= 0
      && allText.indexOf("K-12 与成人 CET 路径分离") >= 0,
      { threeLine: allText.indexOf("三线目标：保底 / 标准 / 拓展") >= 0,
        continuous: allText.indexOf("连续已会率诊断敏感性") >= 0,
        termMatrix: allText.indexOf("年级—学期负荷矩阵") >= 0,
        depthQueue: allText.indexOf("高学段内容深度补齐队列") >= 0,
        readerQueue: allText.indexOf("低龄读本改写队列") >= 0,
        adultPath: allText.indexOf("K-12 与成人 CET 路径分离") >= 0 });

    var failed = checks.filter(function (c) { return !c.ok; }).length;
    var report = {
      schema: "cijie-pwa-e2e-v200-1.0", version: "2.0.0", kind: "pwa_e2e_v200",
      browser: { engine: "Microsoft Edge (Chromium) headless", mode: "same-origin iframe + dump-dom + held resource" },
      synthetic: true, human_review: false, real_student_data: false,
      total: checks.length, passed: checks.length - failed, failed: failed, all_passed: failed === 0,
      checks: checks,
      boundary: "仅桌面 Chromium（Microsoft Edge 无头）真实浏览器 E2E；真实 Android/iOS 手机矩阵未实测，测试记录不是真实学生数据。"
    };
    return report;
  }
  run().then(function (rep) {
    document.getElementById("result").textContent = JSON.stringify(rep);
  }).catch(function (err) {
    document.getElementById("result").textContent = JSON.stringify({ schema: "cijie-pwa-e2e-v200-1.0", all_passed: false, fatal_error: String(err && err.stack || err), partial_checks: checks });
  }).then(function () {
    return fetch("/__done").catch(function () {});
  });
})();
</script>
</body></html>'''


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PWA_DIR), **kwargs)

    def log_message(self, fmt, *args):  # noqa: A003
        return

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        path = self.path.split("?", 1)[0]
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        if path == "/__e2e_harness.html":
            self._send(200, HARNESS_HTML.encode("utf-8"), "text/html; charset=utf-8")
            return
        if path == "/__test_migrate.html":
            legacy = json.dumps(json.dumps(LEGACY_STATE))
            body = ("<!DOCTYPE html><meta charset='utf-8'><title>legacy seed</title><script>"
                    "localStorage.clear();"
                    f"localStorage.setItem('cijie_learning_loop_v185_state_default', {legacy});"
                    "var done=false; function go(){ if(done) return; done=true; location.replace('/index.html'); }"
                    "try { var r=indexedDB.deleteDatabase('cijie_learning_v200'); r.onsuccess=go; r.onerror=go; r.onblocked=go; } catch(e) { go(); }"
                    "setTimeout(go, 2500);</script>")
            self._send(200, body.encode("utf-8"), "text/html; charset=utf-8")
            return
        if path == "/__corrupt.html":
            body = ("<!DOCTYPE html><meta charset='utf-8'><title>corrupt seed</title><script>"
                    "localStorage.setItem('cijie_learning_loop_v200_state_default', '{broken-json');"
                    "location.replace('/index.html');</script>")
            self._send(200, body.encode("utf-8"), "text/html; charset=utf-8")
            return
        if path == "/__hold.png":
            DONE_EVENT.wait(90)
            self._send(200, HOLD_PNG, "image/png")
            return
        if path == "/__done":
            DONE_EVENT.set()
            self._send(204, b"", "text/plain")
            return
        if path == "/index.html" and query == "offline=1":
            # 模拟断网：直接断开连接，不返回任何 HTTP 响应
            try:
                self.connection.close()
            except Exception:
                pass
            self.close_connection = True
            return
        return super().do_GET()


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{port}"
    profile = ROOT / "out" / "v173" / f"edge_e2e_{int(time.time())}"
    profile.mkdir(parents=True, exist_ok=True)
    cmd = [
        EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
        "--disable-extensions", "--no-sandbox", f"--user-data-dir={profile}",
        "--dump-dom", f"{origin}/__e2e_harness.html",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=120)
        out = proc.stdout.decode("utf-8", errors="replace")
        m = re.search(r'<pre id="result">(.*?)</pre>', out, flags=re.S)
        raw = html.unescape(m.group(1)) if m else ""
        if raw.strip() == "RUNNING" or not raw.strip() or raw.strip().startswith("{"):
            if raw.strip().startswith("{"):
                report = json.loads(raw)
            else:
                report = {"schema": "cijie-pwa-e2e-v200-1.0", "all_passed": False, "fatal_error": "harness result missing", "raw_head": out[:500]}
        else:
            report = json.loads(raw)
        report.setdefault("browser", {"engine": "Microsoft Edge (Chromium) headless"})
        report["edge_version_stdout_head"] = out[:80]
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"pwa_e2e_v200: {report.get('passed', 0)}/{report.get('total', 0)} passed (failed={report.get('failed', 0)})")
        for c in report.get("checks", []):
            print(("PASS " if c.get("ok") else "FAIL ") + c.get("name", "") + " :: " + str(c.get("detail", ""))[:180])
        if report.get("fatal_error"):
            print("FATAL:", report["fatal_error"])
        return 0 if report.get("all_passed") else 1
    except subprocess.TimeoutExpired:
        print("E2E timeout")
        return 1
    finally:
        try:
            server.shutdown()
        except Exception:
            pass
        try:
            shutil.rmtree(profile, ignore_errors=True)
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())