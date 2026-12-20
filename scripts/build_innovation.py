#!/usr/bin/env python3
"""Build the public, source-based computing-innovation investigations page."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'audit/innovation-investigations.json'
OUTPUT = ROOT / 'Innovation_Investigations.html'

CSS = (ROOT / 'scripts/reference.css').read_text()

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
    parts.append('</svg><figcaption>Label the fields, transformations and sources in your own diagram.</figcaption></figure>')
    return ''.join(parts)


def render_case(case):
    sources = ''.join(f'<li><a href="{escape(s["url"], quote=True)}" target="_blank" rel="noopener">{escape(s["title"])}</a><p lang="zh-CN">{escape(s["why"])}</p></li>' for s in case['sources'])
    tasks = ''.join(f'<section class="task"><h3>{escape(t["title"])}</h3><p>{escape(t["prompt"])}</p></section>' for t in case['tasks'])
    notes = ''.join(f'<li>{escape(note)}</li>' for note in case['teacherNotes'])
    return f'''<article class="case" id="{case['id']}" aria-labelledby="heading-{case['id']}">
<div class="case-meta"><span>{case['id']}</span><span>{escape(case['placement'])}</span><span>{case['minutes']} extra minutes</span></div>
<h2 id="heading-{case['id']}">{escape(case['title'])}</h2><p class="zh" lang="zh-CN">{escape(case['zh'])}</p><p class="overview">{escape(case['overview'])}</p>
{flow(case)}
<details class="disclosure"><summary>Sources</summary><ol class="sources">{sources}</ol></details>
<details class="disclosure"><summary>Tasks</summary><div class="tasks">{tasks}</div><p class="record-note">Use the matching page of the <a href="output/pdf/AP_CSP_Innovation_Investigations.pdf#page={int(case['id'][1:])}">student record PDF</a>. Attach further notes if needed. Distinguish source statements, your observations and your own inferences.</p></details>
<details class="disclosure teacher"><summary>教师备注</summary><ol lang="zh-CN">{notes}</ol></details>
<p class="back"><a href="#top">↑ Top</a></p></article>'''


def build():
    data = json.loads(SOURCE.read_text())
    nav = ''.join(f'<a href="#{c["id"]}">{escape(c["title"].split(":")[0])}</a>' for c in data['cases'])
    cases = ''.join(render_case(c) for c in data['cases'])
    req = data['officialRequirement']
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AP CSP · Computing Innovation Investigations</title><style>{CSS}</style></head>
<body id="top"><header><a href="index.html">AP CSP</a><a href="output/pdf/AP_CSP_Innovation_Investigations.pdf">记录单 PDF</a></header>
<main><h1>Computing Innovation Investigations</h1>
<nav class="case-nav" id="investigations" aria-label="Investigation choices">{nav}</nav>
{cases}
<details><summary>记录要求与课程安排</summary>
<p>Each case uses a fictional proposal. Allow 40 minutes per investigation outside regular lessons and Create time. Keep one record per case for classroom use.</p>
<p>Use public documentation. No account, public edits or personal data are needed. If the service is unavailable, identify your work as document-based.</p>
<p>Record your data flow, risks, protections, benefits, harms, recommendation and an unresolved question. Log source sections and access dates. Separate observed facts from predictions.</p>
<p lang="zh-CN">{escape(req['summary'])}</p><p><a href="{escape(req['url'], quote=True)}#page={req['pdfPage']}">Official CED · PDF {req['pdfPage']}</a></p>
</details></main></body></html>'''
    OUTPUT.write_text(page)
    print(OUTPUT)


if __name__ == '__main__':
    build()
