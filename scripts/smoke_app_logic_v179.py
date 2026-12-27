"""v1.79 离线学习应用 JS 逻辑冒烟：Node 桩 DOM 中模拟 6 周计划、拼写/中译英输出、错词加练与周报。

不依赖 npm；没有 Node 时明确跳过（不等同于真实浏览器交互，但可捕捉主要运行时异常）。
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    node = shutil.which("node")
    if not node:
        print("SKIPPED: node not available")
        return 0
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.79.html"
    if not html_path.exists():
        print("FAILED: dist/cijie-learning-loop-v1.79.html missing")
        return 1
    html = html_path.read_text(encoding="utf-8")
    m = re.search(r'<script id="cijie-data" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        print("FAILED: embedded data missing")
        return 1
    data_literal = json.dumps(m.group(1))
    js = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)[-1]
    prelude = f"""
const __elems = {{}};
function __mk(id){{ return {{id, innerHTML:'', textContent:'', value:'', style:{{}}, dataset:{{}},
  classList:{{add(){{}},remove(){{}},toggle(){{}}}}, querySelectorAll(){{return [];}},
  addEventListener(){{}}, click(){{}}, remove(){{}}, focus(){{}}, parentElement:null}}; }}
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
const __out = {steps:[]};
function __assert(cond, msg){ if(!cond) throw new Error(msg); }
__assert(DATA.cards.length === 300, 'cards 300 got ' + DATA.cards.length);
__assert(DATA.diagnostic.length === 12, 'diag 12');
__assert(DATA.camp_defaults.days === 42 && DATA.camp_defaults.weeks === 6, 'camp defaults');
__assert(DATA.cards.every(c => c.quiz_spell && c.quiz_zh && c.quiz_spell.answer && c.quiz_zh.answer), 'production fields');
__assert(DATA.cards.every(c => c.senses.length > 0 && c.phrases.length > 0), 'both depths 300');
__assert(DATA.cards.filter(c => c.supplement_layers && c.supplement_layers.length).length === 58, 'supplemented 58');
const plan = buildPlan();
__assert(plan.days === 42 && plan.weeks === 6 && plan.pool_total === 300, 'plan 42/6/300');
__assert(plan.weeksInfo.length === 6, 'weeksInfo 6');
__assert(plan.schedule[0].new_count === 9 && plan.schedule[0].review_count === 0, 'day1 9 new');
for(const cp of [7,14,21,28,35,42]){ const r = plan.schedule[cp-1]; __assert(r.is_checkpoint && r.new_count === 0 && r.review_count > 0, 'checkpoint ' + cp); }
__assert(plan.schedule.reduce((a,b)=>a+b.new_count,0) === 300, '300 introduced');
const allRight = diagResult(DATA.diagnostic.map(d => d.answerIndex));
__assert(allRight.score === 12 && allRight.startBand === 'G3', 'diag all right');
for(const v of ['home','plan','read','report','about','diag']){ showView(v); }
startDiagnostic();
diag.answers = DATA.diagnostic.map(d => d.answerIndex); diag.idx = 11; diag.finished = true;
state.diagnostic = diagResult(diag.answers); state.startBand = state.diagnostic.startBand; saveState();
// mastery unit checks
let rec = {stage:0, attempts:0, correct:0, streak:0, lapses:0, prod_attempts:0, prod_correct:0, lastDay:null, next_due_days:1};
updateMasteryRecord(rec, true, 'recognition', 1); __assert(rec.stage === 2, 'recognition -> 2 got ' + rec.stage);
updateMasteryRecord(rec, true, 'production', 1); __assert(rec.stage === 3, 'production -> 3 got ' + rec.stage);
updateMasteryRecord(rec, true, 'recognition', 2); __assert(rec.stage === 4, 'third consecutive correct -> 4 got ' + rec.stage);
updateMasteryRecord(rec, false, 'recognition', 4); __assert(rec.stage === 3 && rec.lapses === 1, 'wrong -> 3 lapses1');
__assert(normAnswer(' Man ') === 'man' && normAnswer('T-shirt') === 'tshirt', 'normalize');
// ---- day 1: G1 起点 9 new, recognition + spelling; first word wrong spelling on purpose; one translation self-check
state.startBand = 'G1'; saveState();
startDay(1);
__assert(session.queue.length === 9 && session.queue.every(x => x.kind === 'new'), 'day1 queue 9 new');
let firstWord = session.queue[0].w, wrongWord = null;
let guard = 0;
while(session && !session.finished && guard++ < 300){
  if(session.phase === 'learn'){ handleAction('begin-quiz', null); }
  const item = session.queue[session.idx]; const c = CARD_BY_W[item.w];
  __assert(session.phase === 'quiz', 'expected quiz got ' + session.phase);
  handleAction('session-answer', {dataset:{i:String(c.quiz_c.a)}});
  __assert(session.phase === 'answered' && session.lastCorrect === true, 'recognition answered correct');
  __assert(masteryOf(c.w) === 2, 'after recognition mastery 2 got ' + masteryOf(c.w));
  handleAction('start-produce', null);
  __assert(session.phase === 'produce', 'produce phase');
  __elems['spellInput'] = __mk('spellInput');
  if(!wrongWord){ __elems['spellInput'].value = c.w + 'x'; handleAction('submit-spell', null); wrongWord = c.w; __assert(session.phase === 'produced' && session.lastProd.correct === false, 'wrong spell recorded'); __assert(masteryOf(c.w) === 1 && state.cards[c.w].lapses === 1, 'wrong spell drops to 1 + lapses'); }
  else { __elems['spellInput'].value = c.w; handleAction('submit-spell', null); __assert(session.phase === 'produced' && session.lastProd.correct === true, 'right spell recorded'); __assert(masteryOf(c.w) === 3, 'spell -> mastery 3 got ' + masteryOf(c.w)); }
  if(item.w === session.queue[1].w){
    handleAction('start-translation', null); __assert(session.phase === 'translate', 'translate phase');
    __elems['zhInput'] = __mk('zhInput'); __elems['zhInput'].value = c.ex; handleAction('submit-translation', null);
    __assert(session.phase === 'translate_ref', 'translate_ref phase');
    handleAction('self-rate', {dataset:{ok:'1'}}); __assert(session.phase === 'produced' && session.lastProd.kind === 'translate', 'translation self rated');
  }
  handleAction('next-item', null);
}
__assert(session && session.finished && state.passedDays['1'], 'day 1 finished');
__assert(state.history.filter(h => h.type === 'recognition').length === 9, 'day1 recog 9');
__assert(state.history.filter(h => h.type === 'production').length === 10, 'day1 production 9 spell + 1 translate got ' + state.history.filter(h => h.type === 'production').length);
__assert(state.cards[wrongWord].stage === 1 && state.cards[wrongWord].lapses === 1, 'wrong word stage1 lapses1');
showView('home'); showView('plan'); showView('report');
// ---- day 2: 9 new + 9 review(day1 offset 1); wrong word scheduled so not extra
startDay(2);
__assert(session.queue.filter(x => x.kind === 'new').length === 9, 'day2 new 9');
__assert(session.queue.filter(x => x.kind === 'review').length === 9, 'day2 review 9');
__assert(session.queue.filter(x => x.kind === 'extra').length === 0, 'day2 extra 0 got ' + session.queue.filter(x => x.kind === 'extra').map(x=>x.w));
// finish day 2 quickly (all correct)
let g2 = 0;
while(g2++ < 200){
  if(session.phase === 'learn') handleAction('begin-quiz', null);
  if(session.phase === 'finished') break;
  const item = session.queue[session.idx]; const c = CARD_BY_W[item.w];
  if(session.phase === 'quiz'){ handleAction('session-answer', {dataset:{i:String(c.quiz_c.a)}}); if(item.kind === 'new'){ handleAction('next-item', null); } else { handleAction('next-item', null); } continue; }
  if(session.phase === 'answered'){ handleAction('next-item', null); continue; }
  if(!session.phase || session.finished) break;
  break;
}
__assert(state.passedDays['2'], 'day2 finished, phase=' + (session && session.phase));
// ---- day 3: 9 new + 9 review(day2 offset1) + extra including wrongWord (day1 not scheduled today)
startDay(3);
const extras = session.queue.filter(x => x.kind === 'extra').map(x => x.w);
__assert(extras.includes(wrongWord), 'extra includes wrongWord ' + wrongWord + ' got ' + JSON.stringify(extras));
__assert(extras.length <= 6, 'extra <=6');
__assert(session.queue.filter(x => x.kind === 'new').length === 9, 'day3 new 9');
__assert(session.queue.filter(x => x.kind === 'review').length === 9, 'day3 review 9 (day2 only) got ' + session.queue.filter(x => x.kind === 'review').length);
// checkpoint day 7: 0 new + reviews + optional extras
startDay(7);
__assert(session.queue.filter(x => x.kind === 'new').length === 0 && session.queue.filter(x => x.kind === 'review').length > 0, 'day7 checkpoint');
// state export/import schema check
__assert(state.schema === DATA.app_schema && state.schema === 'cijie-learning-app-state-1.1', 'state schema');
localStorage.setItem(STORE_KEY, JSON.stringify(state));
const reloaded = loadState(); __assert(reloaded && reloaded.cards[wrongWord], 'reload state');
__out.ok = true; __out.day1History = state.history.length; __out.wrongWord = wrongWord; __out.extras = extras; __out.plan = {days:plan.days, weeks:plan.weeks};
console.log(JSON.stringify(__out));
"""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "app_logic_check.js"
        p.write_text(prelude + js + tests, encoding="utf-8")
        proc = subprocess.run([node, str(p)], capture_output=True, text=True, encoding="utf-8")
    if proc.returncode != 0:
        print("APP LOGIC FAILED")
        print(proc.stdout[-1000:])
        print(proc.stderr[-2500:])
        return 1
    try:
        detail = json.loads(proc.stdout.strip().splitlines()[-1])
    except Exception:
        detail = {"raw": proc.stdout.strip()[-500:]}
    rep = {"version": "1.79.0", "kind": "offline_app_js_logic_smoke_v179", "ok": True, "detail": detail}
    out = ROOT / "reports" / "v1.18" / "smoke_app_logic_v179.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("APP LOGIC OK", proc.stdout.strip()[-500:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())