"""Build the Chapter 8 practice sets, teacher keys and private review record."""
from pathlib import Path
import argparse
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from build_homework_pdf import (
    CONTENT_W, KEY_TINT, LIGHT, MUTED, NAVY, PAGE_H, PAGE_W, TEAL, code_font,
    label, markup, para, register_fonts, rule, style, wrapped,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf'
INK = colors.HexColor('#193148')
LINE = colors.HexColor('#b6c3ce')
WEB = 'https://wenatnyu.github.io/ap-csp-2027/'
PAD = 27
WIDTH = PAGE_W - 2 * PAD
GAP = 16
HALF = (WIDTH - GAP) / 2
NUM = 25
BOTTOM = 39


def new_document(name, title):
    path = OUT / f'AP_CSP_Chapter_8_{name}.pdf'
    c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1, invariant=True)
    c.setTitle('AP CSP Chapter 8 | ' + title)
    c.setAuthor('AP CSP classroom materials')
    return c


def sets(bank):
    lookup = {q['id']: q for q in bank['questions']}
    ids = [qid for s in bank['sets'] for qid in s['questionIds']]
    assert len(ids) == len(set(ids)) == len(lookup) == 40
    for s in bank['sets']:
        yield s, [lookup[qid] for qid in s['questionIds']]


def begin_set(c, s, top=PAGE_H):
    c.bookmarkPage(s['id'], fit='FitH', top=top)
    c.addOutlineEntry(s['title'], s['id'])


def footer(c, section, page, total, teacher=False):
    rule(c, PAD, 34, PAGE_W - PAD, LIGHT, .55)
    text = 'Original classroom practice    /    Credit requires an exact match'
    if teacher:
        text = 'Classroom marks only. Select a lesson to review. Chinese explanations are in the online quiz.'
    label(c, text, PAD, 21, 8.5, False, MUTED)
    label(c, f"{section}     /     {page} of {total}", PAGE_W - PAD, 21, 8.6, True, NAVY, True)
    c.showPage()


def stem_paragraph(text, width, size):
    s = style("review-stem", size=size, leading=size * 1.17)
    s.textColor = NAVY
    body = markup(text)
    if body.endswith('Select TWO.'):
        body = body.replace('Select TWO.', '<b>Select&#160;TWO.</b>')
    elif len(body.rsplit(' ', 1)[-1]) < 7:
        body = '&#160;'.join(body.rsplit(' ', 1))
    p = Paragraph(body, s)
    p.wrap(width, PAGE_H)
    return p


