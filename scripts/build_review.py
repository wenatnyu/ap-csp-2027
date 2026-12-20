"""Build the five review lessons and the original practice tool."""
from pathlib import Path
import json
from build_create import classroom_notes, esc, guide, header, listing, page

ROOT = Path(__file__).resolve().parents[1]


def lesson(s, number):
    plan = ''.join(
        f'<tr><td>{b["start"]}–{b["end"]} min</td><td>{esc(b["title"])}</td><td>{esc(b["task"])}</td></tr>'
        for b in s['blocks'])
    previous = (f'<a href="Chapter_8_R{number-1:02}.html">← Previous lesson</a>' if number > 1
                else '<a href="Chapter_8.html">← Review</a>')
    following = (f'<a href="Chapter_8_R{number+1:02}.html">Next lesson →</a>' if number < 5
                 else '<a href="index.html">Course →</a>')
    return f'''<article class="lesson-content" lang="en">
<h1>{esc(s["title"])}</h1>
<details class="plan"><summary>Lesson plan · 90 min</summary>
<p lang="zh-CN">{esc(s["zh"])}</p>
<p>{esc(s["summary"])}</p>
{listing(s["objectives"])}
<div class="plan-table"><table><thead><tr><th>Time</th><th>Focus</th><th>Task</th></tr></thead>
<tbody>{plan}</tbody></table></div>
</details>
{classroom_notes(s['contentHtml'])}
<section class="section"><h2>After class</h2>{listing(s['homework'])}
<a href="output/pdf/AP_CSP_Chapter_8_Review_Record.pdf">Review sheet PDF</a></section>
<details class="teacher-note" lang="zh-CN"><summary>课后复盘与分层支持</summary>{listing(s["teacherNotes"])}</details>
<nav class="actions" aria-label="Review">{previous}<a href="Official_Exam_Resources.html">Official resources</a>{following}</nav>
</article>'''


def main():
    from build_directory import build_chapter_directory

    sessions = json.loads((ROOT / 'review/sessions.json').read_text())['sessions']
    bank = json.loads((ROOT / 'review/questions.json').read_text())
    assert len(sessions) == 5 and len(bank['questions']) == 40
    assert len({q['id'] for q in bank['questions']}) == 40
    assert [s['id'] for s in bank['sets']] == ['diagnostic', 'algorithms', 'mixed']
    assert [len(s['questionIds']) for s in bank['sets']] == [10, 10, 20]
    assert len({qid for s in bank['sets'] for qid in s['questionIds']}) == 40
    for q in bank['questions']:
        assert len(q['options']) == 4 and len(q['answer']) in [1, 2] and len(set(q['answer'])) == len(q['answer'])
        assert all(type(a) is int and 0 <= a < 4 for a in q['answer']) and q['rationale'] and q['explanation']
        if len(q['answer']) == 2:
            assert 'select two' in q['stem'].lower()
        assert (ROOT / q['remediation']['url'].split('#')[0]).exists()
    css = (ROOT / 'scripts/create.css').read_text() + '\n' + (ROOT / 'scripts/review.css').read_text()
    for n, s in enumerate(sessions, 1):
        assert s['id'] == f'R{n:02}' and s['minutes'] == 90
        end = 0
        for b in s['blocks']:
            assert b['start'] == end and b['end'] > end
            end = b['end']
        assert end == 90
        page(f'Chapter_8_{s["id"]}.html', s['id'] + ' · ' + s['title'], 8, css, lesson(s, n),
             f'<span>{s["id"]}</span>')
    page('Chapter_8_Teacher_Guide.html', 'Review · Teacher Guide', 8, css, guide(8))
    template = (ROOT / 'scripts/review-quiz.template.html').read_text()
    tab_labels = {'diagnostic': 'Diagnostic', 'algorithms': 'Algorithms', 'mixed': 'Mixed'}
    replacements = {
        '__HEADER__': header(8, '<a href="Official_Exam_Resources.html">官方题源</a>'),
        '__CSS__': css,
        '__TABS__': ''.join(f'<a id="tab-{k}" href="#{k}">{label}</a>' for k, label in tab_labels.items()),
        '__DATA__': json.dumps(bank, ensure_ascii=False).replace('<','\\u003c'),
        '__CORE__': (ROOT / 'scripts/review-core.js').read_text(),
        '__UI__': (ROOT / 'scripts/review-ui.js').read_text(),
    }
    for key, value in replacements.items():
        template = template.replace(key, value)
    (ROOT / 'Chapter_8_Quiz.html').write_text(template)
    build_chapter_directory(8)
    print('Built Chapter 8 portal, five review lessons, quiz and teacher guide')


if __name__ == '__main__':
    main()
