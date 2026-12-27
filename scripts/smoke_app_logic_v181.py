"""v1.81 离线学习应用 JS 逻辑冒烟：在 Node 桩 DOM 中模拟 6 周计划、拼写/翻译反馈、错词本、听写专项、多档案、报告/备份与状态迁移。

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
    html_path = ROOT / "dist" / "cijie-learning-loop-v1.81.html"
    if not html_path.exists():
        print("FAILED: dist/cijie-learning-loop-v1.81.html missing")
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
global.alert = function(){{}}; global.confirm = function(){{ return false; }}; global.prompt = function(){{ return '测试档案'; }};
global.Blob = class {{ constructor(parts){{ this.parts=parts; }} }};
global.URL = {{ createObjectURL(){{ return 'blob:x'; }}, revokeObjectURL(){{}} }};
global.FileReader = class {{}};
__elems['cijie-data'] = {{ textContent: {data_literal} }};
"""
    tests = r"""
const __out = {steps:[]};
function __assert(cond, msg){ if(!cond) throw new Error(msg); }
__assert(DATA.cards.length === 300, 'cards 300 got ' + DATA.cards.length);
__assert(DATA.version === '1.81.0', 'data version ' + DATA.version);
__assert(DATA.app_schema === 'cijie-learning-app-state-1.3', 'app schema 1.3');
__assert((DATA.legacy_app_schemas || []).includes('cijie-learning-app-state-1.2') && DATA.legacy_app_schemas.includes('cijie-learning-app-state-1.1') && DATA.legacy_app_schemas.includes('cijie-learning-app-state-1.0'), 'legacy schemas');
__assert((DATA.weekly_output_tasks || []).length === 6 && DATA.report_schema === 'cijie-learning-report-1.0' && DATA.backup_schema === 'cijie-learning-app-backup-1.0', 'v181 course kit fields');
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
for(const v of ['home','plan','read','dictation','report','about','diag']){ showView(v); }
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

// ---- 报告、听写专项、多档案与备份（v1.81）
__assert(state.schema === 'cijie-learning-app-state-1.3', 'state schema 1.3');
showView('report');
const repHtmlV181 = __elems['view-report'].innerHTML || '';
__assert(repHtmlV181.includes('错词本（可打印）') && repHtml.includes('拼写错因分布') && repHtml.includes('家长一页纸') && repHtml.includes('教师观察摘要') && repHtml.includes('周输出任务'), 'report renders v181 sections');
const rm = reportModel();
__assert(rm.week === 1 && rm.task && rm.task.week === 1 && rm.strengths.length >= 1 && rm.nextSteps.length >= 1, 'report model');
const reportMd = learningReportMarkdown();
__assert(reportMd.includes('家长一页纸') && reportMd.includes('教师观察摘要') && reportMd.includes('6 周结营摘要') && reportMd.includes('本周输出任务') && reportMd.includes('synthetic=true / human_review=false'), 'report markdown');
handleAction('export-report', null); handleAction('export-json', null); handleAction('export-mistake-book', null);

startDictation();
__assert(dictation && dictation.queue.length === 10 && dictation.queue[0] === wrongWord, 'dictation queue starts with wrong word got ' + JSON.stringify(dictation && dictation.queue.slice(0,3)));
const dword = dictation.queue[0]; const dc = CARD_BY_W[dword];
__elems['dictationInput'] = __mk('dictationInput'); __elems['dictationInput'].value = dc.w + 'x';
handleAction('dictation-check', null);
__assert(dictation.answered === true && dictation.diag && dictation.diag.correct === false, 'dictation wrong diagnosed');
const lastH = state.history[state.history.length-1];
__assert(lastH.mode === 'dictation' && lastH.kind === 'spell' && lastH.type === 'production' && lastH.error_type === 'extra_letter', 'dictation history');
__assert(state.dictation && state.dictation.attempts === 1 && state.dictation.correct === 0, 'dictation counters');
handleAction('dictation-next', null);
for(let i=1;i<10;i++){
  const w = dictation.queue[dictation.idx]; const c = CARD_BY_W[w];
  __elems['dictationInput'] = __mk('dictationInput'); __elems['dictationInput'].value = c.w;
  handleAction('dictation-check', null);
  __assert(dictation.diag && dictation.diag.correct === true, 'dictation right ' + w);
  handleAction('dictation-next', null);
}
__assert(dictation.finished === true && dictation.answers.length === 10 && dictationStats().total === 10 && dictationStats().correct === 9, 'dictation finished got ' + JSON.stringify(dictationStats()));

const beforeCount = profileStore.profiles.length;
const oldName = activeProfile().name;
newProfile();
__assert(profileStore.profiles.length === beforeCount + 1 && activeProfile().name === '测试档案', 'new profile created');
__assert(Object.keys(state.cards).length === 0 && state.history.length === 0, 'new profile state isolated');
const secondId = activeProfile().id;
switchProfile(profileStore.profiles[0].id);
__assert(activeProfile().name === oldName && state.history.length > 0 && state.passedDays['1'] && dictationStats().total === 10, 'switch back restores first profile state');
switchProfile(secondId);
__assert(state.history.length === 0 && activeProfile().name === '测试档案', 'switch to second profile');

// ---- 备份信封导出/导入（当前档案与全部档案）
saveState();
const backup = {schema:BACKUP_SCHEMA, app_version:DATA.version, active_id:profileStore.active_id, profiles:profileStore.profiles.map(p => ({id:p.id, name:p.name, created:p.created, updated:p.updated, state:JSON.parse(JSON.stringify(p.state))}))};
const backupText = JSON.stringify(backup);
const oldProfiles = JSON.parse(JSON.stringify(profileStore));
const fakeEv = {target:{files:[{__text:backupText}], value:'x'}};
global.FileReader = class { readAsText(file){ this.result = file.__text; this.onload(); } };
handleImport(fakeEv);
__assert(profileStore.profiles.length === oldProfiles.profiles.length && state.schema === 'cijie-learning-app-state-1.3', 'backup envelope import');
switchProfile(profileStore.profiles[0].id);
__assert(state.cards[wrongWord], 'switched to learning profile after backup import');
// 单档案兼容导入（v1.80 状态）
const singleState = Object.assign({}, JSON.parse(JSON.stringify(state)), {schema:'cijie-learning-app-state-1.2', version:'1.80.0'});
handleImport({target:{files:[{__text:JSON.stringify(singleState)}], value:'x'}});
__assert(state.schema === 'cijie-learning-app-state-1.3' && state.version === '1.81.0', 'single v1.80 state import migrated');

// ---- 历史状态迁移：v1.80 的 1.2、v1.79 的 1.1 与更早的 1.0
const exported = JSON.parse(JSON.stringify(state));
localStorage._s = {};
localStorage.setItem('cijie_learning_loop_v180_state', JSON.stringify(Object.assign({}, exported, {schema:'cijie-learning-app-state-1.2', version:'1.80.0'})));
const ps12 = loadProfileStore(); __assert(ps12.profiles.length === 1 && ps12.profiles[0].state.schema === 'cijie-learning-app-state-1.3' && ps12.profiles[0].state.cards[wrongWord], 'migrate 1.2 from v180 key');
localStorage._s = {};
localStorage.setItem('cijie_learning_loop_v179_state', JSON.stringify(Object.assign({}, exported, {schema:'cijie-learning-app-state-1.1', version:'1.79.0'})));
const ps11 = loadProfileStore(); __assert(ps11.profiles.length === 1 && ps11.profiles[0].state.schema === 'cijie-learning-app-state-1.3' && ps11.profiles[0].state.dictation, 'migrate 1.1 from v179 key');
localStorage._s = {};
localStorage.setItem('cijie_learning_loop_v178_state', JSON.stringify(Object.assign({}, exported, {schema:'cijie-learning-app-state-1.0', version:'1.78.0'})));
const ps10 = loadProfileStore(); __assert(ps10.profiles.length === 1 && ps10.profiles[0].state.schema === 'cijie-learning-app-state-1.3', 'migrate 1.0 from v178 key');
__assert(migrateState({schema:'unknown', cards:{}}) === null, 'reject unknown schema');
__out.ok = true; __out.day1History = state.history.length; __out.wrongWord = wrongWord; __out.transWord = transWord; __out.extras = extras; __out.mistakeWords = mb.map(x=>x.word); __out.plan = {days:plan.days, weeks:plan.weeks}; __out.profiles = profileStore.profiles.length; __out.reportWeek = rm.week; __out.dictation = dictationStats();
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
    rep = {"version": "1.81.0", "kind": "offline_app_js_logic_smoke_v181", "synthetic": True, "human_review": False, "ok": True, "detail": detail}
    out = ROOT / "reports" / "v1.18" / "smoke_app_logic_v181.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("APP LOGIC OK", proc.stdout.strip()[-500:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
