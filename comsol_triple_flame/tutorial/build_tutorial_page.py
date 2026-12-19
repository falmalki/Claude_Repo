"""Builds tutorial.html (the web version of stability_tutorial.tex) with pandoc + KaTeX.

    python build_tutorial_page.py            -> tutorial.html next to this script

The LaTeX file is the single source. This script:
  * drops the LaTeX-only preamble block (%PANDOC-SKIP-BEGIN/END) so that custom
    environments reach pandoc as <div class="exercise"> etc.;
  * numbers equations, sections and figures as in the PDF;
  * turns solutions into collapsible blocks and adds two small interactive demos.
"""
import os, re, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "stability_tutorial.tex"), encoding="utf-8").read()
tex = re.sub(r"%PANDOC-SKIP-BEGIN.*?%PANDOC-SKIP-END\n", "", src, flags=re.S)

# equations: tag \begin{equation} blocks 1..n, drop \label inside maths, resolve \eqref
eqlabels, n = {}, 0
def tag_eq(m):
    global n
    n += 1
    body = m.group(1)
    lab = re.search(r"\\label\{([^}]*)\}", body)
    if lab: eqlabels[lab.group(1)] = n
    body = re.sub(r"\\label\{[^}]*\}", "", body)
    return "\\begin{equation}" + body + "\\tag{%d}\\end{equation}" % n
tex = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", tag_eq, tex, flags=re.S)
tex = re.sub(r"\\eqref\{([^}]*)\}", lambda m: "(%d)" % eqlabels.get(m.group(1), 0), tex)
tex = re.sub(r"(\\begin\{align\*?\})(.*?)(\\end\{align\*?\})", lambda m: m.group(1) + re.sub(r"\\label\{[^}]*\}", "", m.group(2)) + m.group(3), tex, flags=re.S)

abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S).group(1)
tex = tex.replace(abstract, "").replace("\\tableofcontents", "")

def pandoc(s):
    return subprocess.run(["pandoc", "-f", "latex", "-t", "html5", "--katex", "--section-divs", "--wrap=none"],
                          input=s, capture_output=True, text=True, check=True).stdout

body = pandoc(tex)
abs_html = pandoc("\\documentclass{article}\\begin{document}" + abstract + "\\end{document}")

# headings: Parts (h1), sections (h3, numbered 1.. then A.. after \appendix), subsections (h4)
sec, sub, toc, appendix = 0, 0, [], False
roman = ["I", "II", "III", "IV", "V"]
part = 0
def head(m):
    global sec, sub, appendix, part
    lvl, attrs, text = m.group(1), m.group(2), m.group(3)
    ident = re.search(r'id="([^"]*)"', attrs)
    plain = re.sub("<[^>]+>", "", text)
    if ident: ident = ident.group(1)
    else:                                   # pandoc puts ids on <section>; give headings their own
        ident = "h-" + re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:48]
        attrs = attrs + f' id="{ident}"'
    if lvl == "1":
        part += 1
        toc.append((1, ident, f"Part {roman[part-1]}. {plain}"))
        return f'<h1{attrs}><span class="pn">Part {roman[part-1]}</span>{text}</h1>'
    if "unnumbered" in attrs:
        toc.append((2, ident, plain)) if lvl == "3" else None
        return m.group(0)
    if lvl == "3":
        if plain.startswith("Glossary"): appendix, sec = True, 0
        sec += 1; sub = 0
        num = chr(64 + sec) if appendix else str(sec)
        toc.append((2, ident, f"{num}  {plain}"))
        return f'<h2{attrs}><span class="sn">{num}</span>{text}</h2>'
    if lvl == "4":
        sub += 1
        num = (chr(64 + sec) if appendix else str(sec)) + f".{sub}"
        return f'<h3{attrs}><span class="sn">{num}</span>{text}</h3>'
    return m.group(0)
body = re.sub(r"<h([1-6])([^>]*)>(.*?)</h\1>", head, body, flags=re.S)

# figures: number in order, fix references, keep image paths (figs/..)
figno, nfig = {}, [0]
def fig(m):
    nfig[0] += 1; k = nfig[0]
    ident = re.search(r'id="([^"]*)"', m.group(0))
    if ident: figno[ident.group(1)] = k
    return re.sub(r"<figcaption>", f"<figcaption><b>Figure {k}.</b> ", m.group(0))
body = re.sub(r"<figure[^>]*>.*?</figure>", fig, body, flags=re.S)
body = re.sub(r'(<a href="#([^"]+)" data-reference-type="ref" data-reference="[^"]+">)[^<]*(</a>)',
              lambda m: m.group(1) + str(figno.get(m.group(2), "")) + m.group(3) if m.group(2) in figno else m.group(0), body)
# section references keep pandoc's number for \ref{sec:..}: replace with our numbers
secmap = {i: t.split()[0] for l, i, t in toc if l == 2 and t[:1].isdigit()}
body = re.sub(r'(<a href="#([^"]+)" data-reference-type="ref" data-reference="[^"]+">)[^<]*(</a>)',
              lambda m: m.group(1) + secmap.get(m.group(2), re.sub("<[^>]+>", "", m.group(0))) + m.group(3)
              if m.group(2) in secmap else m.group(0), body)

# exercises numbered; solutions collapsible
q = 0
def ex(m):
    global q
    q += 1
    return f'<div class="exercise"><p class="qh">Question {q}</p>'
body = re.sub(r'<div class="exercise">', ex, body)
body = re.sub(r'<div class="solution">(.*?)</div>', r'<details class="solution"><summary>Show the solution</summary>\1</details>', body, flags=re.S)
body = body.replace('<div class="keyidea">', '<div class="keyidea"><p class="kh">Key idea</p>')

# interactive demos, inserted after the dispersion-relation and transient-growth figures
DEMO_NEF = '''<div class="demo" id="demo-nef"><p class="dh">Try it: the dispersion relation</p>
<label>Reduced Lewis number l = β(Le − 1): <b id="nl">10</b><input id="nlr" type="range" min="-5" max="14" step="0.1" value="10"></label>
<canvas id="nefc" width="760" height="300"></canvas><p id="nefv" class="dv"></p></div>'''
DEMO_TG = '''<div class="demo" id="demo-tg"><p class="dh">Try it: transient growth</p>
<label>Coupling c: <b id="cl">8</b><input id="clr" type="range" min="0" max="40" step="1" value="8"></label>
<canvas id="tgc" width="760" height="260"></canvas><p id="tgv" class="dv"></p></div>'''
body = re.sub(r'(<figure[^>]*>(?:(?!</figure>).)*t3_dispersion.*?</figure>)', lambda m: m.group(1) + DEMO_NEF, body, flags=re.S)
body = re.sub(r'(<figure[^>]*>(?:(?!</figure>).)*t5_transient.*?</figure>)', lambda m: m.group(1) + DEMO_TG, body, flags=re.S)

toc_html = "".join(f'<li class="l{l}"><a href="#{i}">{html.escape(t)}</a></li>' for l, i, t in toc if i)
page = open(os.path.join(HERE, "tutorial_template.html"), encoding="utf-8").read()
page = page.replace("{{ABSTRACT}}", abs_html).replace("{{TOC}}", toc_html).replace("{{BODY}}", body)
open(os.path.join(HERE, "tutorial.html"), "w", encoding="utf-8").write(page)
print("wrote tutorial.html:", len(page) // 1024, "KB,", n, "equations,", nfig[0], "figures,", q, "questions")
