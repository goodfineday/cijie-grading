# 三层教学目标优先缺口队列 v1.77.0

> depth 队列只含 noun/verb/adj 实词，按期望义项/短语缺口与词频排序；usage 队列只含功能/话语词，只补用法。G4–G7 学段带对 medium/high 敏感标记词做降权排除（不计入该带队列）。
> 总计 depth 队列 33,938 行 / usage 队列 1,180 行；仅作候选优先级，不直接自动扩写。

## 11 档预设概览

| 预设 | depth 缺口词 | usage 缺口词 | recognition 排除 | 敏感排除 | depth Top 10 |
|---|---:|---:|---:|---:|---|
| primary_basic | 216 | 0 | 18 | 0 | do, dear, father, old, pretty, wood, blue, evening, afraid, arm |
| primary_core | 370 | 0 | 31 | 0 | do, dear, saw, father, old, pretty, understand, wood, blue, evening |
| junior_basic | 714 | 0 | 32 | 0 | man, do, thought, sir, found, fellow, lord, frank, dear, saw |
| junior_core | 867 | 0 | 32 | 0 | man, do, thought, sir, found, fellow, lord, frank, dear, saw |
| senior_compulsory | 1103 | 4 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| senior_basic | 1877 | 22 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| senior_selective | 1966 | 25 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| senior_core | 2324 | 41 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| senior_elective | 2973 | 67 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| cet4_core | 3251 | 89 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |
| cet6_core | 4647 | 191 | 32 | 0 | man, god, dead, death, do, war, thought, sir, found, fellow |

## G1–G7 原始学段带

| 学段 | depth 缺口词 | usage 缺口词 | recognition 排除 | 敏感排除 | depth Top 10 |
|---|---:|---:|---:|---:|---|
| G1 | 147 | 0 | 16 | 0 | do, father, old, blue, evening, afraid, arm, mother, child, house |
| G2 | 223 | 0 | 15 | 0 | dear, saw, pretty, understand, wood, street, different, remember, fine, road |
| G3 | 1189 | 4 | 44 | 0 | man, thought, sir, found, fellow, lord, frank, further, great, money |
| G4 | 1429 | 9 | 13 | 26 | gentleman, possible, present, distance, necessary, sergeant, chimney, railroad, remarked, naughty |
| G5 | 2270 | 57 | 19 | 44 | professor, position, doubtless, appointed, remaining, compelled, developed, disturbed, dressing, mistaken |
| G6 | 3460 | 175 | 16 | 9 | countenance, encampment, missionary, procession, indignation, exclamation, temptation, tenderness, compliance, eagerness |
| G7 | 4912 | 496 | 36 | 14 | ammunition, superintendent, bitterness, inclination, brightness, derivative, plantation, apprenticeship, arithmetic, compliment |
