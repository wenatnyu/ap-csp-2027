"""Build the six Create work sessions and their supporting pages."""
from pathlib import Path
from html import escape as esc
import json
import re

ROOT = Path(__file__).resolve().parents[1]


def listing(items):
    return '<ul>' + ''.join(f'<li>{esc(item)}</li>' for item in items) + '</ul>'


def header(chapter, links=''):
    return f'''<header><nav aria-label="Course">
<a href="index.html">AP CSP</a><span aria-hidden="true">/</span>
<a href="Chapter_{chapter}.html">Chapter {chapter}</a>
</nav>{links}</header>'''


def page(filename, title, chapter, css, body, links=''):
    content = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AP CSP · {esc(title)}</title><style>{css}</style></head>
<body>{header(chapter, links)}<main class="reader">{body}</main>
<script>
// Open the relevant topic for a bookmarked heading or resource.
function revealTarget() {{
  const target = document.getElementById(location.hash.slice(1));
  if (!target) return;
  let panel = target.closest('details');
  while (panel) {{
    panel.open = true;
    panel = panel.parentElement.closest('details');
  }}
  target.scrollIntoView();
}}
window.addEventListener('hashchange',revealTarget);
revealTarget();
let closedTopics = [];
window.addEventListener('beforeprint',()=>{{
  closedTopics = Array.from(document.querySelectorAll('details.topic:not([open])'));
  closedTopics.forEach(item=>item.open=true);
}});
window.addEventListener('afterprint',()=>closedTopics.forEach(item=>item.open=false));
</script></body></html>'''
    (ROOT / filename).write_text('\n'.join(line.rstrip() for line in content.splitlines())+'\n')


def classroom_notes(content):
    """Separate teacher prompts from the student text and the answer reveals."""
    content = re.sub(
        r'<aside class="teacher-note" lang="zh-CN">(?:<strong>教师支持：</strong>)?(.*?)</aside>',
        r'<details class="teacher-note" lang="zh-CN"><summary>教师提示</summary><p>\1</p></details>',
        content, flags=re.S)
    return content.replace('Show answer and reasoning / 展开答案与解释', 'Show answer')


def topic(heading, body, ident='', open_first=False):
    anchor = f' id="{ident}"' if ident else ''
    state = ' open' if open_first else ''
    return (f'<details class="topic"{anchor}{state}><summary>{heading}</summary>'
            f'<div class="topic-body">{body}</div></details>')


def guide(chapter):
    # Both guides are maintained in the original teaching material files.
    folder = 'create' if chapter == 7 else 'review'
    content = (ROOT / folder / 'teacher-guide.html').read_text()
    if chapter == 7:
        content = content.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
        intro, *sections = re.split(r'(<h2>.*?</h2>)', content, flags=re.S)
        title = 'Create 教师指南'
        introduction = intro.split('</h1>', 1)[1]
        blocks = [topic('<h2>教学安排</h2>', introduction)]
        for heading, body in zip(sections[::2], sections[1::2]):
            blocks.append(topic(heading, body))
    else:
        title = '综合复习教师指南'
        blocks = []
        for ident, heading, body in re.findall(
                r'<section class="section" id="([^"]+)">\s*(<h2>.*?</h2>)(.*?)</section>', content, re.S):
            blocks.append(topic(heading, body, ident))
        assert len(blocks) == 7
        # Preserve the schedule and resource links without duplicating the breadcrumb.
        intro = content.split('</h1>', 1)[1].split('<section', 1)[0]
        blocks.append(intro.replace('<a href="Chapter_8.html">第八章目录</a> · ', ''))
    return f'<article class="teacher-content"><h1>{title}</h1>{"".join(blocks)}</article>'


def preparation():
    content = classroom_notes((ROOT / 'create/preparation-content.html').read_text())
    sections = re.findall(
        r'<section class="prep-section" id="([^"]+)"[^>]*>\s*(?:<p class="eyebrow">.*?</p>\s*)?'
        r'(<h2[^>]*>.*?</h2>)(.*?)</section>', content, re.S)
    assert len(sections) == 8
    parts = ['<article lang="en"><h1>Create preparation</h1>']
    for i, (ident, heading, body) in enumerate(sections):
        body = body.replace('This page is a preparation lesson. ', '')
        # Keep official citations with the corresponding material.
        sources = re.findall(r'<p class="source-note">.*?</p>', body, re.S)
        if sources:
            body = re.sub(r'<p class="source-note">.*?</p>', '', body, flags=re.S)
            body += f'<details class="source-note"><summary>Sources</summary>{"".join(sources)}</details>'
        parts.append(topic(heading, body, ident, open_first=(i == 0)))
    parts.append('<footer><a href="Official_Exam_Resources.html">Official exam resources</a></footer></article>')
    return ''.join(parts)


def session_panel(s):
    ident = s['id']
    blocks = ''.join(
        f'''<details class="plan-block"{' open' if i == 0 else ''}>
