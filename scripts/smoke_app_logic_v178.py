"""v1.78 离线学习应用 JS 逻辑冒烟：在 Node 桩 DOM 中渲染各视图并模拟完成第 1 天学习。

不依赖第三方 npm 包；没有 Node 时明确跳过（不算通过真实浏览器交互，但可捕捉主要运行时异常）。
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    node = shutil.which("node")
    if not node:
        print("SKIPPED: node not available")
        return 0
    html = (ROOT / "dist" / "cijie-learning-loop-v1.78.html").read_text(encoding="utf-8")
    m = re.search(r'<script id="cijie-data" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        print("FAILED: embedded data missing")
        return 1
    data_literal = json.dumps(m.group(1))
    js = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)[-1]
    prelude = f"""
const __elems = {{}};
function __mk(id){{ return {{id, innerHTML:'', textContent:'', style:{{}}, dataset:{{}},
  classList:{{add(){{}},remove(){{}},toggle(){{}}}}, querySelectorAll(){{return [];}},
  addEventListener(){{}}, click(){{}}, remove(){{}}, parentElement:null}}; }}
global.document = {{
  getElementById(id){{ if(!__elems[id]) __elems[id]=__mk(id); return __elems[id]; }},
  querySelectorAll(){{ return []; }}, addEventListener(){{}}, createElement(tag){{ return __mk(tag); }},
  body:{{ appendChild(){{}} }}
}};
global.window = {{ scrollTo(){{}}, print(){{}}, addEventListener(){{}}, speechSynthesis:null }};
global.localStorage = {{ _s:{{}}, getItem(k){{ return this._s[k]||null; }}, setItem(k,v){{ this._s[k]=String(v); }} }};
global.alert = function(){{}}; global.confirm = function(){{ return false; }};
global.Blob = class {{ constructor(parts){{ this.parts=parts; }} }};
global.URL = {{ createObjectURL(){{ return 'blob:x'; }}, revokeObjectURL(){{}} }};
global.FileReader = class {{}};
__elems['cijie-data'] = {{ textContent: {data_literal} }};
"""
    tests = r"""
function __assert(cond, msg){ if(!cond) throw new Error(msg); }
__assert(DATA.cards.length === 300, 'cards');
__assert(DATA.diagnostic.length === 12, 'diag');
const plan = buildPlan();
__assert(plan.schedule.length === 28 && plan.pool_total > 0, 'plan');
const allRight = diagResult(DATA.diagnostic.map(d => d.answerIndex));
__assert(allRight.score === 12 && allRight.startBand === 'G3', 'diag all right');
const allWrong = diagResult(DATA.diagnostic.map((d, i) => (d.answerIndex + 1 + i) % 4));
__assert(allWrong.score < 12, 'diag not all right');
showView('home'); showView('plan'); showView('read'); showView('report'); showView('about'); showView('diag');
startDiagnostic();
diag.answers = DATA.diagnostic.map(d => d.answerIndex); diag.idx = 11; diag.finished = true;
state.diagnostic = diagResult(diag.answers); state.startBand = state.diagnostic.startBand; saveState();
startDay(1);
let guard = 0;
while(session && !session.finished && guard++ < 100){
  if(session.phase === 'learn'){ session.phase = 'quiz'; }
  const item = session.queue[session.idx]; const c = CARD_BY_W[item.w];
  const q = (session.phase === 'answered') ? null : (c.quiz_c || c.quiz_m);
  onSessionAnswer(q.a);
  nextItem();
}
__assert(!!state.passedDays['1'], 'day 1 passed');
__assert(state.history.length === 8, 'history 8 got ' + state.history.length);
showView('report'); showView('home');
const right = state.history.filter(h => h.correct === 1).length;
__assert(right === 8, 'right 8');
// 模拟第 2 天：包含 8 个新词 + 8 个复习词
startDay(2);
__assert(session.queue.length === 16, 'day2 queue 16 got ' + session.queue.length);
__assert(session.queue.filter(x => x.kind === 'review').length === 8, 'day2 reviews 8');
console.log(JSON.stringify({ok:true, pool:plan.pool_total, history:state.history.length, passed:Object.keys(state.passedDays), day2: session.queue.length}));
"""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "app_logic_check.js"
        p.write_text(prelude + js + tests, encoding="utf-8")
        proc = subprocess.run([node, str(p)], capture_output=True, text=True, encoding="utf-8")
    if proc.returncode != 0:
        print("APP LOGIC FAILED")
        print(proc.stdout[-1000:])
        print(proc.stderr[-2000:])
        return 1
    print("APP LOGIC OK", proc.stdout.strip()[-500:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())