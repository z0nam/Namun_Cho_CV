#!/usr/bin/env python3
"""cv.yaml → src/namun_cv{,_en,_pic2}.tex + index.html

    python tools/build.py           # 생성
    python tools/build.py --check   # 생성물이 cv.yaml 과 일치하는지만 검사 (CI용, 불일치 시 exit 1)

의존성: PyYAML 하나 (requirements.txt).
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
LANGS = ("ko", "en")

JRI_BASE = {
    "study": "https://www.jri.re.kr/publication/studyReport",
    "brief": "https://www.jri.re.kr/publication/policyIssueBrief",
}
JRI_QUERY = "?searchType=re_subject&searchKeyword=%EC%A1%B0%EB%82%A8%EC%9A%B4"

PDF_NAME = {"ko": "namun_cv.pdf", "en": "namun_cv_en.pdf"}


# ---------------------------------------------------------------- data helpers

def loc(value, lang):
    """{ko, en} 이면 해당 언어 값, 아니면 값 그대로."""
    if isinstance(value, dict) and set(value) <= set(LANGS) and value:
        return value.get(lang)
    return value


def item_link(item, lang):
    if item.get("link"):
        return loc(item["link"], lang)
    if item.get("jri"):
        kind, _, num = str(item["jri"]).partition("/")
        return f"{JRI_BASE[kind]}{JRI_QUERY}#{num}"
    return None


def item_pdf(item):
    pdf = item.get("pdf")
    return pdf or None


# ---------------------------------------------------------------- backends

class Tex:
    """LaTeX 출력. 문자열은 유니코드로 받고, tex 관례(--, ``'')로 바꿔 쓴다."""

    name = "tex"
    _esc = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#",
            "_": r"\_", "$": r"\$", "{": r"\{", "}": r"\}"}

    def _plain(self, s):
        s = "".join(self._esc.get(c, c) for c in s)
        return s.replace("–", "--").replace("“", "``").replace("”", "''")

    def text(self, s):
        # *강조* → \emph{}
        parts = str(s).split("*")
        return "".join(self._plain(p) if i % 2 == 0 else r"\emph{%s}" % self._plain(p)
                       for i, p in enumerate(parts))

    def emph(self, inner):
        return r"\emph{%s}" % inner

    def ital(self, inner):
        return r"\textit{%s}" % inner

    def quote(self, inner):
        return f"``{inner}''"

    def link(self, url, inner):
        if not url:
            return inner
        return r"\href{%s}{%s}" % (url.replace("#", r"\#"), inner)


class Html:
    name = "html"

    def text(self, s):
        parts = str(s).split("*")
        return "".join(html.escape(p, quote=False) if i % 2 == 0 else f"<em>{html.escape(p, quote=False)}</em>"
                       for i, p in enumerate(parts))

    def emph(self, inner):
        return f"<em>{inner}</em>"

    def ital(self, inner):
        return f"<cite>{inner}</cite>"

    def quote(self, inner):
        return f"“{inner}”"

    def link(self, url, inner):
        if not url:
            return inner
        return f'<a href="{html.escape(url)}">{inner}</a>'


# ---------------------------------------------------------------- entry formats
# 각 함수는 (item, lang, backend) → 연도를 뺀 본문 문자열

def _title(item, lang, b):
    """``제목'' (+ 국문판: 번역 / 영문판: 원문 언어), 링크 포함."""
    inner = b.quote(b.text(loc(item["title"], lang)))
    if lang == "ko" and item.get("title_tr"):
        inner += " (" + b.text(item["title_tr"]) + ")"
    if lang == "en" and item.get("lang"):
        inner += " (" + b.text(item["lang"]) + ")"
    return b.link(item_link(item, lang), inner)


def _note(item, lang, b, sep=" "):
    note = loc(item.get("note"), lang)
    return f"{sep}({b.text(note)})" if note else ""


def f_dissertation(item, lang, b):
    return f"{_title(item, lang, b)}, {b.emph(b.text(loc(item['venue'], lang)))}"


def f_journal(item, lang, b):
    s = f"{_title(item, lang, b)}. {b.emph(b.text(loc(item['venue'], lang)))}"
    if item.get("detail"):
        s += ", " + b.text(loc(item["detail"], lang))
    return s + "." + _note(item, lang, b)


def f_book(item, lang, b):
    return (f"{_title(item, lang, b)}, in {b.text(loc(item['editors'], lang))}, "
            f"{b.ital(b.text(loc(item['book'], lang)))}, {b.text(loc(item['publisher'], lang))}"
            + _note(item, lang, b))


def f_magazine(item, lang, b):
    s = f"{_title(item, lang, b)}, {b.emph(b.text(loc(item['venue'], lang)))}"
    if item.get("detail"):
        s += " " + b.text(loc(item["detail"], lang))
    return s + _note(item, lang, b)


def f_conference(item, lang, b):
    s = f"{_title(item, lang, b)}, {b.text(loc(item['venue'], lang))}"
    note = loc(item.get("note"), lang)
    return s + (f". ({b.text(note)})" if note else "")


def f_report(item, lang, b):
    return f"{_title(item, lang, b)}, {b.text(loc(item['venue'], lang))}" + _note(item, lang, b)


f_project = f_report


def f_text(item, lang, b):
    return b.text(loc(item["text"], lang))


ENTRY_FORMATS = {
    "dissertation": f_dissertation, "journal": f_journal, "book": f_book,
    "magazine": f_magazine, "conference": f_conference, "report": f_report,
    "project": f_project, "text": f_text,
}


def education_line(item, lang, b):
    s = b.link(item_link(item, lang), b.text(loc(item["org"], lang)))
    if item.get("after"):
        s += " " + b.text(loc(item["after"], lang))
    return s


def skill_tool(tool, lang, b):
    """도구 한 줄: 이름(링크): 설명."""
    return b.link(tool.get("link"), b.text(tool["name"])) + ": " + b.text(loc(tool["desc"], lang))


def section_items(sec):
    defaults = sec.get("defaults", {})
    return [{**defaults, **it} if isinstance(it, dict) else it for it in sec.get("items", [])]


# ---------------------------------------------------------------- TeX

def tex_body(cv, lang):
    b = Tex()
    out = []
    for sec in cv["sections"]:
        cmd = r"\section*" if sec["level"] == 1 else r"\subsection*"
        out.append(f"{cmd}{{{b.text(loc(sec['title'], lang))}}}\n")
        fmt = sec.get("format")
        items = section_items(sec)
        lines = []
        if fmt == "position":
            for it in items:
                org = loc(it["org"], lang)
                lines.append(f"\\emph{{{b.text(loc(it['role'], lang))}}}, " + "\\\\\n".join(b.text(x) for x in org))
        elif fmt == "interests":
            out.append("; ".join(b.text(loc(x, lang)) for x in items) + ".\n")
        elif fmt == "skills":
            parts = []
            for g in items:
                label = r"\textbf{%s}" % b.text(loc(g["label"], lang))
                if g.get("text"):
                    parts.append(f"{label}: {b.text(loc(g['text'], lang))}\\\\[4pt]")
                for i, tool in enumerate(g.get("tools", [])):
                    if i == 0:
                        parts.append(label + r"\\")
                    parts.append(skill_tool(tool, lang, b) + r"\\")
            parts.append(r"GitHub: \url{%s}" % cv["profile"]["url"])
            out.append("\n".join(parts) + "\n")
        elif fmt == "education":
            for it in items:
                lines.append(f"\\years{{{b.text(loc(it['year'], lang))}}} "
                             f"\\textsc{{({b.text(loc(it['role'], lang))})}} " + education_line(it, lang, b))
        elif fmt in ENTRY_FORMATS:
            for it in items:
                lines.append(f"\\years{{{b.text(loc(it['year'], lang))}}} " + ENTRY_FORMATS[fmt](it, lang, b))
        elif fmt is not None:
            raise ValueError(f"unknown format: {fmt}")
        if lines:
            body = "\\\\\n".join(lines)
            if sec.get("last_break", True):
                body += "\\\\"
            out.append(body + "\n")
        if sec.get("newpage_after"):
            out.append("\\newpage\n")
        out.append("\n")
    return "".join(out)


def tex_header(cv, lang, photo):
    p = cv["profile"]
    b = Tex()
    lines = []
    if photo:
        lines.append(r"\includegraphics[height=1in]{passport.zonam.jpg}" + "\n")
    lines.append(r"{\LARGE %s}\\[1cm]" % b.text(loc(p["name"], lang)))
    for aff in loc(p["affiliation_lines"], lang):
        lines.append(b.text(aff) + r"\\")
    a = loc(p["address"], lang)
    lines.append(f"{b.text(a['text'])} \\texttt{{{b.text(a['code'])}}}{b.text(a['after'])}" + r"\\")
    lines.append(r"\\[.2cm]")
    lines.append(r"Phone: \texttt{%s}\\" % b.text(p["phone"]))
    lines.append("Email: " + " / ".join(r"\href{mailto:%s}{%s}" % (e, e) for e in p["emails"]) + r"\\")
    lines.append(r"\textsc{url}: \href{%s}{%s}\\" % (p["url"], p["url"]))
    return "\n".join(lines) + "\n"


def tex_document(cv, lang, photo=False):
    tpl = (TEMPLATES / "cv.tex.in").read_text(encoding="utf-8")
    short = loc(cv["profile"]["short_name"], lang)
    if lang == "ko":
        kotex = r"\usepackage[hangul]{kotex}"
        hangul = ("\\setmainhangulfont[ItalicFont={*},ItalicFeatures={FakeSlant=.167}]{NanumMyeongjo}\n"
                  "\\setmainhanjafont{AppleMyungjo}")
    else:
        kotex = "% (영문판: kotex 미사용)"
        hangul = "% (영문판: 한글 글꼴 미사용)"
    subs = {
        "VARIANT": {("ko", False): "국문", ("en", False): "영문", ("ko", True): "사진 포함 국문"}[(lang, photo)],
        "KOTEX": kotex,
        "GRAPHICX": r"\usepackage{graphicx} % For \includegraphics" if photo else "",
        "PDFTITLE": f"{short} - vita",
        "PDFAUTHOR": short,
        "HANGULFONTS": hangul,
        "HEADER": tex_header(cv, lang, photo),
        "BODY": tex_body(cv, lang),
    }
    for k, v in subs.items():
        tpl = tpl.replace(f"@@{k}@@", v)
    return tpl


# ---------------------------------------------------------------- HTML

def html_entry_extra(item, b):
    pdf = item_pdf(item)
    return f' <a class="pdf" href="{html.escape(pdf)}">PDF</a>' if pdf else ""


def html_article(cv, lang):
    b = Html()
    p = cv["profile"]
    out = [f'<article class="cv" lang="{lang}" data-lang="{lang}">']
    # header
    a = loc(p["address"], lang)
    addr = f"{a['text']} ({a['code']}){a['after']}" if lang == "ko" else f"{a['text']} {a['code']}{a['after']}"
    out.append('<header class="masthead">')
    out.append(f"<h1>{b.text(loc(p['name'], lang))}</h1>")
    out.append('<p class="aff">' + "<br>".join(b.text(x) for x in loc(p["affiliation_lines"], lang)) + "</p>")
    out.append(f'<p class="addr">{b.text(addr)}</p>')
    emails = " · ".join(f'<a href="mailto:{e}">{e}</a>' for e in p["emails"])
    out.append(f'<p class="contact">{emails} · <a href="{p["url"]}">GitHub</a></p>')
    out.append("</header>")

    open_l1 = False
    for sec in cv["sections"]:
        fmt = sec.get("format")
        items = section_items(sec)
        title = b.text(loc(sec["title"], lang))
        sid = f'{sec["id"]}-{lang}'
        if sec["level"] == 1:
            if open_l1:
                out.append("</section>")
            out.append(f'<section id="{sid}"><h2>{title}</h2>')
            open_l1 = True
        else:
            out.append(f'<h3 id="{sid}">{title}</h3>')
        if fmt == "position":
            out.append('<ul class="plain">')
            for it in items:
                org = " ".join(b.text(x) for x in loc(it["org"], lang))
                out.append(f"<li><strong>{b.text(loc(it['role'], lang))}</strong>, {org}</li>")
            out.append("</ul>")
        elif fmt == "interests":
            out.append('<ul class="tags">' + "".join(f"<li>{b.text(loc(x, lang))}</li>" for x in items) + "</ul>")
        elif fmt == "skills":
            out.append('<dl class="skills">')
            for g in items:
                out.append(f"<dt>{b.text(loc(g['label'], lang))}</dt>")
                if g.get("text"):
                    out.append(f"<dd>{b.text(loc(g['text'], lang))}</dd>")
                if g.get("tools"):
                    out.append("<dd><ul>" + "".join(f"<li>{skill_tool(x, lang, b)}</li>" for x in g["tools"]) + "</ul></dd>")
            out.append("</dl>")
            out.append(f'<p class="gh">GitHub: <a href="{html.escape(cv["profile"]["url"])}">{html.escape(cv["profile"]["url"])}</a></p>')
        elif fmt == "education" or fmt in ENTRY_FORMATS:
            out.append(f'<ol class="entries" data-count="{len(items)}">')
            for it in items:
                year = b.text(loc(it["year"], lang))
                if fmt == "education":
                    body = f'<span class="role">{b.text(loc(it["role"], lang))}</span> ' + education_line(it, lang, b)
                else:
                    body = ENTRY_FORMATS[fmt](it, lang, b) + html_entry_extra(it, b)
                out.append(f'<li><span class="yr">{year}</span><span class="txt">{body}</span></li>')
            out.append("</ol>")
    if open_l1:
        out.append("</section>")
    out.append("</article>")
    return "\n".join(out)


def last_updated():
    """cv.yaml 이 마지막으로 커밋된 날. 커밋 안 된 수정이 있으면 오늘."""
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "cv.yaml"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
        if not dirty:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "cv.yaml"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
            if d:
                return d
    except (OSError, subprocess.CalledProcessError):
        pass
    return dt.date.today().isoformat()


UPDATED_RE = re.compile(r'(<time id="updated" datetime=")[^"]*(">)[^<]*(</time>)')


def html_document(cv, updated):
    tpl = (TEMPLATES / "index.html.in").read_text(encoding="utf-8")
    p = cv["profile"]
    subs = {
        "TITLE_KO": f"{p['short_name']['ko']} — CV",
        "TITLE_EN": f"{p['short_name']['en']} — CV",
        "SITE": p.get("site", ""),
        "PDF_KO": PDF_NAME["ko"],
        "PDF_EN": PDF_NAME["en"],
        "UPDATED": updated,
        "ARTICLE_KO": html_article(cv, "ko"),
        "ARTICLE_EN": html_article(cv, "en"),
    }
    for k, v in subs.items():
        tpl = tpl.replace(f"@@{k}@@", v)
    return tpl


# ---------------------------------------------------------------- main

def outputs(cv):
    return {
        ROOT / "src" / "namun_cv.tex": tex_document(cv, "ko"),
        ROOT / "src" / "namun_cv_en.tex": tex_document(cv, "en"),
        ROOT / "src" / "namun_cv_pic2.tex": tex_document(cv, "ko", photo=True),
        ROOT / "index.html": html_document(cv, last_updated()),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="생성물이 최신인지 검사만 한다")
    args = ap.parse_args()

    cv = yaml.safe_load((ROOT / "cv.yaml").read_text(encoding="utf-8"))
    stale = []
    for path, content in outputs(cv).items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if args.check:
            norm = (lambda s: UPDATED_RE.sub(r"\1\2\3", s)) if path.suffix == ".html" else (lambda s: s)
            if old is None or norm(old) != norm(content):
                stale.append(path.relative_to(ROOT))
        elif old != content:
            path.write_text(content, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)}")
    if args.check:
        if stale:
            print("cv.yaml 과 다른 생성물:", *stale, sep="\n  ")
            print("→ `make gen` 으로 다시 생성해 커밋하세요.")
            return 1
        print("OK: 생성물이 cv.yaml 과 일치")
    return 0


if __name__ == "__main__":
    sys.exit(main())
