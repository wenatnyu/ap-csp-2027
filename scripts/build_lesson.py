"""Build standalone lessons, chapter directories and the course homepage."""
from pathlib import Path
import html
import json
import re
from build_directory import build_course, LABS

ROOT = Path(__file__).resolve().parents[1]
L01 = dict(chapter=1, id='L01', number='01', title='Bits, Binary & Representation', shortTitle='Bits & Binary',
           filename='AP_CSP_L01_Bits_and_Binary.html', minutes=90,
           topicSummary='Bits, context, binary conversions, capacity, overflow and roundoff.',
           homeworkInstructions='Q1–Q6: select the best answer, except Q5, where two answers are required. Q7–Q12: show your reasoning. Binary integer encodings here are nonnegative; ignore storage padding unless stated.')

def lesson_sources():
    yield L01, ROOT/'scripts/slides.json', ROOT/'lesson-exercises.json', ROOT/'scripts/teacher-guide.html'
    for folder in sorted((ROOT/'lessons').glob('L*')):
        if all((folder/name).exists() for name in ['meta.json','slides.json','exercises.json','guide.html']):
            yield json.loads((folder/'meta.json').read_text()), folder/'slides.json', folder/'exercises.json', folder/'guide.html'

def lesson_picker(lessons, current):
    options=[]
    for chapter in sorted({m.get('chapter',1) for m in lessons}):
        options.append(f'<optgroup label="Chapter {chapter}">')
        for m in lessons:
            if m.get('chapter',1) == chapter:
                selected=' selected' if m['id']==current else ''
                options.append(f'<option value="{m["filename"]}"{selected}>{m["number"]} · {html.escape(m["shortTitle"])}</option>')
        options.append('</optgroup>')
    return ''.join(options)

def cover(slide, question, svg):
    heading=re.search(r'<h1>(.*?)</h1>',slide['html']).group(1).replace('<br>',' ')
    subtitle=re.search(r'<p class="zh">(.*?)</p>',slide['html']).group(1)
    slide['note']=html.unescape(subtitle)+'。'+slide['note']
    slide['kind']='opening'
    slide['html']=(f'<h1>{heading}</h1><p class="prompt">{html.escape(question)}</p>'
                   f'<figure class="visual" tabindex="0">{svg}</figure>')

def homework_instructions(text):
    """Print the full directions. On screen the heading and Q5 already state these rules."""
    repeated = re.compile(
        r'(?:Chapter \d+ Check: )?(?:(?:Answer|Complete) all )?12 (?:original )?questions'
        r'(?: \(30 marks, about 40 minutes\)| in about 40 minutes|, 30 (?:teacher|classroom) marks(?:, about \d+ minutes)?)?\. '
        r'|(?:For )?Q5(?: requires|: select| select) exactly (?:TWO|two)(?: choices| selections| answers)?\. '
    )
    if text.startswith('Q1–Q6: select the best answer, except Q5, where two answers are required.'):
        return ('<span class="print-only">'+html.escape(text)+'</span>'
                '<span class="screen-only">Choose one answer unless marked otherwise. Show your reasoning for Q7–Q12. '
                'Assume nonnegative integers and no padding unless stated.</span>')
    return repeated.sub(r'<span class="print-only">\g<0></span>',html.escape(text))

def build_lesson(meta, slides_path, exercise_path, guide_path, *, picker, preview, question, practice, coverage):
    slides=json.loads(slides_path.read_text())
    exercises=json.loads(exercise_path.read_text())
    assert len(slides)==23, (meta['id'],len(slides))
    assert len(exercises['questions'])==12
    assert sum(q['marks'] for q in exercises['questions'])==exercises['totalMarks']==30
    if slides[0].get('kind')=='dark': cover(slides[0],question,preview)
    css=(ROOT/'scripts/lesson.css').read_text()
    runtime=(ROOT/'scripts/runtime.js').read_text()
    if meta['id'] in {'L05','L18','L20','L25'}:
        css+='\n'+(ROOT/'scripts/slide-demos.css').read_text()
        runtime=(ROOT/'scripts/slide-demos.js').read_text()+'\n'+runtime
    for key,data in [('__SLIDES__',slides),('__EXERCISES__',exercises),('__PRACTICE__',practice)]:
        runtime=runtime.replace(key,json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
    sources=[]
    for topic in coverage:
        if meta['id'] in topic['lessons']:
            page=re.split('[–-]',str(topic['cedPage']))[0]
            link=f'resources/AP_CSP_Course_and_Exam_Description.pdf#page={page}'
            sources.append(f'<a href="{link}" target="_blank" rel="noopener">{topic["topic"]} {html.escape(topic["title"])}</a>')
    python_link=f'<a href="Snakify_Practice.html#{meta["id"]}">Snakify</a>' if practice else ''
    chapter=meta.get('chapter',1)
    lab=LABS[chapter]
    guide=guide_path.read_text()+f'<p class="teacher-note"><a href="Chapter_{chapter}.html">← Chapter {chapter} overview</a> · <a href="{lab}">Interactive lab</a></p>'
    replacements={'__CSS__':css, '__GUIDE__':guide, '__JS__':runtime,
                  '__PICKER__':picker, '__LAB__':lab, '__PYTHON_LINK__':python_link,
                  '__SOURCES__':'Course and Exam Description · '+' · '.join(sources),
                  '__CHAPTER__':str(chapter), '__NUMBER__':meta['number'], '__LESSON_ID__':meta['id'], '__TITLE__':html.escape(meta['title']),
                  '__SHORT_TITLE__':html.escape(meta['shortTitle']), '__DURATION__':str(exercises['durationMinutes']),
                  '__INSTRUCTIONS__':homework_instructions(meta['homeworkInstructions'])}
    page=(ROOT/'scripts/lesson.template.html').read_text()
    for key,value in replacements.items(): page=page.replace(key,value)
    (ROOT/meta['filename']).write_text(page)
    print('Built',meta['filename'])

def main():
    sources=list(lesson_sources())
    practice=json.loads((ROOT/'scripts/snakify.json').read_text())
    questions=json.loads((ROOT/'scripts/opening-questions.json').read_text())
    coverage=json.loads((ROOT/'audit/coverage.json').read_text())
    previews=json.loads((ROOT/'scripts/lesson-previews.json').read_text())
    for meta,*_ in sources:
        preview=ROOT/'lessons'/meta['id']/'preview.svg'
        if preview.exists(): previews[meta['id']]=preview.read_text()
    for args in sources:
        ident=args[0]['id']
        build_lesson(*args,picker=lesson_picker([m for m,*_ in sources],ident),preview=previews[ident],
                     question=questions.get(ident),practice=practice.get(ident,[]),coverage=coverage)
    build_course([meta for meta,*_ in sources])
    print('Built course and chapter directories')

if __name__=='__main__': main()