class Choices:
    """Fit A-D into a single row, matching pairs or a vertical list."""
    def __init__(self, opts, width, size, vertical=False):
        layouts = []
        assert len(opts) == 4
        gap = 2.4
        for cols in ([1] if vertical else [4, 2, 1]):
            stride = (width + 9) / cols
            ps = [wrapped(o, stride - 23, size, size * 1.17) for o in opts]
            if cols == 4 and any(p.height > size * 1.18 for p in ps):
                continue
            if cols == 2 and any(p.height > size * 2.35 for p in ps):
                continue
            heights = [max(p.height for p in ps[i:i + cols]) for i in range(0, 4, cols)]
            height = sum(heights) + gap * (len(heights) - 1)
            cost = height + .16 * sum(p.height - size * 1.17 for p in ps)
            layouts.append((cost, height, cols, stride, heights, ps))
        _, self.height, self.cols, self.stride, self.heights, self.ps = min(layouts)
        self.size, self.gap = size, gap

    def draw(self, c, x, y):
        for i, p in enumerate(self.ps):
            xx = x + (i % self.cols) * self.stride
            label(c, chr(65 + i) + '.', xx, y - self.size, self.size, True, NAVY)
            p.drawOn(c, xx + 14, y - p.height)
            if (i + 1) % self.cols == 0:
                y -= self.heights[i // self.cols] + self.gap


def robot_start(c, right, top, height):
    """Show only the starting state described by Q20. Rows run south."""
    cell = min(21, (height - 16) / 4)
    x, y = right - 4 * cell - 6, top - 14
    for i in range(4):
        label(c, str(i + 1), x + (i + .5) * cell - 2.4, y + 4, 8.4, True, MUTED)
        label(c, str(i + 1), x - 10, y - (i + .5) * cell - 3, 8.4, True, MUTED)
    for i in range(5):
        rule(c, x, y - i * cell, x + 4 * cell, LIGHT, .55)
        rule(c, x + i * cell, y, x + i * cell, LIGHT, .55, y - 4 * cell)
    # Blocked cell (2, 2).
    c.setFillColor(MUTED)
    c.rect(x + cell, y - 2 * cell, cell, cell, stroke=0, fill=1)
    for a, b in [(1.25, 1.75), (1.75, 1.25)]:
        rule(c, x + 1.25 * cell, y - a * cell, x + 1.75 * cell, colors.white, 1.2, y - b * cell)
    # North-facing arrow in (3, 2).
    cx, cy = x + 1.5 * cell, y - 2.5 * cell
    rule(c, cx, cy - .31 * cell, cx, TEAL, 1.7, cy + .3 * cell)
    for side in (-1, 1):
        rule(c, cx, cy + .3 * cell, cx + side * .23 * cell, TEAL, 1.7, cy + .03 * cell)


class Question:
    def __init__(self, q, width, size, mono):
        self.q, self.size = q, size
        w = width - NUM
        self.stem = stem_paragraph(q['stem'], w, size)
        self.options = Choices(q['options'], w, size - .2)
        self.code = q.get('code', '').splitlines()
        self.mono = mono
        self.pt = max(9, size - .5)
        self.line = self.pt * 1.17
        self.code_h = self.line * len(self.code)
        self.side = 0
        if self.code and width == WIDTH:
            longest = max(pdfmetrics.stringWidth(row, mono, self.pt) for row in self.code)
            self.side = max(202, longest + 17)
            column = Choices(q['options'], w - self.side, size - .2, True)
            if len(self.code) > 1 and max(self.code_h, column.height) < self.code_h + self.options.height + 3:
                self.options = column
            else:
                self.side = 0
        if self.code:
            assert max(pdfmetrics.stringWidth(row, mono, self.pt) for row in self.code) < (self.side or w) - 7
        if self.side:
            body = max(self.code_h, self.options.height)
        else:
            body = self.options.height + (self.code_h + 4 if self.code else 0)
        self.height = self.stem.height + 4 + body

    def draw(self, c, x, y):
        label(c, self.q['id'], x, y - self.size, self.size, True, TEAL)
        x += NUM
        self.stem.drawOn(c, x, y - self.stem.height)
        y -= self.stem.height + 4
        if self.code:
            rule(c, x, y, x, LIGHT, 1.25, y - self.code_h)
            c.setFont(self.mono, self.pt)
            c.setFillColor(NAVY)
            for i, row in enumerate(self.code):
                c.drawString(x + 6, y - self.pt - self.line * i, row)
            if not self.side:
                y -= self.code_h + 4
        self.options.draw(c, x + self.side, y)
        if self.q['id'] == 'Q20':
            robot_start(c, PAGE_W - PAD, y, self.code_h)
        elif self.side and self.code_h - self.options.height > 38:
            # Blank working lines for tracing state, below the choices.
            left = x + self.side + 14
            n = int((self.code_h - self.options.height - 5) / 18)
            for i in range(n):
                rule(c, left, y - self.code_h + 2 + i * 18, PAGE_W - PAD, LIGHT, .4)


# Keep each timed set separate. The mixed review alternates longer code
# passages with shorter questions. These are the intended page and row breaks.
# Two questions in a row are read from left to right.
PAGES = {
    'diagnostic': [
        (9.5, (1, 1, 1, 1, 1, 1, 1, 1, 2)),
    ],
    'algorithms': [
        (10, (1, 1, 1, 2, 2, 1, 1, 1)),
    ],
    'mixed': [
        (10.3, (1, 1, 1, 1, 2, 1)),
        (10.4, (1, 1, 1, 1, 1, 1)),
        (10.4, (1, 1, 1, 1, 1, 1, 1)),
    ],
}


def practice_header(c, s, qs, start, end):
    first = start == 0
    right = PAGE_W - PAD
    a, b = qs[start]['id'], qs[end - 1]['id']
    label(c, 'AP CSP    /    CHAPTER 8    /    PRACTICE', PAD, PAGE_H - 31, 9.2, True, TEAL)
    if first:
        timing = f"{len(qs)} questions    /    {s['minutes']} min"
        label(c, timing, right, PAGE_H - 31, 9.5, True, NAVY, True)
        label(c, s['title'], PAD, PAGE_H - 52, 17, True, NAVY)
        for field, x, line_end in [('Name or ID', 267, 425), ('Date', 436, right)]:
            label(c, field, x, PAGE_H - 51, 9.2, False, MUTED)
            x += pdfmetrics.stringWidth(field, 'CSP', 9.2) + 5
            rule(c, x, PAGE_H - 53, line_end, MUTED)
        note = 'No calculator. List indices start at 1. The arrow ← means assignment. '
        if any(len(q['answer']) == 2 for q in qs):
            note += 'Circle one answer unless the question says Select TWO.'
        else:
            note += 'Circle one answer for each question.'
        label(c, note, PAD, PAGE_H - 69, 9, False, MUTED)
        y = PAGE_H - 76
    else:
        label(c, f"{s['title']}    /    {a} - {b}", right, PAGE_H - 31, 10.4, True, NAVY, True)
        y = PAGE_H - 41
    rule(c, PAD, y, right, NAVY, 1)
    return y


def shared_passage(c, qs, y, size):
    # Q21 and Q22 share exactly the same scenario. Print it once above both.
    a, b = qs[:2]
    context, sep, first = a['stem'].partition(' Which ')
    assert (a['id'], b['id']) == ('Q21', 'Q22')
    assert sep and b['stem'].startswith(context + sep)
    qs[0] = dict(a, stem='Which ' + first)
    qs[1] = dict(b, stem=b['stem'][len(context) + 1:])
    p = wrapped(context, WIDTH - 72, size, size * 1.17, NAVY)
    c.setFillColor(KEY_TINT)
    c.rect(PAD, y - p.height - 12, WIDTH, p.height + 12, fill=1, stroke=0)
    label(c, 'Q21 - Q22', PAD + 7, y - size - 6, 9.7, True, TEAL)
    p.drawOn(c, PAD + 63, y - p.height - 6)
    return y - p.height - 12


def questions(bank):
    c = new_document('Practice', '40 original review questions')
    mono = code_font()
    total = sum(len(plan) for plan in PAGES.values())
    page = 0
    for s, qs in sets(bank):
        begin_set(c, s)
        start = 0
        for size, plan in PAGES[s['id']]:
            page += 1
            stop = start + sum(plan)
            y = practice_header(c, s, qs, start, stop)
            if s['id'] == 'mixed' and start == 0:
                y = shared_passage(c, qs, y, size)
            rows = []
            for n in plan:
                group = qs[start:start+n]
                row = [Question(q, HALF if n == 2 else WIDTH, size, mono) for q in group]
                rows.append((row, max(item.height for item in row)))
                start += n
            space = (y - BOTTOM - sum(h for _, h in rows)) / len(rows)
            assert space >= 6, (s['id'], page, space)
            for j, (row, height) in enumerate(rows):
                if j:
                    rule(c, PAD, y, PAGE_W - PAD, LIGHT)
                top = y - space / 2
                for col, item in enumerate(row):
                    item.draw(c, PAD + col * (HALF + GAP), top)
                if len(row) == 2:
                    rule(c, PAGE_W/2, top, PAGE_W/2, LIGHT, .45, top - height)
                y -= height + space
            footer(c, s['title'], page, total)
        assert start == len(qs)
    c.save()


def answer_letters(q):
    return ', '.join(chr(65 + i) for i in q['answer'])


def key_table(qs, available):
    """Give the lesson name its own column, next to the full rationale."""
    for size in (10.3, 10.1, 9.9, 9.7, 9.5, 9.3, 9.1, 9):
        possible = []
        for right in (116, 110, 122):
            rows = []
            for q in qs:
                reason = wrapped(q['rationale'], WIDTH - 54 - right, size, size * 1.15)
                lesson = wrapped(q['remediation']['label'], right, size - .2, size * 1.15, TEAL)
                height = max(reason.height, lesson.height, 21)
                rows.append((q, reason, lesson, height))
            gap = (available - sum(r[-1] for r in rows)) / len(qs)
            if gap >= 5.5:
                value = min(gap, 8) - .32 * abs(right - 116)
                possible.append((value, right, rows, gap))
        if possible:
            _, right, rows, gap = max(possible, key=lambda x: x[0])
            return size, PAGE_W - PAD - right, rows, gap
    raise ValueError('Not enough space on the teacher key')


def answer_strip(c, qs, y):
    assert len(qs) in (10, 20)
    stride = WIDTH / 10
    for i, q in enumerate(qs):
        if i % 10 == 0:
            if i:
                y -= 1
            c.setFillColor(KEY_TINT)
            c.rect(PAD, y - 23, WIDTH, 23, fill=1, stroke=0)
            y -= 23
        x = PAD + (i % 10) * stride
        if i % 10:
            rule(c, x, y + 4, x, LIGHT, .45, y + 19)
        label(c, q['id'], x + 3.6, y + 8.1, 8.4, True, MUTED)
        label(c, answer_letters(q), x + 24, y + 7.1, 10.6, True, TEAL)
    return y


def key_section(c, s, qs, top, bottom):
    begin_set(c, s, top + 12)
    title = s['title']
    label(c, title, PAD, top - 14, 15.2, True, NAVY)
    label(c, f"{s['minutes']} min    /    {len(qs)} marks",
          PAGE_W - PAD, top - 13.5, 9.4, True, MUTED, True)
    y = answer_strip(c, qs, top - 21)
    size, ref_x, rows, gap = key_table(qs, y - bottom)
    for i, (q, reason, lesson, height) in enumerate(rows):
        if i:
            rule(c, PAD, y, PAGE_W - PAD, LIGHT)
        start = y - gap / 2
        label(c, q['id'], PAD, start - size, size, True, NAVY)
        label(c, q['topic'], PAD, start - size - 10, 8.2, True, MUTED)
        reason.drawOn(c, PAD + 40, start - reason.height)
        rule(c, ref_x - 7, start, ref_x - 7, LIGHT, .45, start - height)
        lesson.drawOn(c, ref_x, start - lesson.height)
        c.linkURL(WEB + q['remediation']['url'],
                  (ref_x, start - lesson.height, PAGE_W - PAD, start), relative=0, thickness=0)
        y -= height + gap
    assert abs(y - bottom) < .01


def answers(bank):
    c = new_document('Answer_Key', 'Teacher answer key and review lessons')
    diagnostic, algorithms, mixed = list(sets(bank))
    # Q01-Q20 share the front, and the mixed set occupies the reverse.
    for page, sections in enumerate([(diagnostic, algorithms), (mixed,)], 1):
        label(c, 'AP CSP    /    CHAPTER 8    /    TEACHER KEY',
              PAD, PAGE_H - 31, 9.2, True, TEAL)
        label(c, '1 mark each. For Select TWO, accept only the exact pair.',
              PAGE_W - PAD, PAGE_H - 31, 9.1, False, MUTED, True)
        y = PAGE_H - 41
        for i, (s, qs) in enumerate(sections):
            bottom = BOTTOM + 363 if len(sections) == 2 and i == 0 else BOTTOM
            key_section(c, s, qs, y, bottom)
            if i + 1 < len(sections):
                rule(c, PAD, bottom - 2, PAGE_W - PAD, NAVY, .9)
                y = bottom - 9
        footer(c, 'Teacher key', page, 2, True)
    c.save()


def record():
 path=OUT/'AP_CSP_Chapter_8_Review_Record.pdf';c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1);c.setTitle('AP CSP Chapter 8 | Private Review Record');c.setAuthor('Original classroom support')
 def start(title):
  c.setFillColor(INK);c.rect(0,PAGE_H-20,PAGE_W,20,fill=1,stroke=0)
  y=para(c,'AP CSP | My Review Record',42,PAGE_H-42,size=18,leading=23,bold=True)-10
  return para(c,title,42,y,size=11,leading=15,bold=True)-15
 def text(t,y,bold=False):return para(c,t,42,y,size=10,leading=14,bold=bold)-10
 def lines(y,n,gap=21):
  c.setStrokeColor(LINE);c.setLineWidth(.4)
  for k in range(n):c.line(42,y-k*gap,PAGE_W-42,y-k*gap)
  return y-n*gap-9
 def table(rows,widths,y,height):
  for i,row in enumerate(rows):
   x=42
   for val,w in zip(row,widths):
    c.setFillColor(colors.HexColor('#edf3f7') if i==0 else colors.white);c.setStrokeColor(LINE);c.rect(x,y-height,w,height,fill=1,stroke=1)
    end=para(c,val,x+7,y-7,w-14,size=9,leading=12,bold=i==0);assert end>=y-height+3,(val,end)
    x+=w
   y-=height
  return y-15
 def end(y,num):
  assert y>60,y
  c.setStrokeColor(LINE);c.line(42,36,PAGE_W-42,36);c.setFont('CSP',7.5);c.setFillColor(INK);c.drawString(42,24,'Private classroom notes | Not a PPR, submission component or official score')
  c.drawRightString(PAGE_W-42,24,f'{num} / 2');c.showPage()
 y=start('Part A | MCQ error analysis and a specific next step')
 y=text('Date: ______________   Set: ______________   Correct / attempted: __________',y)
 y=text('Record the source: original diagnostic / original algorithms / official CED samples / original mixed. Keep official sample numbers distinct from Q01-Q40.',y)
 y=table([['Question / source','My error and the evidence I missed','Next lesson / retry date'],['','',''],['','',''],['','',''],['','','']],[95,250,CONTENT_W-345],y,61)
 y=text('Possible causes: concept gap; variable/list trace; missed condition; incomplete Select TWO; unsupported inference; guess. Identify the cause, not just the answer letter.',y)
 y=text('One corrected explanation in my own words',y,True);y=lines(y,4)
 y=text('A fresh case to try tomorrow, and how I will know my reasoning improved',y,True);y=lines(y,3)
 end(y,1)
 y=start('Part B | Official written-response review after the timed attempt')
 y=text('Year / Set: ____________________   Practice date: ____________________',y)
 y=text('Use your own suitable program and PPR. Once the formal Create task has begun, teacher feedback on either formal or practice written responses must wait until all three components are finalized. Keep program evidence private.',y)
 y=text('For 2026, review the four WR rows in the official Scoring Guidelines. Video and program requirements are separate rows. This sheet does not measure the full Create score.',y)
 y=table([['Prompt','What this prompt asks / my specific code evidence / explanation gap'],['1',''],['2(a)',''],['2(b)',''],['2(c)','']],[70,CONTENT_W-70],y,78)
 y=text('One writing target for the next complete 60-minute set',y,True);y=lines(y,3)
 y=text('Use the matching year and Set scoring guide after answering. A partial bullet is not an invented official half point. Read all conditions in the relevant scoring row.',y)
 c.setFont('CSP',8);c.setFillColor(INK);c.drawString(42,52,'2026 official questions and scoring guide: see Chapter_8_R04.html and Official_Exam_Resources.html')
 end(y,2);c.save();print(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=OUT)
    parser.add_argument('--skip-record', action='store_true')
    args = parser.parse_args()
    register_fonts()
    OUT = args.output_dir
    OUT.mkdir(parents=True, exist_ok=True)
    bank = json.loads((ROOT / 'review/questions.json').read_text())
    questions(bank)
    answers(bank)
    if not args.skip_record:
        record()
