#!/usr/bin/env python3
"""Build the public, source-based computing-innovation investigations page."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'audit/innovation-investigations.json'
OUTPUT = ROOT / 'Innovation_Investigations.html'

CSS = """
:root{--ink:#193148;--blue:#225a83;--gold:#d3ad62;--teal:#28766f;--paper:#fcfcfa;--muted:#5e7180;--line:#ccd6de;--wash:#eef3f6}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f3f5f3;color:var(--ink);font:17px/1.65 Arial,"Helvetica Neue","PingFang SC",sans-serif}a{color:var(--blue);text-underline-offset:4px}a:focus-visible,summary:focus-visible,figure:focus-visible{outline:3px solid var(--gold);outline-offset:5px}header,main,footer{max-width:1160px;margin:auto}header{display:flex;justify-content:space-between;gap:20px;padding:24px 28px;font-size:14px}header a{font-weight:700;text-decoration:none}main{padding:0 28px}.hero{padding:46px 48px;background:var(--ink);color:white;border-top:5px solid var(--gold)}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.12em;color:var(--gold)}h1{font-size:46px;line-height:1.15;max-width:830px;margin:18px 0 20px}.hero p{max-width:850px;color:#e0e9ee}.hero .zh{color:#e6d4ad}.actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}.button{display:inline-block;padding:11px 18px;background:var(--paper);color:var(--ink);font-weight:700;text-decoration:none;border:1px solid transparent}.button.secondary{background:transparent;color:white;border-color:#8d9ba5}.intro{padding:26px 0 14px}.intro p{margin:0 0 12px}.case-nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:22px 0 30px}.case-nav a{display:block;background:var(--paper);border:1px solid var(--line);padding:20px;text-decoration:none;font-weight:700}.case-nav span{display:block;color:var(--muted);font-size:13px;font-weight:400;margin-top:6px}.case{scroll-margin-top:20px;background:var(--paper);border:1px solid var(--line);margin:30px 0;padding:34px 38px}.case-meta{display:flex;flex-wrap:wrap;gap:10px 22px;font-size:13px;font-weight:700;color:var(--teal);text-transform:uppercase;letter-spacing:.04em}.case h2{font-size:30px;line-height:1.25;margin:15px 0 8px}.zh{color:var(--muted);font-size:16px}.case>.zh{margin-top:0}.overview{max-width:950px}.visual{margin:22px 0 20px}.visual svg{display:block;width:100%;height:auto}.visual figcaption{font-size:13px;color:var(--muted);margin-top:8px}.disclosure{border-top:1px solid var(--line);padding:17px 0}.disclosure:last-child{padding-bottom:0}summary{cursor:pointer;font-size:18px;font-weight:700;line-height:1.45;padding:2px 0}summary span{font-weight:400;font-size:14px;color:var(--muted)}details[open]>summary{margin-bottom:18px}.sources{list-style:none;counter-reset:source;padding:0;margin:0}.sources li{counter-increment:source;padding:14px 16px 14px 56px;background:var(--wash);position:relative;margin:12px 0}.sources li:before{content:"S" counter(source);position:absolute;left:16px;top:14px;font-size:13px;font-weight:700;color:var(--teal)}.sources p{margin:7px 0 0;font-size:15px;color:var(--muted)}.tasks{display:grid;gap:14px}.task{border-left:3px solid var(--gold);padding:10px 20px;background:#f7f5ed}.task h3{font-size:18px;margin:0 0 8px}.task p{margin:0}.teacher{background:#eef4f1;padding:18px 22px!important;margin-top:8px}.teacher ol{padding-left:22px;margin:0}.teacher li{margin:12px 0;font-size:16px;line-height:1.8}.requirement{padding:18px 22px;background:var(--paper);border:1px solid var(--line)}.requirement p{margin:14px 0 0}.back{font-size:14px;margin:24px 0 0}.record-note{border-left:4px solid var(--teal);padding:14px 20px;background:var(--wash);font-size:15px}.completion{padding:28px 32px;border-top:4px solid var(--teal);background:var(--paper);margin:34px 0}.completion h2{font-size:25px;margin:0 0 12px}.completion p{margin:8px 0}footer{padding:18px 28px 42px;font-size:13px;color:var(--muted)}
@media(max-width:720px){header{padding:18px 20px;flex-wrap:wrap;gap:5px}main{padding:0 16px}.hero{padding:30px 24px}h1{font-size:34px}.case-nav{grid-template-columns:1fr;gap:10px}.case-nav a{padding:14px 18px}.case{padding:25px 22px}.case h2{font-size:27px}.actions{flex-direction:column}.button{text-align:center}.visual{overflow-x:auto;padding-bottom:5px}.visual svg{min-width:620px}.visual figcaption{min-width:0;font-size:13px}.task{padding:12px 15px}.sources li{padding-left:45px}.sources li:before{left:12px}.teacher{padding:16px!important}.completion{padding:23px}summary span{display:block;margin-top:4px}.record-note{padding:12px 15px}footer{padding:18px 20px 34px}}
@media print{body{background:white;color:black}header,.case-nav,.actions,.back,.teacher,footer{display:none}.hero{background:white;color:black;border:0;padding:0}.hero p,.hero .zh,.eyebrow{color:black}.case{break-before:page;border:0;padding:0}.visual svg{min-width:0}main{padding:0}.requirement{border:0}.completion{border:0}.button{display:none}}
"""

FLOWS = {
    'I01': [('Observe', 'Local knowledge'), ('Contribute', 'Shared geographic data'), ('Use', 'Maps and services')],
    'I02': [('Contribute', 'Bird observations'), ('Review', 'Data and evidence'), ('Investigate', 'Scientific questions')],
    'I03': [('Provide', 'Text and context'), ('Translate', 'Target-language text'), ('Evaluate', 'Meaning and purpose')],
}


def flow(case):
    labels = FLOWS[case['id']]
    alt = 'Overview: ' + ' to '.join(item[1] for item in labels) + '. Develop your own detailed, sourced flow in Task 1.'
    parts = [f'<figure class="visual" tabindex="0" role="group" aria-label="{escape(alt, quote=True)}">',
             f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(alt, quote=True)}" viewBox="0 0 1200 175" style="font-family:Arial,sans-serif">']
    for i, (label, detail) in enumerate(labels):
        x = 15 + i * 405
        color = '#28766f' if i == 2 else '#225a83'
        parts.append(f'<rect x="{x}" y="12" width="360" height="140" rx="10" fill="#eef3f6" stroke="{color}" stroke-width="2"/>')
        parts.append(f'<text x="{x+180}" y="57" text-anchor="middle" font-size="26" fill="{color}" font-weight="700">{escape(label)}</text>')
        parts.append(f'<text x="{x+180}" y="111" text-anchor="middle" font-size="26" fill="#193148">{escape(detail)}</text>')
        if i < 2:
            parts.append(f'<path d="M{x+368} 82h22m-6-6 6 6-6 6" fill="none" stroke="#225a83" stroke-width="3"/>')
    parts.append('</svg><figcaption>Orientation only. Add specific fields, transformations and source evidence in your own diagram. On a narrow screen, scroll the diagram horizontally.</figcaption></figure>')
    return ''.join(parts)


def render_case(case):
    sources = ''.join(f'<li><a href="{escape(s["url"], quote=True)}" target="_blank" rel="noopener">{escape(s["title"])}</a><p lang="zh-CN">{escape(s["why"])}</p></li>' for s in case['sources'])
    tasks = ''.join(f'<section class="task"><h3>{escape(t["title"])}</h3><p>{escape(t["prompt"])}</p></section>' for t in case['tasks'])
    notes = ''.join(f'<li>{escape(note)}</li>' for note in case['teacherNotes'])
    return f'''<article class="case" id="{case['id']}" aria-labelledby="heading-{case['id']}">
<div class="case-meta"><span>{case['id']}</span><span>{escape(case['placement'])}</span><span>{case['minutes']} extra minutes</span></div>
<h2 id="heading-{case['id']}">{escape(case['title'])}</h2><p class="zh" lang="zh-CN">{escape(case['zh'])}</p><p class="overview">{escape(case['overview'])}</p>
{flow(case)}
<details class="disclosure"><summary>Read the primary sources <span>{len(case['sources'])} sources · record sections and access dates</span></summary><ol class="sources">{sources}</ol></details>
<details class="disclosure"><summary>Complete the five tasks <span>8 minutes per task · 40 minutes total</span></summary><div class="tasks">{tasks}</div><p class="record-note">Use the matching page of the <a href="output/pdf/AP_CSP_Innovation_Investigations.pdf#page={int(case['id'][1:])}">student record PDF</a>. Attach further notes if needed. Distinguish source statements, your observations and your own inferences.</p></details>
<details class="disclosure teacher"><summary>Teacher notes <span lang="zh-CN">中文事实核对与教学边界</span></summary><ol lang="zh-CN">{notes}</ol></details>
<p class="back"><a href="#top">Back to investigation choices ↑</a></p></article>'''


def build():
    data = json.loads(SOURCE.read_text())
    nav = ''.join(f'<a href="#{c["id"]}">{c["id"]} · {escape(c["title"].split(":")[0])}<span>{escape(c["placement"])} · {c["minutes"]} minutes</span></a>' for c in data['cases'])
    cases = ''.join(render_case(c) for c in data['cases'])
    req = data['officialRequirement']
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AP CSP · Computing Innovation Investigations</title><style>{CSS}</style></head>
<body id="top"><header><a href="index.html">AP CSP / COURSEBOOK</a><span>2026–27 · Supplemental research</span></header><main>
<section class="hero"><div class="eyebrow">THREE INVESTIGATIONS · PRIMARY-SOURCE EVIDENCE</div><h1>Computing Innovation Investigations</h1><p class="zh" lang="zh-CN">计算创新调查 · 数据、影响与使用责任</p><p>Investigate three real computing innovations through documented facts and your own reasoning. Each case includes a fictional use proposal, selected official sources and five open tasks.</p><div class="actions"><a class="button" href="output/pdf/AP_CSP_Innovation_Investigations.pdf">Download the 3-page student record</a><a class="button secondary" href="#investigations">Choose an investigation</a></div></section>
<section class="intro"><p><strong>Plan 40 extra minutes for each case.</strong> These 120 minutes are scheduled separately from the 41 course sessions and the nine dedicated Create hours. Complete a separate record for each investigation; these records are not an additional AP submission component.</p><p>Read the public documentation. No account, public edit, raw-data download or personal-information submission is needed. If a live service is unavailable, label your analysis as document-based instead of inventing a test result.</p></section>
<details class="requirement"><summary>Why three investigations? <span lang="zh-CN">官方要求与本课程安排</span></summary><p lang="zh-CN">{escape(req['summary'])}</p><p><a href="{escape(req['url'], quote=True)}#page={req['pdfPage']}" target="_blank" rel="noopener">Official CED · PDF page {req['pdfPage']} / printed page 158</a></p></details>
<nav class="case-nav" id="investigations" aria-label="Investigation choices">{nav}</nav>{cases}
<section class="completion"><h2>Keep a complete evidence record</h2><p>For each case, retain your data-flow explanation, collection and protection analysis, benefit and harm, recommendation, source log and unresolved question. Cite sources in your own words; show which statements are supported and which remain predictions.</p><p class="zh" lang="zh-CN">资料提供调查机会；实际完成仍需学生阅读、分析与留下独立记录。教师按证据、机制与边界反馈，不按学生是否选择同一种立场评分。</p></section>
</main><footer>Primary-source links checked {escape(data['checked'])}. Tasks and diagrams are original course materials; linked source content belongs to its authors. <a href="index.html">Return to course</a></footer></body></html>'''
    OUTPUT.write_text(page)
    print(OUTPUT)


if __name__ == '__main__':
    build()
