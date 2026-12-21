"""Reproducible static audit for REGULENS frontend.

Scans all 26 HTML files, 3 CSS files, and 4 JS files under `frontend/`.
Uses `html.parser.HTMLParser` for structural HTML checks.
Run from repository root:
    python tests/frontend/audit_frontend.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
FE = ROOT / "frontend"


class StructuralHTMLAuditor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[str] = []
        self.fragment_hrefs: list[str] = []
        self.has_form: bool = False
        self.in_title: bool = False
        self.title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        el_id = attr_map.get("id")
        if el_id:
            self.ids.add(el_id)

        if tag == "form":
            self.has_form = True
        elif tag == "title":
            self.in_title = True

        for key in ("href", "src"):
            val = attr_map.get(key)
            if val is not None:
                val = val.strip()
                self.links.append(val)
                if key == "href" and val.startswith("#") and len(val) > 1:
                    self.fragment_hrefs.append(val[1:])

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

    @property
    def title(self) -> str:
        return "".join(self.title_parts).strip()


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
        "video_or_iframe": re.compile(r"<(?:video(?![^>]*id=\"regIntroVideo\")|iframe)\b", re.IGNORECASE),
        "href_hash": re.compile(r'href="#"', re.IGNORECASE),
        "misleading_contact_claim": re.compile(
            r"Your submission has been received|Thank<span class=\"success_visual\"></span>you!",
            re.IGNORECASE,
        ),
        "studio_or_webflow_claims": re.compile(
            r"creative studio|experts in branding|Paris,\s*Barcelona|Paris,\s*France|Los Angeles,\s*CA|"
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
            parser = StructuralHTMLAuditor()
            parser.feed(text)

            if not parser.title or "namma" in parser.title.lower():
                empty_titles.append(rel)

            for frag in parser.fragment_hrefs:
                if frag not in parser.ids:
                    fragment_mismatches.append(f"{rel}: #{frag}")

            if (
                "contact" not in parser.ids
                or not parser.has_form
                or "closeForm" not in parser.ids
                or "closeForm2" not in parser.ids
            ):
                missing_contact_form.append(rel)

            for val in parser.links:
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

    # Verify truthful contact handler, reset, and duplicate-submit guard in main.js
    main_js = (FE / "js" / "main.js").read_text(encoding="utf-8")
    contact_handler_ok = all(
        token in main_js
        for token in (
            "e.preventDefault()",
            "Prototype Notice — Not Sent",
            "No message was transmitted",
            "form.reset()",
            "b.classList.remove('is-selected')",
            "isSubmitting",
            "submitBtn.disabled = true",
        )
    )
    print(f"CONTACT_HANDLER_VERIFIED={contact_handler_ok}")

    # Check 14 localization IDs in approach.html
    approach_parser = StructuralHTMLAuditor()
    approach_parser.feed((FE / "approach.html").read_text(encoding="utf-8"))
    expected_ids = [
        "regLblActiveCtx", "regLblBizName", "regLblBizState", "regLblBizEntity",
        "regBtnCreateBiz", "regLblUtterance", "regTextLimitationNote", "regLblAudio",
        "regLblFactKey", "regLblFactVal", "regBtnAddFact", "regHeadingFacts",
        "regLblDocUpload", "regLblEscNotes",
    ]
    missing_ids = [i for i in expected_ids if i not in approach_parser.ids]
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
        + (0 if contact_handler_ok else 1)
        + (0 if ui_ok else 1)
    )
    if total_fail > 0:
        print("STATIC_AUDIT_FAILED")
        return 1
    print("STATIC_AUDIT_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
