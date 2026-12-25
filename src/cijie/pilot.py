"""Pilot Kit：为真实学生小样本效度研究生成可直接使用的采集包（v1.56）。

``pilot init`` 只生成模板与协议，不伪造任何作答；``pilot analyze`` 对采集到的匿名日志运行
Rasch/CJI 分析。真实队列必须显式 ``--attest-real``，合成演示只能用于工具自检。
"""

from __future__ import annotations

import csv
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

from . import __algorithm_version__, __version__
from .efficacy import analyze_file
from .grade_alignment import SCHOOL_PRESETS, select_school_preset
from .sdk import _rows

TEMPLATE_HEADER = ["participant_id", "item_id", "correct", "group", "grade"]


def _as_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def sample_pilot_items(preset: str, n_items: int, *, seed: int = 42) -> List[Dict[str, Any]]:
    """按 CJI 四分位分层抽样，确保题项覆盖预设内的易—中—难区间。"""
    if preset not in SCHOOL_PRESETS:
        raise ValueError(f"未知 preset: {preset!r}")
    if n_items < 1:
        raise ValueError("n_items 必须 >= 1")
    rows = select_school_preset(list(_rows()), preset)
    if n_items > len(rows):
        raise ValueError(f"题项数 {n_items} 超过预设 {preset} 的词数 {len(rows)}")
    ordered = sorted(rows, key=lambda r: (_as_float(r.get("cji")), str(r.get("word", ""))))
    rng = random.Random(seed)
    n = len(ordered)
    strata: List[List[Mapping[str, str]]] = [ordered[i * n // 4:(i + 1) * n // 4] for i in range(4)]
    base, rem = divmod(n_items, 4)
    picked: List[Mapping[str, str]] = []
    for i, stratum in enumerate(strata):
        want = base + (1 if i < rem else 0)
        want = min(want, len(stratum))
        picked.extend(rng.sample(list(stratum), want))
    # 若某个分层不足，按全局随机补齐
    if len(picked) < n_items:
        used = {str(r.get("word", "")) for r in picked}
        rest = [r for r in ordered if str(r.get("word", "")) not in used]
        picked.extend(rng.sample(rest, n_items - len(picked)))
    picked = picked[:n_items]
    picked.sort(key=lambda r: (_as_float(r.get("cji")), str(r.get("word", ""))))
    return [
        {
            "item_id": str(r.get("word", "")).strip().lower(),
            "word": str(r.get("word", "")).strip().lower(),
            "ipa": str(r.get("ipa", "")).strip(),
            "pos": str(r.get("pos", "")).strip(),
            "cji": _as_float(r.get("cji")),
            "cji_low": _as_float(r.get("cji_low")),
            "cji_high": _as_float(r.get("cji_high")),
            "gai": _as_float(r.get("gai")),
            "grade_band": r.get("grade_band", ""),
            "grade_band_zh": r.get("grade_band_zh", ""),
            "zipf": _as_float(r.get("zipf")),
        }
        for r in picked
    ]


def _protocol_text(preset: str, participants: int, items: int, seed: int) -> str:
    label = SCHOOL_PRESETS[preset].get("label", preset)
    return f"""# CiJie 真实学习效度 Pilot Kit（v{__version__}）

- 目标预设：`{preset}`（{label}）
- 模板规模：{participants} 名参与者 × {items} 个题项；随机种子 {seed}
- 生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

> 本目录只是**空白采集模板**，不包含任何真实学生作答，也不是效度证据。模板中的
> `p001...` 是占位匿名 ID，请勿写入姓名、手机号、邮箱、学号、身份证号等可识别信息。

## 1. 采集前

1. 阅读 `docs/REAL_VALIDATION_PLAYBOOK.md`，确认监护人/学校知情同意与本地法规要求。
2. 在 `preregistration_template.md` 填写研究假设、样本、主要终点、排除标准与停止规则；开始分析前不再改动。
3. 检查 `pilot_items.tsv` 的题项是否适合目标学生；如需替换，记录替换原因并保持分层覆盖。
4. 给每名学生分配匿名 `participant_id`（如 `p001`），映射表只保存在本地受控位置，不上传、不入库。

## 2. 采集

- 逐个题项作答，`correct` 只填 `0` 或 `1`；同一学生同一题项只保留首次作答（或按预注册规则处理）。
- `group` 可填学校/地区/班级等粗粒度代码；`grade` 可填年级；不确定可留空。
- 不采集自由文本、录音、IP、设备指纹；原始日志只留在本地最小必要范围。
- 若使用本地 API 采集，运行 `cijie serve --data-dir <目录>`，向 `POST /v1/responses` 提交
  `{{"participant_id":"p001","item_id":"apple","correct":1}}`；服务端会拒绝疑似 PII 并去重。

## 3. 分析

```powershell
$env:PYTHONUTF8 = "1"
cijie pilot analyze --input responses.csv --out reports/pilot --cohort real --attest-real
```

- `--cohort real` 必须同时提供 `--attest-real`，表示你确认输入是已获知情同意、去标识化的真实作答。
- 样本门槛：pilot ≥50 人 / ≥100 词 / ≥1,000 次作答；formal ≥100 人 / ≥300 词 / ≥10,000 次作答。
- 未达门槛时仍会输出结果，但 `sample_adequacy=insufficient`，`real_evidence=false`，不得宣称效度成立。
- 合成演示只用于工具自检：`--cohort synthetic_demo` 强制 `synthetic=true`，不得写入论文或宣传。

## 4. 结果解读边界

- Spearman ρ(Rasch, CJI) 支持排序一致性，不等同官方课标效度、因果效应或长期学习成效。
- Rasch 会自动剔除全对/全错题项；若大量题项被剔除，说明选词过易或过难。
- 原始 CSV 不得提交到 Git；只提交脱敏后的聚合报告。
"""


def _prereg_text() -> str:
    return """# 预注册模板（开始采集前填写并冻结）

- 研究问题：
- 主要假设（例：Rasch 词项难度与 CJI 的 Spearman ρ ≥ 0.5）：
- 次要假设：
- 目标人群与纳排标准：
- 样本量目标（人数 / 题项数 / 作答次数）：
- 题项抽样规则（预设、分层、替换规则）：
- 主要终点与统计方法（Rasch 模型、相关、bootstrap 次数、DIF）：
- 缺失与重复作答处理规则：
- 停止规则：
- 隐私与知情同意安排：
- 预注册日期与版本：

> 分析开始后不得根据数据结果修改主要假设与主要终点；偏离预注册的内容必须在报告中披露。
"""


def write_pilot_kit(
    out_dir: Path | str,
    *,
    preset: str = "junior_core",
    participants: int = 50,
    items: int = 100,
    seed: int = 42,
) -> Dict[str, Any]:
    """生成可直接分发/填写的 Pilot Kit（空白作答模板、题项表、协议与预注册模板）。"""
    if participants < 1:
        raise ValueError("participants 必须 >= 1")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sampled = sample_pilot_items(preset, items, seed=seed)
    participant_ids = [f"p{i:0{max(3, len(str(participants)))}d}" for i in range(1, participants + 1)]

    items_path = out / "pilot_items.tsv"
    item_fields = ["item_id", "word", "ipa", "pos", "cji", "cji_low", "cji_high", "gai", "grade_band", "grade_band_zh", "zipf"]
    with items_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=item_fields, delimiter="\t")
        w.writeheader()
        for r in sampled:
            w.writerow({k: r.get(k) for k in item_fields})

    template_path = out / "responses_template.csv"
    with template_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(TEMPLATE_HEADER)
        for pid in participant_ids:
            for r in sampled:
                w.writerow([pid, r["item_id"], "", "", ""])

    protocol_path = out / "pilot_protocol.md"
    protocol_path.write_text(_protocol_text(preset, participants, items, seed), encoding="utf-8")
    prereg_path = out / "preregistration_template.md"
    prereg_path.write_text(_prereg_text(), encoding="utf-8")

    # 分层计数（用于判断抽样是否覆盖易—中—难）
    quartiles = sorted(_as_float(r["cji"]) for r in sampled)
    strata_counts: Dict[str, int] = {}
    if quartiles:
        q1, q2, q3 = quartiles[len(quartiles) // 4], quartiles[len(quartiles) // 2], quartiles[3 * len(quartiles) // 4]
        for r in sampled:
            c = _as_float(r["cji"])
            key = "Q1_easy" if c <= q1 else "Q2_low_mid" if c <= q2 else "Q3_high_mid" if c <= q3 else "Q4_hard"
            strata_counts[key] = strata_counts.get(key, 0) + 1

    manifest = {
        "schema": "cijie-pilot-kit-1.0",
        "version": __version__,
        "algorithm_version": __algorithm_version__,
        "preset": preset,
        "preset_label": SCHOOL_PRESETS[preset].get("label", preset),
        "participants": participants,
        "items": items,
        "seed": seed,
        "contains_real_data": False,
        "note": "空白采集模板，不含真实学生作答；p001... 为占位匿名 ID。",
        "strata_counts": strata_counts,
        "files": {
            "items": "pilot_items.tsv",
            "responses_template": "responses_template.csv",
            "protocol": "pilot_protocol.md",
            "preregistration": "preregistration_template.md",
        },
        "thresholds": {"pilot": {"participants": 50, "items": 100, "responses": 1000}, "formal": {"participants": 100, "items": 300, "responses": 10000}},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["out_dir"] = str(out)
    return manifest


def analyze_pilot(
    input_path: Path | str,
    out_dir: Path | str,
    *,
    cohort: str = "real",
    attested: bool = False,
    lexicon_path: Optional[Path | str] = None,
    min_matched: int = 20,
) -> Dict[str, Any]:
    return analyze_file(
        Path(input_path),
        Path(out_dir),
        lexicon_path=Path(lexicon_path) if lexicon_path else None,
        cohort=cohort,
        attested=attested,
        min_matched=min_matched,
    )


__all__ = ["TEMPLATE_HEADER", "sample_pilot_items", "write_pilot_kit", "analyze_pilot"]