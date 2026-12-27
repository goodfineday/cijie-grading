"""v1.80 离线学习应用 JS 逻辑冒烟：在 Node 桩 DOM 中模拟 6 周计划、拼写错因诊断、中译英自动预检、错词本与状态迁移。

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
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.80.html"
    if not html_path.exists():
        print("FAILED: dist/cijie-learning-loop-v1.80.html missing")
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
__assert(DATA.version === '1.80.0', 'data version ' + DATA.version);
__assert(DATA.app_schema === 'cijie-learning-app-state-1.2', 'app schema 1.2');
__assert((DATA.legacy_app_schemas || []).includes('cijie-learning-app-state-1.1') && DATA.legacy_app_schemas.includes('cijie-learning-app-state-1.0'), 'legacy schemas');
__assert(DATA.feedback_policy && DATA.feedback_policy.schema === 'cijie-output-feedback-1.0' && DATA.feedback_policy.error_types && DATA.feedback_policy.error_types.extra_letter === '多写字母', 'feedback policy');
__assert(DATA.diagnostic.length === 12, 'diag 12');
__assert(DATA.camp_defaults.days === 42 && DATA.camp_defaults.weeks === 6, 'camp defaults');
__assert(DATA.cards.every(c => c.quiz_spell && c.quiz_zh && c.quiz_spell.answer && c.quiz_zh.answer), 'production fields');
__assert(DATA.cards.every(c => c.senses.length > 0 && c.phrases.length > 0), 'both depths 300');
__assert(DATA.cards.filter(c => c.supplement_layers && c.supplement_layers.length).length === 58, 'supplemented 58');

// ---- JS 规则诊断与中译英预检单测
__assert(diagnoseSpelling('man','man').correct === true, 'spell exact');
__assert(diagnoseSpelling('','man').error_type === 'empty', 'spell empty');
__assert(diagnoseSpelling('mn','man').error_type === 'missing_letter', 'spell missing');
__assert(diagnoseSpelling('mann','man').error_type === 'extra_letter', 'spell extra');
__assert(diagnoseSpelling('mna','man').error_type === 'transposition' && diagnoseSpelling('mna','man').swapped_pair === 'an', 'spell transposition');
__assert(diagnoseSpelling('men','man').error_type === 'vowel_confusion', 'spell vowel');
__assert(diagnoseSpelling('mam','man').error_type === 'letter_substitution', 'spell subst');
__assert(diagnoseSpelling('mxxx','man').error_type === 'multiple_errors', 'spell multi');
const manCard = CARD_BY_W['man'];
const qz = manCard.quiz_zh;
__assert(checkTranslation(manCard.ex, qz).verdict === 'exact' && checkTranslation(manCard.ex, qz).accepted === true, 'trans exact');
const lk = checkTranslation('an old man fed pigeons in the square', qz);
__assert(lk.verdict === 'likely_ok' && lk.accepted === true && lk.target_used === true, 'trans likely_ok got ' + JSON.stringify(lk));
const ts = checkTranslation('A man.', qz);
__assert(ts.verdict === 'too_short' && ts.accepted === false && ts.target_used === true, 'trans too_short got ' + JSON.stringify(ts));
const no = checkTranslation('The old man feeds birds.', qz);
__assert(no.verdict === 'likely_ok', 'trans paraphrase heuristic got ' + JSON.stringify(no));
__assert(checkTranslation('', qz).verdict === 'empty', 'trans empty');
__assert(targetWordForms('go').includes('went') && targetWordForms('city').includes('cities') && targetWordForms('big').includes('bigger') && targetWordForms('make').includes('making'), 'word forms');

const plan = buildPlan();
__assert(plan.days === 42 && plan.weeks === 6 && plan.pool_total === 300, 'plan 42/6/300');
__assert(plan.schedule[0].new_count === 9 && plan.schedule[0].review_count === 0, 'day1 9 new');
for(const cp of [7,14,21,28,35,42]){ const r = plan.schedule[cp-1]; __assert(r.is_checkpoint && r.new_count === 0 && r.review_count > 0, 'checkpoint ' + cp); }
__assert(plan.schedule.reduce((a,b)=>a+b.new_count,0) === 300, '300 introduced');
const allRight = diagResult(DATA.diagnostic.map(d => d.answerIndex));
__assert(allRight.score === 12 && allRight.startBand === 'G3', 'diag all right');
for(const v of ['home','plan','read','report','about','diag']){ showView(v); }
startDiagnostic();
diag.answers = DATA.diagnostic.map(d => d.answerIndex); diag.idx = 11; diag.finished = true;
state.diagnostic = diagResult(diag.answers); state.startBand = state.diagnostic.startBand; saveState();

// ---- day 1: G1 起点 9 new；首词故意写错拼写；第二词中译英先短句触发 too_short，再写对
state.startBand = 'G1'; saveState();
startDay(1);
__assert(session.queue.length === 9 && session.queue.every(x => x.kind === 'new'), 'day1 queue 9 new');
let wrongWord = null, transWord = null, guard = 0;
while(session && !session.finished && guard++ < 400){
  if(session.phase === 'learn'){ handleAction('begin-quiz', null); }
  const item = session.queue[session.idx]; const c = CARD_BY_W[item.w];
  __assert(session.phase === 'quiz', 'expected quiz got ' + session.phase);
  handleAction('session-answer', {dataset:{i:String(c.quiz_c.a)}});
  __assert(session.phase === 'answered' && session.lastCorrect === true, 'recognition answered correct');
  handleAction('start-produce', null);
  __assert(session.phase === 'produce', 'produce phase');
  __elems['spellInput'] = __mk('spellInput');
  if(!wrongWord){
    __elems['spellInput'].value = c.w + 'x'; handleAction('submit-spell', null); wrongWord = c.w;
    __assert(session.phase === 'produced' && session.lastProd.correct === false, 'wrong spell recorded');
    __assert(session.lastDiag && session.lastDiag.error_type === 'extra_letter', 'diag in session got ' + (session.lastDiag && session.lastDiag.error_type));
    const h = state.history[state.history.length-1];
    __assert(h.kind === 'spell' && h.error_type === 'extra_letter', 'history error_type');
    __assert(masteryOf(c.w) === 1 && state.cards[c.w].lapses === 1, 'wrong spell drops to 1 + lapses');
  } else {
    __elems['spellInput'].value = c.w; handleAction('submit-spell', null);
    __assert(session.phase === 'produced' && session.lastProd.correct === true && session.lastDiag.correct === true, 'right spell recorded');
  }
  if(!transWord && item.w !== wrongWord){
    transWord = item.w;
    handleAction('start-translation', null); __assert(session.phase === 'translate', 'translate phase');
    __elems['zhInput'] = __mk('zhInput'); __elems['zhInput'].value = 'A ' + c.w + '.'; handleAction('submit-translation', null);
    __assert(session.phase === 'translate_ref' && session.precheck && session.precheck.verdict === 'too_short', 'short translate precheck got ' + JSON.stringify(session.precheck));
    // 返回重写：重新开始翻译
    handleAction('start-translation', null);
    __elems['zhInput'] = __mk('zhInput'); __elems['zhInput'].value = c.ex; handleAction('submit-translation', null);
    __assert(session.phase === 'translate_ref' && session.precheck.verdict === 'exact' && session.precheck.accepted === true, 'exact translate precheck');
    handleAction('self-rate', {dataset:{ok:'1'}}); __assert(session.phase === 'produced' && session.lastProd.kind === 'translate' && session.lastPrecheck.verdict === 'exact', 'translation self rated');
  }
  handleAction('next-item', null);
}
__assert(session && session.finished && state.passedDays['1'], 'day 1 finished');
__assert(state.history.filter(h => h.type === 'recognition').length === 9, 'day1 recog 9');
const prodH = state.history.filter(h => h.type === 'production');
__assert(prodH.length === 10, 'day1 production 10 got ' + prodH.length);
__assert(prodH.filter(h => h.kind === 'translate' && h.precheck === 'exact').length === 1, 'translate precheck history');
const es = spellingErrorStats();
__assert(es.spelling === 9 && es.wrong === 1 && es.dist.extra_letter === 1, 'spelling stats got ' + JSON.stringify(es));
const mb = mistakeBookItems(0);
__assert(mb.length >= 1 && mb.some(it => it.word === wrongWord && it.top_error_type === 'extra_letter' && it.top_error_label === '多写字母'), 'mistake book got ' + JSON.stringify(mb.map(x=>[x.word,x.top_error_type])));
const md = mistakeBookMarkdown();
__assert(md.includes(wrongWord) && md.includes('错词本') && md.includes('多写字母'), 'mistake markdown');
showView('home'); showView('plan'); showView('report');
const repHtml = __elems['view-report'].innerHTML || '';
__assert(repHtml.includes('错词本（可打印）') && repHtml.includes('拼写错因分布') && repHtml.includes('导出错词本 Markdown'), 'report renders mistake book');
handleAction('export-mistake-book', null); // 不抛出即通过（Blob/URL 已桩）

// ---- day 2: 9 new + 9 review(day1 offset 1); wrong word scheduled so not extra
startDay(2);
__assert(session.queue.filter(x => x.kind === 'new').length === 9, 'day2 new 9');
__assert(session.queue.filter(x => x.kind === 'review').length === 9, 'day2 review 9');
__assert(session.queue.filter(x => x.kind === 'extra').length === 0, 'day2 extra 0 got ' + session.queue.filter(x => x.kind === 'extra').map(x=>x.w));
let g2 = 0;
while(g2++ < 200){
  if(session.phase === 'learn') handleAction('begin-quiz', null);
  if(session.phase === 'finished') break;
  if(session.phase === 'quiz'){ const item = session.queue[session.idx]; const c = CARD_BY_W[item.w]; handleAction('session-answer', {dataset:{i:String(c.quiz_c.a)}}); handleAction('next-item', null); continue; }
  if(session.phase === 'answered'){ handleAction('next-item', null); continue; }
  break;
}
__assert(state.passedDays['2'], 'day2 finished, phase=' + (session && session.phase));
startDay(3);
const extras = session.queue.filter(x => x.kind === 'extra').map(x => x.w);
__assert(extras.includes(wrongWord), 'extra includes wrongWord ' + wrongWord + ' got ' + JSON.stringify(extras));
__assert(extras.length <= 6, 'extra <=6');
startDay(7);
__assert(session.queue.filter(x => x.kind === 'new').length === 0 && session.queue.filter(x => x.kind === 'review').length > 0, 'day7 checkpoint');

// ---- 状态导出、重载与历史状态迁移（v1.79 的 1.1 与更早的 1.0）
__assert(state.schema === 'cijie-learning-app-state-1.2', 'state schema 1.2');
const exported = JSON.parse(JSON.stringify(state));
localStorage.setItem(STORE_KEY, JSON.stringify(exported));
const reloaded = loadState(); __assert(reloaded && reloaded.cards[wrongWord] && reloaded.schema === 'cijie-learning-app-state-1.2', 'reload state');
localStorage._s = {};
const legacy11 = Object.assign({}, exported, {schema:'cijie-learning-app-state-1.1', version:'1.79.0'});
localStorage.setItem('cijie_learning_loop_v179_state', JSON.stringify(legacy11));
const mig1 = loadState(); __assert(mig1 && mig1.schema === 'cijie-learning-app-state-1.2' && mig1.cards[wrongWord], 'migrate 1.1 from v179 key');
localStorage._s = {};
const legacy10 = Object.assign({}, exported, {schema:'cijie-learning-app-state-1.0', version:'1.78.0'});
localStorage.setItem(STORE_KEY, JSON.stringify(legacy10));
const mig0 = loadState(); __assert(mig0 && mig0.schema === 'cijie-learning-app-state-1.2' && mig0.cards[wrongWord], 'migrate 1.0');
__assert(migrateState({schema:'unknown', cards:{}}) === null, 'reject unknown schema');
__out.ok = true; __out.day1History = state.history.length; __out.wrongWord = wrongWord; __out.transWord = transWord; __out.extras = extras; __out.mistakeWords = mb.map(x=>x.word); __out.plan = {days:plan.days, weeks:plan.weeks};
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
    rep = {"version": "1.80.0", "kind": "offline_app_js_logic_smoke_v180", "synthetic": True, "human_review": False, "ok": True, "detail": detail}
    out = ROOT / "reports" / "v1.18" / "smoke_app_logic_v180.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("APP LOGIC OK", proc.stdout.strip()[-500:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())