"""Course and chapter directories share one compact lesson list."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'
CHAPTERS = {
    1: 'Computing & Representation',
    2: 'Digital Data & Analysis',
    3: 'Algorithms & Programming',
    4: 'Lists, Procedures & Algorithms',
    5: 'Systems & the Internet',
    6: 'Impact of Computing',
    7: 'Create Performance Task',
    8: 'Exam Review',
}
LABS = {
    1: 'Chapter_1_Programming_Lab.html', 2: 'Chapter_2_Data_Lab.html',
    3: 'Chapter_3_Programming_Lab.html', 4: 'Chapter_4_Algorithms_Lab.html',
    5: 'Chapter_5_Network_Lab.html', 6: 'Chapter_6_Impact_Lab.html',
}
ICONS = {
    'arrow': 'm7 4 8 8-8 8',
    'slide': 'M3 4h18v13H3zM12 17v4m-5 0h10M10 8l5 2.5-5 2.5z',
    'work': 'M9 4H5v17h14V4h-4M9 2h6v4H9zM8 13l2.5 2.5 5-5',
}
def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def chapter_id(number):
    return {7: 'create-module', 8: 'review-module'}.get(number, f'chapter-{number}')


def render(filename, title, content):
    text = (SCRIPTS / 'course.template.html').read_text()
    text = text.replace('__TITLE__', escape(title)).replace('__CONTENT__', content)
    (ROOT / filename).write_text(text.replace('__CSS__', (SCRIPTS / 'directory.css').read_text()))


def lessons_in(number, lessons):
    if number < 7:
        return [(m['id'], m['shortTitle'], m['filename']) for m in lessons if m.get('chapter',1) == number]
    folder = 'create' if number == 7 else 'review'
    sessions = json.loads((ROOT / folder / 'sessions.json').read_text())['sessions']
    return [(s['id'], s['title'], 'Chapter_7_Create_Workspace.html#'+s['id'] if number == 7
             else f'Chapter_8_{s["id"]}.html') for s in sessions]


def row(ident, title, url):
    actions = ''
    if ident.startswith('L'):
        actions = f'''<div class="tools">
<a href="{url}" aria-label="{ident} 课件" title="课件">{icon('slide')}<span>课件</span></a>
<a href="{url}#homework" aria-label="{ident} 作业" title="作业">{icon('work')}<span>作业</span></a>
</div>'''
    return f'''<li class="lesson"><a class="title" href="{url}" lang="en"><span>{ident}</span>{escape(title)}</a>{actions}</li>'''


def links(items):
    return ''.join(f'<a href="{escape(url)}">{escape(text)}</a>' for url, text in items)


def fold(label, content, anchor):
    return f'<details class="fold" id="{anchor}"><summary>{icon("arrow")}{label}</summary>{content}</details>'


def lesson_list(number, records, home=False):
    if number < 7:
        items = [(LABS[number], '实验室')]
    elif number == 7:
        items = [('Chapter_7_Create_Preparation.html', '课前准备'),
                 ('Chapter_7_Create_Workspace.html', '工作日志')]
    else:
        items = [('Chapter_8_Quiz.html', '限时练习'), ('Official_Exam_Resources.html#frq', '历年 FRQ')]
    if home:
        items.append((f'Chapter_{number}.html', '章节资料'))
    elif number < 7:
        project = number in (1,3,4)
        sheet = 'Project' if project else 'Investigation'
        items.append((f'output/pdf/AP_CSP_Chapter_{number}_{sheet}_Sheet.pdf', '项目记录单' if project else '调查记录单'))
        if number == 2:
            items.append(('data/chapter2-commute.json', '数据集'))
        if number in (3,4):
            items.append((LABS[number]+'#project', '项目起始代码'))
    elif number in (7,8):
        items.append((f'Chapter_{number}_Teacher_Guide.html', '教师指南'))
    bar = ' id="prepare"' if number == 7 else ''
    anchor = f' id="list-{number}"' if home else ' id="sessions"' if number == 7 else ' id="lessons"'
    rows = '\n'.join(row(*item) for item in records)
    return f'<nav class="chapter-bar"{bar}>{links(items)}</nav><ul class="lessons"{anchor}>{rows}</ul>'


def resources(number, records):
    if number < 7:
        practice = json.loads((SCRIPTS / 'snakify.json').read_text())
        rows = []
        for ident, title, url in records:
            extra = f'<a href="Snakify_Practice.html#{ident}">Snakify</a>' if ident in practice else '<span></span>'
            rows.append(f'''<span>{ident}</span><a href="{url}#guide">教师指南</a>
<a href="output/pdf/AP_CSP_{ident}_Homework.pdf">学生卷</a>
<a href="output/pdf/AP_CSP_{ident}_Answer_Key.pdf">答案</a>{extra}''')
        filename = 'chapter.template.html' if number == 1 else f'chapter{number}.template.html'
        notes = (SCRIPTS / filename).read_text()
        downloads = fold('教师指南与下载', '<div class="downloads">'+''.join(rows)+'</div>', 'materials')
        return downloads + fold('教学安排', f'<div class="guide" lang="zh-CN">{notes}</div>', 'guide')
    if number == 7:
        docs = [('Create_Journal', '工作记录'), ('Submission_Checklist', '提交自查'), ('Teacher_Guide', '教师速查')]
        sources = json.loads((ROOT / 'create/sessions.json').read_text())['sources']
        refs = [(s['url'], s['title'].removeprefix('College Board · ')) for s in sources]
        refs.append(('Official_Exam_Resources.html#frq', '历年 FRQ'))
    else:
        docs = [('Practice', '学生卷'), ('Answer_Key', '答案解析'), ('Review_Record', '复盘记录')]
        refs = [
            ('Official_Exam_Resources.html', '官方题源'),
            ('https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam', '考试说明'),
            ('https://apcentral.collegeboard.org/help-center/can-students-try-sample-ap-exam-questions-bluebook-testing-app-exam-day', 'Bluebook 预览'),
            ('https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-course-and-exam-description.pdf', '课程与考试说明'),
        ]
    pdfs = [(f'output/pdf/AP_CSP_Chapter_{number}_{suffix}.pdf', name) for suffix,name in docs]
    return (fold('打印资料', '<div class="links">'+links(pdfs)+'</div>', 'materials' if number==7 else 'print')
            + fold('官方资料', '<div class="links">'+links(refs)+'</div>', 'sources'))


def build_chapter_directory(number, lessons=()):
    title = CHAPTERS[number]
    content = f'''<div class="chapter-head">
<a href="index.html#{chapter_id(number)}" aria-label="返回课程目录">← 第 {number} 章</a>
<h1 lang="en">{escape(title)}</h1></div>'''
    records = lessons_in(number, lessons)
    assert records
    content += lesson_list(number, records) + resources(number, records)
    content += '<nav class="neighbours" aria-label="章节导航">'
    if number > 1:
        content += f'<a rel="prev" href="Chapter_{number-1}.html">← 上一章</a>'
    if number < 8:
        content += f'<a rel="next" href="Chapter_{number+1}.html">下一章 →</a>'
    render(f'Chapter_{number}.html', f'AP CSP · {title}', content+'</nav>')


def build_course(lessons):
    sections = ['<h1 class="sr-only">课程目录</h1>']
    for number, title in CHAPTERS.items():
        records = lessons_in(number, lessons)
        sections.append(f'''<details name="chapters" class="chapter" id="{chapter_id(number)}">
<summary><span class="number">{number:02}</span><span class="topic" lang="en">{escape(title)}</span>{icon('arrow')}</summary>
<div class="chapter-body">{lesson_list(number,records,home=True)}</div>
</details>''')
    render('index.html', 'AP Computer Science Principles', '\n'.join(sections))
    for number in LABS:
        build_chapter_directory(number, lessons)


if __name__ == '__main__':
    from build_lesson import lesson_sources
    build_course([meta for meta,*_ in lesson_sources()])
    for n in (7,8):
        build_chapter_directory(n)
