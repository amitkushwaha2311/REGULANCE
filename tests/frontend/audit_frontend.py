"""Reproducible static audit for REGULENS frontend (Phase 2.1.3).

Scans all 26 HTML files, 3 CSS files, and 4 JS files under `frontend/`.
Run from repository root:
    python tests/frontend/audit_frontend.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
FE = ROOT / "frontend"


def main() -> int:
    html_files = sorted(FE.rglob("*.html"))
    css_files = sorted(FE.rglob("*.css"))
    js_files = sorted(FE.rglob("*.js"))
    all_files = html_files + css_files + js_files

    print(
        f"SCANNED_FILES: html={len(html_files)}, css={len(css_files)}, "
        f"js={len(js_files)}, total={len(all_files)}"
    )

    patterns = {
        "vimeo": re.compile(r"vimeo", re.IGNORECASE),
        "regulens_local": re.compile(r"regulens\.local", re.IGNORECASE),
        "placeholder_email": re.compile(
            r"[a-zA-Z0-9._%+-]+@(?:regulens\.local|example\.com|studionamma\.[a-z]+)",
            re.IGNORECASE,
        ),
        "mailto_or_tel": re.compile(r"\b(?:mailto|tel):", re.IGNORECASE),
        "namma": re.compile(r"namma", re.IGNORECASE),
        "awwwards": re.compile(r"awwwards", re.IGNORECASE),
        "original_social": re.compile(
            r"https?://(?:www\.)?(?:instagram\.com|behance\.net|dribbble\.com|linkedin\.com|youtube\.com)/",
            re.IGNORECASE,
        ),
        "org_json_ld": re.compile(r'"@type"\s*:\s*"Organization"', re.IGNORECASE),
        "video_or_iframe": re.compile(r"<(?:video|iframe)\b", re.IGNORECASE),
        "href_hash": re.compile(r'href="#"', re.IGNORECASE),
        "studio_or_webflow_claims": re.compile(
            r"creative studio|Paris,\s*Barcelona|Paris,\s*France|Los Angeles,\s*CA|"
            r"Barcelona,\s*Spain|Hong Kong,\s*China|Chuck Norris|studio REGULENS|"
            r"Big project\?\s*Crazy thought|clean Webflow|Webflow\s*:\s*The Ultimate Guide|"
            r"certified Webflow|Webflow Partner|Webflow Enterprise|Webflow Marketplace",
            re.IGNORECASE,
        ),
    }

    failures: dict[str, list[str]] = {k: [] for k in patterns}
    broken_links: list[str] = []
    missing_assets: list[str] = []
    empty_titles: list[str] = []
    fragment_mismatches: list[str] = []
    missing_contact_form: list[str] = []

    for f in all_files:
        rel = f.relative_to(FE).as_posix()
        text = f.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()

        for k, pat in patterns.items():
            for i, line in enumerate(lines, 1):
                if pat.search(line):
                    snippet = line.strip()
                    if len(snippet) > 120:
                        m = pat.search(line)
                        assert m is not None
                        s = max(0, m.start() - 40)
                        e = min(len(line), m.end() + 60)
                        snippet = "..." + line[s:e] + "..."
                    failures[k].append(f"{rel}:{i}: {snippet}")

        if f.suffix == ".html":
            title_m = re.search(r"<title>(.*?)</title>", text, re.IGNORECASE | re.DOTALL)
            if not title_m or not title_m.group(1).strip() or "namma" in title_m.group(1).lower():
                empty_titles.append(rel)

            ids = set(re.findall(r'\bid="([^"]+)"', text))
            for m in re.finditer(r'href="#([^"]+)"', text):
                frag = m.group(1)
                if frag not in ids:
                    fragment_mismatches.append(f"{rel}: #{frag}")

            if 'id="contact"' not in text or "<form" not in text or 'id="closeForm"' not in text:
                missing_contact_form.append(rel)

            for attr_m in re.finditer(r'(?:href|src)\s*=\s*"([^"]+)"', text):
                val = attr_m.group(1).strip()
                if not val or val.startswith(("#", "http://", "https://", "data:", "javascript:")):
                    continue
                clean_val = unquote(val.split("#")[0].split("?")[0])
                if not clean_val:
                    continue
                target = (f.parent / clean_val).resolve()
                if not target.exists():
                    if clean_val.endswith(".html") or ("/" not in clean_val and "." not in clean_val):
                        broken_links.append(f"{rel} -> {val}")
                    else:
                        missing_assets.append(f"{rel} -> {val}")

    print("PATTERN_COUNTS:", json.dumps({k: len(v) for k, v in failures.items()}))
    for k, v in failures.items():
        for item in v[:10]:
            print(f"  FAIL [{k}] {item}")

    print(f"EMPTY_OR_LEAKED_TITLES={len(empty_titles)}", empty_titles)
    print(f"FRAGMENT_MISMATCHES={len(fragment_mismatches)}", fragment_mismatches)
    print(f"MISSING_CONTACT_FORM={len(missing_contact_form)}", missing_contact_form)
    print(f"BROKEN_INTERNAL_LINKS={len(broken_links)}", broken_links)
    print(f"MISSING_LOCAL_ASSETS={len(missing_assets)}", missing_assets)

    # Check contact submission truthfulness in main.js
    main_js = (FE / "js" / "main.js").read_text(encoding="utf-8")
    contact_truthful = (
        "Prototype Notice" in main_js
        and "No message was transmitted" in main_js
        and "isSubmitting" in main_js
    )
    print(f"CONTACT_SUBMISSION_TRUTHFUL={contact_truthful}")

    # Check 14 localization IDs in approach.html
    approach_text = (FE / "approach.html").read_text(encoding="utf-8")
    expected_ids = [
        "regLblActiveCtx", "regLblBizName", "regLblBizState", "regLblBizEntity",
        "regBtnCreateBiz", "regLblUtterance", "regTextLimitationNote", "regLblAudio",
        "regLblFactKey", "regLblFactVal", "regBtnAddFact", "regHeadingFacts",
        "regLblDocUpload", "regLblEscNotes",
    ]
    missing_ids = [i for i in expected_ids if f'id="{i}"' not in approach_text]
    print(f"MISSING_APPROACH_IDS={len(missing_ids)}", missing_ids)

    # Check JS syntax with node --check
    js_failures = 0
    for js_file in js_files:
        res = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
        rel_js = js_file.relative_to(FE).as_posix()
        print(f"NODE_CHECK {rel_js}: rc={res.returncode}", res.stderr.strip())
        if res.returncode != 0:
            js_failures += 1

    # Check 6-language UI_COPY completeness & absence of regex extractor in navigator.js
    node_script = r'''
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");
const m = code.match(/const UI_COPY\s*=\s*(\{[\s\S]*?\n  \});/);
if (!m) { console.error("UI_COPY_NOT_FOUND"); process.exit(1); }
const UI_COPY = vm.runInNewContext("(" + m[1] + ")");
const langs = ["en", "hi", "gu", "mr", "bn", "ta"];
const enKeys = Object.keys(UI_COPY.en).sort();
let missing = {};
for (const l of langs) {
  if (!UI_COPY[l]) { missing[l] = ["ALL"]; continue; }
  const diff = enKeys.filter(k => !(k in UI_COPY[l]) || !String(UI_COPY[l][k]).trim());
  if (diff.length) missing[l] = diff;
}
console.log(JSON.stringify({
  langs: Object.keys(UI_COPY),
  enKeyCount: enKeys.length,
  missing,
  hasRegexExtractor: code.includes("parseCandidateFactsClient")
}));
'''
    ui_res = subprocess.run(
        ["node", "-e", node_script, str(FE / "js" / "navigator.js")],
        capture_output=True,
        text=True,
    )
    print("UI_COPY_CHECK:", ui_res.stdout.strip(), ui_res.stderr.strip())
    ui_ok = ui_res.returncode == 0
    if ui_ok:
        ui_data = json.loads(ui_res.stdout.strip())
        ui_ok = (len(ui_data.get("missing", {})) == 0) and (not ui_data.get("hasRegexExtractor", True))

    total_fail = (
        sum(len(v) for v in failures.values())
        + len(empty_titles)
        + len(fragment_mismatches)
        + len(missing_contact_form)
        + len(broken_links)
        + len(missing_assets)
        + len(missing_ids)
        + js_failures
        + (0 if contact_truthful else 1)
        + (0 if ui_ok else 1)
    )
    if total_fail > 0:
        print("STATIC_AUDIT_FAILED")
        return 1
    print("STATIC_AUDIT_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
