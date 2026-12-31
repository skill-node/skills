#!/usr/bin/env python3
"""BS 指数评分器。纯标准库，无需 API key。

把模型的两个判断（语义荒谬度、库外黑话）和原文一起喂进来，
机械算出最终 BS 指数。公式见 references/scoring.md，
词库与常数来自 scripts/jargon.json。

用法：
    python3 scripts/score.py --text-file weekly.md --logic 68 --extra "向上管理,心力"
    cat weekly.md | python3 scripts/score.py --logic 68 --locale cn
    python3 scripts/score.py --text-file jd.txt --logic 40 --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DATA = SKILL_ROOT / "scripts" / "jargon.json"

MASK = "\x00"


def load_data() -> dict:
    if not DATA.exists():
        sys.exit(f"找不到 {DATA}，请检查技能包是否完整")
    return json.loads(DATA.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# 词库匹配
# --------------------------------------------------------------------------

def analyze_jargon(text: str, data: dict, locale: str) -> dict:
    """L3 → L2 → L1 依次匹配，命中片段掩码后再匹配下一级。

    中文先掩掉安全白名单命中的字符 —— 「党建工作台账汇总」里只有「台账汇总」计分。
    英文按词边界匹配，避免 "ping" 命中 "shipping"。
    """
    is_en = locale == "en"
    safe = text.lower() if is_en else text
    filtered: list[str] = []

    if not is_en:
        for term in data["safety"]["whitelist"]:
            if term in safe:
                filtered.append(term)
                safe = safe.replace(term, MASK * len(term))

    matches = []
    levels = data["jargon"]["en" if is_en else "cn"]
    for level in ("L3", "L2", "L1"):
        conf = levels[level]
        for word in sorted(conf["words"], key=len, reverse=True):
            pattern = rf"\b{re.escape(word)}\b" if is_en else re.escape(word)
            regex = re.compile(pattern, re.IGNORECASE if is_en else 0)
            found = regex.findall(safe)
            if found:
                matches.append({
                    "word": word,
                    "level": level,
                    "weight": conf["weight"],
                    "count": len(found),
                })
                safe = regex.sub(lambda m: MASK * len(m.group()), safe)

    return {
        "matches": matches,
        "weightedSum": sum(m["weight"] * m["count"] for m in matches),
        "totalCount": sum(m["count"] for m in matches),
        "filteredWords": filtered,
    }


def detect_penalties(text: str, data: dict, locale: str) -> dict:
    is_en = locale == "en"
    haystack = text.lower() if is_en else text
    hits = []
    for category, conf in data["penalties"]["en" if is_en else "cn"].items():
        matched = [w for w in conf["words"]
                   if (w.lower() if is_en else w) in haystack]
        if matched:
            hits.append({
                "category": category,
                "label": conf["label"],
                "emoji": conf["emoji"],
                "matchedWords": matched,
                "penalty": conf["penalty"],
            })
    return {"hits": hits, "totalPenalty": sum(h["penalty"] for h in hits)}


# --------------------------------------------------------------------------
# 复合评分
# --------------------------------------------------------------------------

def calculate(text: str, logic_intensity: int, extras: list[str],
              data: dict, locale: str, confirmed_terms=None, confirmed_penalties=None) -> dict:
    c = data["scoring"]
    jargon = analyze_jargon(text, data, locale)
    penalties = detect_penalties(text, data, locale)
    # A lexical hit is a candidate, not proof that the term is empty or a
    # condition is actually present. Count only contextually confirmed hits.
    if confirmed_terms is not None:
        jargon["matches"] = [m for m in jargon["matches"] if m["word"].casefold() in confirmed_terms]
        jargon["weightedSum"] = sum(m["weight"] * m["count"] for m in jargon["matches"])
        jargon["totalCount"] = sum(m["count"] for m in jargon["matches"])
    if confirmed_penalties is not None:
        penalties["hits"] = [h for h in penalties["hits"] if h["category"] in confirmed_penalties]
        penalties["totalPenalty"] = sum(h["penalty"] for h in penalties["hits"])

    total_weighted = jargon["weightedSum"] + len(extras) * c["AI_EXTRA_WEIGHT"]
    length_factor = max(1.0, len(text) / 100)
    raw_density = total_weighted / length_factor
    jargon_score = min(100.0, max(0.0,
                                  (raw_density - c["DENSITY_BASE"]) * c["DENSITY_SCALE"]))

    composite_raw = (logic_intensity * c["LOGIC_WEIGHT"]
                     + jargon_score * c["JARGON_WEIGHT"]
                     + penalties["totalPenalty"])
    # 地板：模型的语义判断不会被词库的沉默否决掉
    final_score = round(min(100.0, max(0.0, max(composite_raw, logic_intensity))))

    return {
        "finalScore": final_score,
        "logicIntensity": logic_intensity,
        "jargonScore": round(jargon_score),
        "penaltyScore": penalties["totalPenalty"],
        "compositeRaw": round(composite_raw),
        "band": band_for(final_score, locale),
        "jargonAnalysis": jargon,
        "aiExtras": extras,
        "penalties": penalties,
        "textLength": len(text),
    }


BANDS_CN = [(20, "低荒谬度"), (50, "混合型"), (80, "较高荒谬度"),
            (100, "极高荒谬度")]
BANDS_EN = [(20, "Low"), (50, "Mixed"), (80, "High"),
            (100, "Very high")]


def band_for(score: int, locale: str) -> str:
    for ceiling, label in (BANDS_EN if locale == "en" else BANDS_CN):
        if score <= ceiling:
            return label
    return ""


# --------------------------------------------------------------------------
# 输出
# --------------------------------------------------------------------------

def render(result: dict, locale: str) -> str:
    is_en = locale == "en"
    sep = ", " if is_en else "、"
    j = result["jargonAnalysis"]
    lines = []

    if is_en:
        lines.append(f"BS Index  {result['finalScore']}/100  — {result['band']}")
        lines.append("")
        lines.append(f"  Semantic absurdity  {result['logicIntensity']:>3}/100   weight 60%")
        lines.append(f"  Jargon density      {result['jargonScore']:>3}/100   weight 40%")
        lines.append(f"  Behavior penalty    +{result['penaltyScore']:<2}")
    else:
        lines.append(f"BS 指数  {result['finalScore']}/100  — {result['band']}")
        lines.append("")
        lines.append(f"  语义荒谬度  {result['logicIntensity']:>3}/100   占比 60%")
        lines.append(f"  黑话密度    {result['jargonScore']:>3}/100   占比 40%")
        lines.append(f"  行为惩罚    +{result['penaltyScore']:<2}")

    if j["matches"]:
        lines.append("")
        lines.append("Jargon hits:" if is_en else "词库命中：")
        for m in sorted(j["matches"], key=lambda x: (-x["weight"], -x["count"])):
            times = "×" + str(m["count"]) if m["count"] > 1 else ""
            lines.append(f"  {m['level']}  {m['word']}{times}")
    if result["aiExtras"]:
        label = "Outside dictionary:" if is_en else "库外发现："
        lines.append(f"  {label} " + ", ".join(result["aiExtras"]))

    if result["penalties"]["hits"]:
        lines.append("")
        lines.append("Penalties:" if is_en else "行为惩罚：")
        for h in result["penalties"]["hits"]:
            lines.append(f"  {h['emoji']} {h['label']}  +{h['penalty']}  "
                         + sep.join(h["matchedWords"]))

    if j["filteredWords"]:
        lines.append("")
        uniq = sorted(set(j["filteredWords"]))
        lines.append(("Safety-filtered (excluded from scoring): " if is_en
                      else "安全过滤（已排除，不计分）：") + sep.join(uniq))
        masked = sum(len(w) for w in j["filteredWords"])
        if result["textLength"] and masked / result["textLength"] >= 0.15:
            lines.append(("  ⚠ Whitelist coverage is high — check whether this "
                          "should exit entirely (see references/safety.md)") if is_en
                         else "  ⚠ 白名单覆盖率偏高，先确认这份材料是否该整体退出"
                              "（见 references/safety.md）")

    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(
        description="BS 指数评分器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="--logic 和 --extra 是模型读完文本后的判断，其余全部机械计算。",
    )
    p.add_argument("--text-file", type=Path, help="待评分的材料；省略则从 stdin 读")
    p.add_argument("--logic", type=int, required=True,
                   help="语义荒谬度 0-100（模型给出）")
    p.add_argument("--extra", default="",
                   help="词库之外发现的黑话，逗号分隔（模型给出）")
    p.add_argument("--locale", choices=("cn", "en"), default="cn")
    p.add_argument("--json", action="store_true", help="输出机器可读的 JSON")
    p.add_argument("--preview", action="store_true", help="仅列出未经语境核实的候选命中，不计算分数")
    p.add_argument("--confirmed-terms", default="", help="经语境确认的词库命中，逗号分隔")
    p.add_argument("--confirmed-penalties", default="", help="经语境确认的惩罚类别键，逗号分隔")
    args = p.parse_args()

    if not 0 <= args.logic <= 100:
        sys.exit(f"--logic 要在 0-100 之间，收到 {args.logic}")

    if args.text_file:
        if not args.text_file.exists():
            sys.exit(f"找不到文件：{args.text_file}")
        text = args.text_file.read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    if not text.strip():
        sys.exit("材料是空的")

    if args.preview:
        data = load_data()
        print(json.dumps({"candidateJargon": analyze_jargon(text, data, args.locale),
                          "candidatePenalties": detect_penalties(text, data, args.locale)},
                         ensure_ascii=False, indent=2))
        return 0
    extras = list(dict.fromkeys(w.strip() for w in args.extra.split(",") if w.strip()))
    data = load_data()
    known = {w.casefold() for level in data["jargon"][args.locale].values() for w in level["words"]}
    if any(w.casefold() not in text.casefold() or w.casefold() in known for w in extras):
        sys.exit("库外词必须出现在材料中且不属于当前语言词库")
    terms = {w.strip().casefold() for w in args.confirmed_terms.split(",") if w.strip()}
    penalties = {w.strip() for w in args.confirmed_penalties.split(",") if w.strip()}
    result = calculate(text, args.logic, extras, data, args.locale, terms, penalties)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render(result, args.locale))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