<summary><span>{b['start']}–{b['end']} min</span>{esc(b['title'])}</summary>
<p>{esc(b['task'])}</p></details>''' for i, b in enumerate(s['blocks']))
    fields = ''.join(f'''<label for="{ident}-{field}">{label}</label>
<textarea id="{ident}-{field}" maxlength="20000"></textarea>'''
                     for field, label in [('work','本次工作与决定'), ('evidence','保存版本与过程证据'), ('next','下一步')])
    note = esc(s.get('progressNote', 'Adjust the schedule to your progress.'))
    return f'''<section class="session" id="session-{ident}"{'' if ident == 'C01' else ' hidden'}>
<h1 lang="en">{esc(s["title"])}</h1>
<div class="work-grid">
<div lang="en">
<p>{esc(s["purpose"])}</p>
{blocks}
<details><summary>Self-check</summary>{listing(s['milestones'])}<p class="minor">{note}</p></details>
<details lang="zh-CN"><summary>教师提示</summary><p>{esc(s['teacherReminder'])}</p></details>
</div>
<div class="record">
<details><summary>记录提示</summary><p>{esc(s['recordPrompt'])}</p></details>
<div class="input-row">
<label>日期<input id="{ident}-date" type="date"></label>
<label>记录状态<select id="{ident}-status">
<option value="not-started">未记录</option><option value="working">进行中</option>
<option value="paused">暂停</option><option value="recorded">已记录</option>
</select></label></div>
<div class="input-row">
<label>课堂分钟<input id="{ident}-classMinutes" type="number" min="0" max="1440" step="1" value="0"></label>
<label>课外分钟<input id="{ident}-outsideMinutes" type="number" min="0" max="1440" step="1" value="0"></label>
</div>{fields}
</div></div></section>'''


def main():
    from build_directory import build_chapter_directory

    sessions = json.loads((ROOT / 'create/sessions.json').read_text())['sessions']
    assert len(sessions) == 6 and sum(s['minutes'] for s in sessions) == 540
    css = (ROOT / 'scripts/create.css').read_text()
    nav, panels = [], []
    for i, s in enumerate(sessions, 1):
        ident = s['id']
        assert ident == f'C{i:02}'
        end = 0
        for b in s['blocks']:
            assert b['start'] == end and b['end'] > end
            end = b['end']
        assert end == 90
        label = esc(s['chineseTitle'])
        nav.append(f'<a id="nav-{ident}" href="#{ident}" title="{label}" aria-label="{ident} {label}">{ident}</a>')
        panels.append(session_panel(s))
    workspace = (ROOT / 'scripts/create-workspace.template.html').read_text()
    values = {
        '__CSS__': css,
        '__HEADER__': header(7, '<a href="Chapter_7_Create_Preparation.html">课前准备</a>'),
        '__SESSION_NAV__': ''.join(nav), '__SESSION_PANELS__': ''.join(panels),
        '__CORE__': (ROOT / 'scripts/create-journal-core.js').read_text(),
        '__UI__': (ROOT / 'scripts/create-journal-ui.js').read_text()
    }
    for key, value in values.items():
        workspace = workspace.replace(key, value)
    (ROOT / 'Chapter_7_Create_Workspace.html').write_text(workspace)
    page('Chapter_7_Create_Preparation.html', 'Create · 课前准备', 7, css, preparation(),
         '<a href="Chapter_7_Create_Workspace.html">工作记录</a>')
    page('Chapter_7_Teacher_Guide.html', 'Create · 教师指南', 7, css, guide(7),
         '<a href="Official_Exam_Resources.html">官方题源</a>')
    build_chapter_directory(7)
    print('Built Chapter 7 portal, preparation, workspace and teacher guide')


if __name__ == '__main__':
    main()
