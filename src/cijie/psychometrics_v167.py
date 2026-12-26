"""补充心理测量模块（v1.67）：2PL MML-EM、信度与 Mantel-Haenszel DIF。

定位：在既有 Rasch 1PL 基础上，提供工具自检级的 2PL 区分度估计、内部一致性信度与
分组 DIF 筛查。所有基于模拟学生作答的结果必须标注 `synthetic=true / human_data=false`，
不得替代真人试点证据。
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .calibration import spearman
from .psychometrics import solve_linear_system


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _logit(p: float) -> float:
    p = min(max(p, 1e-6), 1.0 - 1e-6)
    return math.log(p / (1.0 - p))


def _norm_ppf(p: float) -> float:
    """Acklam 逆正态近似（误差约 1e-9，足够用于求积节点）。"""
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def fit_2pl_mml(
    responses: Sequence[Sequence[Optional[int]]],
    *,
    item_names: Optional[Sequence[str]] = None,
    person_names: Optional[Sequence[str]] = None,
    n_quad: int = 9,
    max_iter: int = 30,
    tol: float = 2e-4,
    alpha_prior_sd: float = 1.0,
    b_prior_sd: float = 3.0,
) -> Dict[str, Any]:
    """2PL 的边际极大似然 EM 估计（正态先验、等距分位求积节点）。

    模型：P(X_ji=1|theta_j)=sigmoid(a_i*(theta_j-b_i)), a_i=exp(alpha_i)。
    返回 item_discrimination / item_difficulty / EAP ability 与近似标准误。
    仅用于工具自检与模拟研究；真人正式标定建议使用专门 IRT 软件复核。
    """
    data: List[List[Optional[int]]] = []
    for row in responses:
        cleaned: List[Optional[int]] = []
        for v in row:
            if v is None:
                cleaned.append(None)
            elif int(v) in (0, 1):
                cleaned.append(int(v))
            else:
                raise ValueError(f"作答值必须为 0/1/None：{v!r}")
        data.append(cleaned)
    n_persons = len(data)
    if n_persons == 0:
        raise ValueError("作答矩阵为空")
    n_items = len(data[0])
    if n_items == 0 or any(len(r) != n_items for r in data):
        raise ValueError("作答矩阵必须是非空矩形")
    if item_names is None:
        item_names = [f"item{i}" for i in range(n_items)]
    if person_names is None:
        person_names = [f"person{j}" for j in range(n_persons)]
    if len(item_names) != n_items or len(person_names) != n_persons:
        raise ValueError("item_names / person_names 长度与矩阵不一致")
    if n_quad < 5:
        raise ValueError("n_quad 至少为 5")

    nodes = [_norm_ppf((q + 0.5) / n_quad) for q in range(n_quad)]
    prior = [1.0 / n_quad] * n_quad

    alpha = [0.0] * n_items
    b: List[float] = []
    obs_cols: List[List[Tuple[int, int]]] = []
    for i in range(n_items):
        pairs = [(j, int(data[j][i])) for j in range(n_persons) if data[j][i] is not None]
        obs_cols.append(pairs)
        if not pairs:
            b.append(0.0)
            continue
        p = (sum(y for _, y in pairs) + 0.5) / (len(pairs) + 1.0)
        b.append(max(-3.5, min(3.5, -_logit(p))))

    inv_alpha_prior = 1.0 / (alpha_prior_sd * alpha_prior_sd)
    inv_b_prior = 1.0 / (b_prior_sd * b_prior_sd)
    converged = False
    iterations = 0
    prev_alpha = list(alpha)
    prev_b = list(b)

    for it in range(1, max_iter + 1):
        iterations = it
        # E-step: posterior weights W[j][q]
        W: List[List[float]] = []
        person_ll = [0.0] * n_persons
        for j in range(n_persons):
            row = data[j]
            obs = [(i, row[i]) for i in range(n_items) if row[i] is not None]
            logp = [0.0] * n_quad
            for q, z in enumerate(nodes):
                s = 0.0
                for i, y in obs:
                    a = math.exp(alpha[i])
                    p = _sigmoid(a * (z - b[i]))
                    s += math.log(p) if y == 1 else math.log(1.0 - p + 1e-300)
                logp[q] = s
            m = max(logp)
            w = [prior[q] * math.exp(logp[q] - m) for q in range(n_quad)]
            total = sum(w)
            W.append([x / total for x in w])
            person_ll[j] = m + math.log(total)

        # M-step: per-item Newton updates on surrogate Q
        for i in range(n_items):
            pairs = obs_cols[i]
            if not pairs:
                continue
            al, bi = alpha[i], b[i]
            for _nr in range(2):
                a = math.exp(al)
                g_al = -al * inv_alpha_prior
                g_b = -bi * inv_b_prior
                h_aa = -inv_alpha_prior
                h_bb = -inv_b_prior
                h_ab = 0.0
                for j, y in pairs:
                    wj = W[j]
                    for q, z in enumerate(nodes):
                        w = wj[q]
                        if w < 1e-12:
                            continue
                        d = z - bi
                        p = _sigmoid(a * d)
                        r = y - p
                        v = p * (1.0 - p)
                        g_al += w * r * a * d
                        g_b += w * (-r * a)
                        h_aa += w * (-v * a * a * d * d + r * a * d)
                        h_bb += w * (-v * a * a)
                        h_ab += w * (v * a * a * d - r * a)
                det = h_aa * h_bb - h_ab * h_ab
                if det > 1e-9 and h_aa < -1e-9 and h_bb < -1e-9:
                    # Newton step = inv(-H) @ g（H 为负定 Hessian）
                    delta_al = ((-h_bb) * g_al + h_ab * g_b) / det
                    delta_b = (h_ab * g_al + (-h_aa) * g_b) / det
                else:
                    delta_al = 0.05 * g_al
                    delta_b = 0.05 * g_b
                delta_al = max(-0.5, min(0.5, delta_al))
                delta_b = max(-1.0, min(1.0, delta_b))
                al = max(-2.5, min(2.0, al + delta_al))
                bi = max(-6.0, min(6.0, bi + delta_b))
                if abs(delta_al) < 1e-5 and abs(delta_b) < 1e-5:
                    break
            alpha[i], b[i] = al, bi

        diff_a = max(abs(alpha[i] - prev_alpha[i]) for i in range(n_items))
        diff_b = max(abs(b[i] - prev_b[i]) for i in range(n_items))
        prev_alpha = list(alpha)
        prev_b = list(b)
        if it >= 3 and diff_a < tol and diff_b < tol:
            converged = True
            break

    # final EAP abilities + final posterior
    abilities: List[float] = []
    post_sd: List[float] = []
    final_W: List[List[float]] = []
    for j in range(n_persons):
        row = data[j]
        obs = [(i, row[i]) for i in range(n_items) if row[i] is not None]
        logp = []
        for z in nodes:
            s = 0.0
            for i, y in obs:
                a = math.exp(alpha[i])
                p = _sigmoid(a * (z - b[i]))
                s += math.log(p) if y == 1 else math.log(1.0 - p + 1e-300)
            logp.append(s)
        m = max(logp)
        w = [prior[q] * math.exp(logp[q] - m) for q in range(n_quad)]
        total = sum(w)
        w = [x / total for x in w]
        final_W.append(w)
        eap = sum(w[q] * nodes[q] for q in range(n_quad))
        var = sum(w[q] * (nodes[q] - eap) ** 2 for q in range(n_quad))
        abilities.append(round(eap, 4))
        post_sd.append(round(math.sqrt(max(var, 0.0)), 4))

    # approximate SE from final observed Hessian of surrogate Q
    out_items: List[Dict[str, Any]] = []
    for i in range(n_items):
        pairs = obs_cols[i]
        a = math.exp(alpha[i])
        g_al = -alpha[i] * inv_alpha_prior
        g_b = -b[i] * inv_b_prior
        h_aa = -inv_alpha_prior
        h_bb = -inv_b_prior
        h_ab = 0.0
        for j, y in pairs:
            for q, z in enumerate(nodes):
                w = final_W[j][q]
                if w < 1e-12:
                    continue
                d = z - b[i]
                p = _sigmoid(a * d)
                r = y - p
                v = p * (1.0 - p)
                g_al += w * r * a * d
                g_b += w * (-r * a)
                h_aa += w * (-v * a * a * d * d + r * a * d)
                h_bb += w * (-v * a * a)
                h_ab += w * (v * a * a * d - r * a)
        info = [[-h_aa, -h_ab], [-h_ab, -h_bb]]
        det = info[0][0] * info[1][1] - info[0][1] ** 2
        se_alpha = se_b = None
        if det > 1e-12:
            se_alpha = round(math.sqrt(info[1][1] / det), 4)
            se_b = round(math.sqrt(info[0][0] / det), 4)
        n_obs = len(pairs)
        out_items.append({
            "item_id": item_names[i],
            "alpha": round(alpha[i], 4),
            "discrimination": round(a, 4),
            "difficulty": round(b[i], 4),
            "alpha_se": se_alpha,
            "difficulty_se": se_b,
            "n_obs": n_obs,
            "p_correct": round(sum(y for _, y in pairs) / n_obs, 4) if n_obs else None,
        })
    return {
        "model": "2PL_MML_EM_normal_prior",
        "converged": converged,
        "iterations": iterations,
        "n_persons": n_persons,
        "n_items": n_items,
        "n_quad": n_quad,
        "nodes": [round(z, 4) for z in nodes],
        "loglik_marginal": round(sum(person_ll), 4),
        "item_parameters": out_items,
        "person_abilities": [{"person_id": person_names[j], "theta_eap": abilities[j], "posterior_sd": post_sd[j]} for j in range(n_persons)],
        "discrimination_summary": {
            "mean": round(sum(x["discrimination"] for x in out_items) / n_items, 4),
            "min": min(x["discrimination"] for x in out_items),
            "max": max(x["discrimination"] for x in out_items),
        },
        "note": "2PL 为自研纯 Python MML-EM 实现，仅用于研究与模拟自检；标准误为 Laplace 近似。",
    }


def cronbach_alpha(responses: Sequence[Sequence[Optional[int]]]) -> Optional[float]:
    """Cronbach alpha（仅用完整作答者）。"""
    rows = [[int(x) for x in r] for r in responses if r and all(x is not None for x in r)]
    if len(rows) < 3:
        return None
    n_items = len(rows[0])
    if n_items < 2:
        return None
    k = n_items
    item_vars = []
    for i in range(k):
        vals = [r[i] for r in rows]
        m = sum(vals) / len(vals)
        item_vars.append(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))
    totals = [sum(r) for r in rows]
    mt = sum(totals) / len(totals)
    total_var = sum((v - mt) ** 2 for v in totals) / (len(totals) - 1)
    if total_var <= 1e-12:
        return None
    return round((k / (k - 1)) * (1 - sum(item_vars) / total_var), 4)


def split_half_reliability(responses: Sequence[Sequence[Optional[int]]]) -> Optional[Dict[str, float]]:
    """奇偶分半 + Spearman-Brown 校正（仅用完整作答者）。"""
    rows = [[int(x) for x in r] for r in responses if r and all(x is not None for x in r)]
    if len(rows) < 5:
        return None
    k = len(rows[0])
    if k < 2:
        return None
    odd = [sum(r[i] for i in range(0, k, 2)) for r in rows]
    even = [sum(r[i] for i in range(1, k, 2)) for r in rows]
    r = spearman(odd, even)
    if r is None:
        return None
    sb = 2 * r / (1 + r) if r > -1 else None
    return {"odd_even_spearman": round(r, 4), "spearman_brown": round(sb, 4) if sb is not None else None}


def mantel_haenszel_dif(
    responses: Sequence[Sequence[Optional[int]]],
    groups: Sequence[str],
    *,
    item_names: Optional[Sequence[str]] = None,
    n_strata: int = 10,
) -> Dict[str, Any]:
    """Mantel-Haenszel DIF（按总分十分位分层，CMH 卡方，ETS delta 分类）。

    delta_MH = -2.35 * ln(OR_MH)。delta 为正表示 group B 相对更占优（在同等总分下），
    为负表示 group A 更占优。分类：C: p<0.001 且 |delta|>=1.5；B: p<0.05 且 |delta|>=1.0；否则 A。
    """
    n_persons = len(responses)
    if n_persons != len(groups):
        raise ValueError("groups 长度需与作答矩阵行数一致")
    n_items = len(responses[0]) if n_persons else 0
    if item_names is None:
        item_names = [f"item{i}" for i in range(n_items)]
    uniq = sorted(set(groups))
    if len(uniq) != 2:
        raise ValueError("DIF 需要恰好两个组别")
    gA, gB = uniq
    totals = [sum(int(x) for x in r if x is not None) for r in responses]
    lo, hi = min(totals), max(totals)
    span = max(hi - lo + 1, 1)
    strata: List[int] = []
    for t in totals:
        s = min(n_strata - 1, int((t - lo) * n_strata / span))
        strata.append(s)

    out = []
    for i in range(n_items):
        sum_ad_n = 0.0
        sum_bc_n = 0.0
        sum_a = 0.0
        sum_e = 0.0
        sum_v = 0.0
        for s in range(n_strata):
            a = b = c = d = 0
            for j in range(n_persons):
                if strata[j] != s or responses[j][i] is None:
                    continue
                y = int(responses[j][i])
                if groups[j] == gA:
                    if y == 1:
                        a += 1
                    else:
                        b += 1
                else:
                    if y == 1:
                        c += 1
                    else:
                        d += 1
            n = a + b + c + d
            if n == 0:
                continue
            if min(a, b, c, d) == 0:
                a2, b2, c2, d2 = a + 0.5, b + 0.5, c + 0.5, d + 0.5
            else:
                a2, b2, c2, d2 = float(a), float(b), float(c), float(d)
            n2 = a2 + b2 + c2 + d2
            sum_ad_n += a2 * d2 / n2
            sum_bc_n += b2 * c2 / n2
            r1 = a + b
            r2 = c + d
            c1 = a + c
            c2 = b + d
            if r1 and r2 and c1 and c2:
                e = r1 * c1 / n
                v = r1 * r2 * c1 * c2 / (n * n * (n - 1)) if n > 1 else 0.0
                sum_a += a
                sum_e += e
                sum_v += v
        if sum_ad_n <= 0 or sum_bc_n <= 0:
            mh_or = None
            delta = None
            chi2 = None
            p = None
            ets = "NA"
        else:
            mh_or = sum_ad_n / sum_bc_n
            delta = -2.35 * math.log(mh_or)
            stat = abs(sum_a - sum_e)
            chi2 = ((max(0.0, stat - 0.5)) ** 2) / sum_v if sum_v > 1e-12 else 0.0
            p = math.erfc(math.sqrt(max(chi2, 0.0) / 2.0))
            if p < 0.001 and abs(delta) >= 1.5:
                ets = "C"
            elif p < 0.05 and abs(delta) >= 1.0:
                ets = "B"
            else:
                ets = "A"
        out.append({
            "item_id": item_names[i],
            "mh_odds_ratio": None if mh_or is None else round(mh_or, 4),
            "delta_mh": None if delta is None else round(delta, 4),
            "cmh_chi2": None if chi2 is None else round(chi2, 4),
            "p_value": None if p is None else round(p, 6),
            "ets_class": ets,
        })
    flagged = [x for x in out if x["ets_class"] in ("B", "C")]
    return {
        "method": "Mantel-Haenszel + CMH chi-square (total-score deciles, 0.5 continuity for zero cells)",
        "groups": [gA, gB],
        "n_strata": n_strata,
        "n_items": n_items,
        "delta_definition": "delta_MH = -2.35*ln(OR_MH); 正值表示组 B 在同等总分下更占优",
        "flagged_count": len(flagged),
        "flagged_items": flagged,
        "items": out,
        "caveat": "DIF 结果依赖样本量、分层与组别定义；模拟数据中的 DIF 为注入效应，用于检验管线灵敏度，不是真人群体公平性证据。",
    }


__all__ = ["fit_2pl_mml", "cronbach_alpha", "split_half_reliability", "mantel_haenszel_dif"]