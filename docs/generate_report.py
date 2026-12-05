#!/usr/bin/env python3
"""Build report.md from the deep-research JSON results (Deep-Research-skills /research-report).

Usage: python generate_report.py   (run from anywhere; paths are relative to this file)
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUTLINE = yaml.safe_load((HERE / "outline.yaml").read_text(encoding="utf-8"))
FIELDS = yaml.safe_load((HERE / "fields.yaml").read_text(encoding="utf-8"))
RESULTS = (HERE / OUTLINE.get("execution", {}).get("output_dir", "./results")).resolve()
REPORT = HERE / "report.md"

UNC = "[uncertain]"
# Summary fields shown next to each item in the table of contents.
TOC_FIELDS = [("hackathon_potential_score", "Score"), ("maturity", "Maturity")]
# fields.yaml category -> keys an agent may have used for a nested category object.
CATEGORY_MAPPING = {
    "overview": ["overview", "Overview", "basic_info", "Basic Info"],
    "evidence": ["evidence", "Evidence"],
    "analysis": ["analysis", "Analysis"],
    "hackathon": ["hackathon", "Hackathon"],
    "sources": ["Sources"],
    "Basic Info": ["basic_info", "Basic Info"],
    "Technical Features": ["technical_features", "technical_characteristics", "Technical Features"],
    "Performance Metrics": ["performance_metrics", "performance", "Performance Metrics"],
    "Milestone Significance": ["milestone_significance", "milestones", "Milestone Significance"],
    "Business Info": ["business_info", "commercial_info", "Business Info"],
    "Competition & Ecosystem": ["competition_ecosystem", "competition", "Competition & Ecosystem"],
    "History": ["history", "History"],
    "Market Positioning": ["market_positioning", "market", "Market Positioning"],
}
NESTED_KEYS = {k for keys in CATEGORY_MAPPING.values() for k in keys}
INTERNAL_KEYS = {"_source_file", "uncertain"}
LEAD_KEYS = ("title", "name", "who")


def slugify(name):
    """Item name -> result file stem (spaces to _, special chars removed)."""
    s = re.sub(r"[^A-Za-z0-9 _]", "", name).strip()
    return re.sub(r"[ _]+", "_", s)


def anchor(text, used):
    """GitHub-style heading anchor, de-duplicated."""
    a = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    base, n = a, 1
    while a in used:
        a = f"{base}-{n}"
        n += 1
    used.add(a)
    return a


def label(field):
    return field.replace("_", " ").strip().capitalize()


def has_unc(v):
    return UNC in (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))


def clean(v, in_list=False):
    """Drop empty and [uncertain] parts; None if nothing is left."""
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        return None if not s or UNC in s else s
    if isinstance(v, list):
        out = [c for c in (clean(x, in_list=True) for x in v) if c is not None]
        return out or None
    if isinstance(v, dict):
        # a list entry whose identity (title/name/who/url) is unverified is dropped whole
        if in_list and any(k in v and has_unc(v[k]) for k in LEAD_KEYS + ("url",)):
            return None
        out = {k: c for k, c in ((k, clean(x)) for k, x in v.items()) if c is not None}
        return out or None
    return v


def find_field(data, field, category):
    """Lookup order: top level -> category mapping key -> any nested dict."""
    if field in data:
        return data[field], True
    for key in CATEGORY_MAPPING.get(category, []) + [category]:
        sub = data.get(key)
        if isinstance(sub, dict) and field in sub:
            return sub[field], True
    stack = [v for v in data.values() if isinstance(v, dict)]
    while stack:
        d = stack.pop()
        if field in d:
            return d[field], True
        stack.extend(v for v in d.values() if isinstance(v, dict))
    return None, False


def inline(v):
    if isinstance(v, dict):
        return "; ".join(f"{k}: {inline(x)}" for k, x in v.items())
    if isinstance(v, list):
        return ", ".join(inline(x) for x in v)
    return str(v).replace("\r", " ").replace("\n", " ").strip()


def dict_line(d):
    lead = next((k for k in LEAD_KEYS if k in d), None)
    parts = [f"**{inline(d[lead])}**"] if lead else []
    parts += [f"{k}: {inline(x)}" for k, x in d.items() if k != lead]
    return " | ".join(parts)


def render_value(v, indent=""):
    """Markdown lines for one (already cleaned) value."""
    if isinstance(v, str):
        if len(v) > 100:  # long text -> blockquote, one paragraph per line
            return [f"{indent}> {p.strip()}" if p.strip() else f"{indent}>" for p in v.splitlines()] + [""]
        return [f"{indent}{v}", ""]
    if isinstance(v, (int, float, bool)):
        return [f"{indent}{v}", ""]
    if isinstance(v, list):
        if all(isinstance(x, dict) for x in v):
            return [f"{indent}- {dict_line(x)}" for x in v] + [""]
        if all(not isinstance(x, (dict, list)) for x in v):
            items = [inline(x) for x in v]
            if all(len(x) <= 60 for x in items) and len(", ".join(items)) <= 200:
                return [f"{indent}{', '.join(items)}", ""]
            return [f"{indent}- {x}" for x in items] + [""]
        return [f"{indent}- {dict_line(x) if isinstance(x, dict) else inline(x)}" for x in v] + [""]
    if isinstance(v, dict):
        lines = []
        for k, x in v.items():
            if isinstance(x, dict):
                lines.append(f"{indent}- **{k}**:")
                lines += [l for l in render_value(x, indent + "  ") if l]
            elif isinstance(x, list) and any(isinstance(y, (dict, list)) for y in x):
                lines.append(f"{indent}- **{k}**:")
                lines += [l for l in render_value(x, indent + "  ") if l]
            else:
                lines.append(f"{indent}- **{k}**: {inline(x)}")
        return lines + [""]
    return [f"{indent}{v}", ""]


def short(v, n=40):
    s = inline(v)
    s = re.split(r" [-–—] |[:;(.]", s, maxsplit=1)[0].strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def main():
    field_defs = {cat: [f["name"] for f in flist] for cat, flist in FIELDS["fields"].items()}
    defined = {f for names in field_defs.values() for f in names}

    items = [dict(it) for it in OUTLINE["items"]]
    known = {slugify(it["name"]) for it in items}
    for p in sorted(RESULTS.glob("*.json")):  # results not in the outline still get reported
        if p.stem not in known:
            items.append({"name": p.stem.replace("_", " "), "category": "Other"})

    loaded = []
    for it in items:
        path = RESULTS / f"{slugify(it['name'])}.json"
        data = None
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                print(f"[WARN] {path.name}: invalid JSON ({e})", file=sys.stderr)
        loaded.append((it, data if isinstance(data, dict) else None))

    used = {"contents"}
    heads = []
    for i, (it, _) in enumerate(loaded, 1):
        h = f"{i}. {it['name']}"
        heads.append((h, anchor(h, used)))

    out = [
        f"# Deep research report: {OUTLINE['topic']}",
        "",
        f"*Generated {date.today().isoformat()} by `generate_report.py` from `{RESULTS.name}/*.json`"
        f" ({sum(1 for _, d in loaded if d)} of {len(loaded)} items researched)."
        " Values the research agents marked `[uncertain]` are left out; the raw JSON keeps them.*",
        "",
        "See also: [THEME.md](THEME.md) (the brief) and [FINDINGS.md](FINDINGS.md) (synthesis and idea shortlist).",
        "",
        "## Contents",
        "",
    ]
    last_cat = None
    for (it, data), (h, a) in zip(loaded, heads):
        cat = it.get("category", "")
        if cat != last_cat:
            out += ["", f"**{cat}**", ""]
            last_cat = cat
        summ = []
        if data:
            unc = set(data.get("uncertain") or [])
            for f, lab in TOC_FIELDS:
                v, ok = find_field(data, f, "")
                v = clean(v) if ok and f not in unc else None
                if v is not None:
                    summ.append(f"{lab}: {short(v)}")
        else:
            summ.append("no results yet")
        out.append(f"{h.split('.', 1)[0]}. [{it['name']}](#{a})" + (" - " + " | ".join(summ) if summ else ""))
    out.append("")

    for (it, data), (h, a) in zip(loaded, heads):
        out += ["---", "", f"## {h}", ""]
        if not data:
            out += ["*No result file for this item.*", "", "[↑ Contents](#contents)", ""]
            continue
        unc = list(data.get("uncertain") or [])
        for cat, names in field_defs.items():
            block = []
            for f in names:
                if f in unc:
                    continue
                v, ok = find_field(data, f, cat)
                v = clean(v) if ok else None
                if v is None:
                    continue
                block += [f"**{label(f)}**", ""] + render_value(v)
            if block:
                out += [f"### {label(cat)}", ""] + block
        extra = {k: v for k, v in data.items() if k not in defined and k not in INTERNAL_KEYS and k not in NESTED_KEYS}
        extra_block = []
        for k, v in extra.items():
            v = clean(v)
            if v is not None:
                extra_block += [f"**{label(k)}**", ""] + render_value(v)
        if extra_block:
            out += ["### Other info", ""] + extra_block
        if unc:
            out += ["### Uncertain fields (omitted above)", ""] + [f"- {u}" for u in unc] + [""]
        out += ["[↑ Contents](#contents)", ""]

    REPORT.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {REPORT} ({REPORT.stat().st_size // 1024} KB, {len(loaded)} items)")


if __name__ == "__main__":
    main()
