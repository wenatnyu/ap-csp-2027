#!/usr/bin/env python3
"""Build an AP CSP printable homework sheet and its teacher answer key.

Requires reportlab. Reads the shared lesson-exercises.json so the website and
printable versions use the same questions, answers, and teacher mark scheme.
Run from any working directory: python3 scripts/build_homework_pdf.py
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, PageTemplate,
    Paragraph, Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
PAGE_W, PAGE_H = A4
MARGIN = 42
CONTENT_W = PAGE_W - 2 * MARGIN
INK = colors.HexColor("#181818")
RULE = colors.HexColor("#A0A0A0")
LESSON_LABEL = "Lesson 01"
LESSON_TITLE = "Bits and Binary"
INSTRUCTIONS = "Work without a calculator. Unless stated otherwise, binary values are unsigned integers."


def register_fonts():
    runtime = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies"
    candidates = [
        runtime / "node/node_modules/pdfjs-dist/standard_fonts",
        Path("/usr/share/fonts/truetype/liberation2"),
        Path("/usr/share/fonts/truetype/liberation"),
    ]
    for directory in candidates:
        if (directory / "LiberationSans-Regular.ttf").is_file():
            pdfmetrics.registerFont(TTFont("CSP", str(directory / "LiberationSans-Regular.ttf")))
            pdfmetrics.registerFont(TTFont("CSP-Bold", str(directory / "LiberationSans-Bold.ttf")))
            pdfmetrics.registerFont(TTFont("CSP-Italic", str(directory / "LiberationSans-Italic.ttf")))
            pdfmetrics.registerFontFamily("CSP", normal="CSP", bold="CSP-Bold", italic="CSP-Italic", boldItalic="CSP-Bold")
            return
    raise RuntimeError("Liberation Sans TTF files were not found. Install Liberation fonts or update register_fonts().")


def clean(value):
    return str(value).replace("\u2011", "-").replace("\u2013", "-").replace("\u2014", "-").replace("`", "")


def markup(value):
    text = escape(clean(value).expandtabs(2))
    # Paragraph collapses ordinary whitespace; retain meaningful pseudocode indentation.
    text = re.sub(r"(?m)^ +", lambda m: "&#160;" * len(m[0]), text).replace("\n", "<br/>")
    supers = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ", "0123456789n")
    subs = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ]+", lambda m: "<super>" + m[0].translate(supers) + "</super>", text)
    return re.sub(r"[₀₁₂₃₄₅₆₇₈₉]+", lambda m: "<sub>" + m[0].translate(subs) + "</sub>", text)


def style(name="body", size=10.3, leading=14.0, **kwargs):
    return ParagraphStyle(name, fontName="CSP", fontSize=size, leading=leading,
                          textColor=INK, alignment=TA_LEFT, **kwargs)


def para(c, text, x, y, width=CONTENT_W, size=10.3, leading=14.0, bold=False):
    s = style(size=size, leading=leading)
    if bold:
        s.fontName = "CSP-Bold"
    p = Paragraph(markup(text), s)
    _, height = p.wrap(width, PAGE_H)
    p.drawOn(c, x, y - height)
    return y - height


def footer(c, page, total, key=False):
    c.setStrokeColor(RULE)
    c.setLineWidth(.35)
    c.line(MARGIN, 36, PAGE_W - MARGIN, 36)
    c.setFont("CSP", 8)
    c.setFillColor(INK)
    c.drawString(MARGIN, 23, f"AP CSP | {LESSON_LABEL} | " + ("Teacher answer key" if key else "Student homework"))
    c.drawRightString(PAGE_W - MARGIN, 23, f"{page} / {total}")


# Student layout uses the full printable A4 area. Other worksheets and the
# marking guide keep the shared dimensions above.
PAD = 32
BODY = PAGE_W - 2*PAD
GAP = 21
HALF = (BODY-GAP)/2
NUMBER = 20
BOTTOM = 46
NAVY = colors.HexColor('#192E48')
TEAL = colors.HexColor('#075F60')
MUTED = colors.HexColor('#43596A')
LIGHT = colors.HexColor('#A5B3BC')
WRITE = colors.HexColor('#97A3AD')
PITCH = 17.0
CODE = re.compile(r'^\s*(?:[{}]$|[a-zA-Z_]\w*(?:\[\d+\])?\s*←\s|(?:IF|DISPLAY)\s*\(|REPEAT (?:UNTIL|\d+ TIMES)|ELSE$|FOR EACH |PROCEDURE |RETURN\()')


def code_font():
    for f in ('/System/Library/Fonts/Menlo.ttc',
              '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
              '/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf'):
        if Path(f).is_file():
            face = TTFont('HomeworkMono', f)
            if all(ord(ch) in face.face.charToGlyph for ch in '←→≥≤'):
                pdfmetrics.registerFont(face)
                return 'HomeworkMono'
    return 'CSP'


def label(c, text, x, y, size=10, bold=False, ink=INK, right=False):
    if c is None:
        return
    face = 'CSP-Bold' if bold else 'CSP'
    c.setFillColor(ink)
    c.setFont(face, size)
    if right:
        c.drawRightString(x, y, text)
    else:
        c.drawString(x, y, text)


def rule(c, x, y, x2, ink=LIGHT, width=.45, end=None):
    if c is not None:
        c.setLineWidth(width)
        c.setStrokeColor(ink)
        c.line(x, y, x2, y if end is None else end)


def wrapped(text, width, size=10.4, leading=12.7, ink=INK, face='CSP'):
    s = style('question', size=size, leading=leading)
    s.fontName, s.textColor = face, ink
    p = Paragraph(markup(text), s)
    p.wrap(width, PAGE_H)
    return p


def directions(text):
    # Numeric totals, timing and the multi-select rule are in fixed headings.
    text = re.sub(r'^(?:Chapter \d+ Check: )?(?:(?:Answer|Complete) all )?12 (?:original )?questions[^.]*\. ', '', text)
    text = re.sub(r'(?:For )?Q5(?: requires|: select| select) exactly (?:TWO|two)(?: choices| selections| answers)?\. ', '', text)
    return re.sub(r';\s+(\w)', lambda m: '. ' + m[1].upper(), text)


def student_header(c, data, page):
    lesson = LESSON_LABEL.split()[-1]
    right = PAGE_W-PAD
    top = PAGE_H-30
    label(c, 'AP CSP    /    HOMEWORK '+lesson, PAD, top-8, 9.1, True, TEAL)
    if page == 1:
        label(c, f"{data['durationMinutes']} min    /    {data['totalMarks']} marks", right, top-8, 9.4, True, NAVY, True)
        size = min(17.5, 205 / pdfmetrics.stringWidth(LESSON_TITLE,'CSP-Bold',1))
        label(c, LESSON_TITLE, PAD, top-31, size, True, NAVY)
        for name, pos, span in [('Name',218,129),('Class',357,76),('Date',443,BODY-443)]:
            label(c,name,PAD+pos,top-30,9,False,MUTED)
            start = PAD+pos+pdfmetrics.stringWidth(name,'CSP',9)+4
            rule(c,start,top-32,PAD+pos+span,MUTED)
        y=top-40
        info=wrapped(directions(INSTRUCTIONS),BODY,9.5,11.8,MUTED)
        if c is not None:
            info.drawOn(c,PAD,y-info.height)
        return y-info.height-9
    label(c,LESSON_TITLE,right,top-8,10,True,NAVY,True)
    return top-18


def section(c, y, written=False, continued=False):
    rule(c,PAD,y,PAGE_W-PAD,NAVY,1.05)
    if written:
        title = 'Written responses' + ('  /  continued' if continued else '')
        note = 'Show your reasoning.     4 marks each'
    else:
        title = 'Multiple choice'
        note = 'Circle one answer per question and two for Q5.     1 mark each'
    label(c,title,PAD,y-16,11.6,True,NAVY)
    label(c,note,PAGE_W-PAD,y-15.5,9.2,False,MUTED,True)
    return y-25


def student_footer(c, page, total):
    rule(c, PAD,35,PAGE_W-PAD)
    label(c,'Original classroom practice    /    Teacher-assigned marks',PAD,22,8.2,False,MUTED)
    label(c,f'{page} / {total}',PAGE_W-PAD,22,8.7,True,NAVY,True)


def prompt_parts(text, width, mono):
    # Keep code indentation and wrap prose separately. Each part is measured
    # once, then drawn at that exact width.
    rows=[]
    for i, line in enumerate(text.splitlines()):
        code = '\n' in text and CODE.match(line) is not None
        gap = 2 if i and code != rows[-1][0] else 0
        indent = 6 if code else 0
        p = wrapped(line,width-indent,9.7,11.9,NAVY,mono) if code else wrapped(line,width)
        rows.append((code, gap, indent, p))
    return rows


def options_block(opts, w):
    candidates=[]
    for cols in (4,2,1):
        cw=(w+9)/cols - 9
        items = [wrapped(o['text'],cw-16,10,12.1) for o in opts]
        if cols==4 and any(p.height>12.2 for p in items):
            continue
        if cols==2 and max(p.height for p in items)>36.4:
            continue
        rows=[items[i:i+cols] for i in range(0,len(items),cols)]
        sizes=[max(13,max(p.height for p in row)) for row in rows]
        height=sum(sizes)+(len(rows)-1)*3.1
        # Prefer single-line choices to narrow, multi-line columns.
        cost=height+sum(max(0,p.height-12.1)*.18 for p in items)
        candidates.append((cost,cols,cw,items,sizes,height))
    return min(candidates,key=lambda item:item[0])


class StudentItem:
    def __init__(self,q,width,mono):
        self.q,self.width=q,width
        self.number=q['id'].lstrip('Q')
        w=width-NUMBER
        self.text=prompt_parts(q['prompt'],w,mono)
        self.stem=sum(gap+p.height for _,gap,_,p in self.text)
        self.choice=options_block(q['options'],w) if q.get('options') else None
        self.lines=0 if self.choice else max(q.get('lines',7),q.get('minLines',0))
        self.height=self.stem+(5+self.choice[-1] if self.choice else PITCH*self.lines+1)

    def draw(self,c,x,top,available,step):
        label(c,self.number+'.',x,top-10.25,10.6,True,TEAL)
        x+=NUMBER
        y=top
        for code,gap,indent,p in self.text:
            y-=gap+p.height
            p.drawOn(c,x+indent,y)
        if self.choice:
            _,cols,cw,items,sizes,_=self.choice
            y-=5
            for i,p in enumerate(items):
                xx=x+(i%cols)*(cw+9)
                label(c,self.q['options'][i]['label']+'.',xx,y-9.95,10.1,True,NAVY)
                p.drawOn(c,xx+15,y-p.height)
                if (i+1)%cols==0:
                    y-=sizes[i//cols]+3.1
            return 0
        room=available-self.stem-1
        lines=max(self.lines,int((room+.001)/step))
        if step<PITCH-.01 or room+.01<lines*step:
            raise ValueError(f'Insufficient writing space on {self.q["id"]}')
        for n in range(lines):
            rule(c,x,top-available+n*step,x+self.width-NUMBER,WRITE,.4)
        return lines


class StudentRow:
    def __init__(self,items):
        self.items=items
        self.height=max(x.height for x in items)
        self.written=bool(items[0].lines)
        self.slack=sum(self.height-x.height for x in items)
        self.paired=len(items)==2

    def draw(self,c,y,room,spaces):
        # Align both columns on the same writing grid, from the bottom up.
        step=0
        if self.written:
            tight=min((room-item.stem-1)/item.lines for item in self.items)
            step=min(20,tight)
            if not self.paired:
                space=room-self.items[0].stem-1
                step=space/max(self.items[0].lines,round(space/19.5))
        for i,item in enumerate(self.items):
            n=item.draw(c,PAD+i*(HALF+GAP),y,room,step)
            if n:
                spaces[item.q['id']]=n
        if self.paired:
            x=PAGE_W/2
            rule(c,x,y-1,x,LIGHT,.4,y-room+1)


def required(rows):
    return sum(r.height for r in rows)+sum(14 if r.written else 12 for r in rows[:-1])


def worksheet_plan(data):
    # Choose whole-question rows in order. Dense code and substantial prose
    # need full-width writing lines; short traces and calculations can share.
    from itertools import product
    mono=code_font()
    questions=data['questions']
    full=[StudentItem(q,BODY,mono) for q in questions]
    half=[StudentItem(q,HALF,mono) for q in questions]
    single=[StudentRow([q]) for q in full]
    pair=[StudentRow(half[i:i+2]) for i in range(11)]
    choice_sets=[]
    for bits in product((0,1),repeat=3):
        rows=[]
        for i,b in enumerate(bits):
            rows+= [pair[i*2]] if b else single[i*2:i*2+2]
        choice_sets.append(rows)
    def layouts(i,end):
        if i==end:
            yield []
            return
        for remaining in layouts(i+1,end):
            yield [single[i]]+remaining
        if i+1<end and all(t.lines<=9 and len(str(t.q['answer']))<=295 for t in (half[i],half[i+1])):
            for remaining in layouts(i+2,end):
                yield [pair[i]]+remaining

    first=section(None,student_header(None,data,1))-BOTTOM
    other=section(None,student_header(None,data,2),True)-BOTTOM
    def penalty(rows):
        cost=0
        for r in rows:
            if r.paired and r.written:
                cost+=sum(14+len(str(t.q['answer']))/8+max(0,len(str(t.q['answer']))-175)*.5 for t in r.items)
            if r.paired:
                cost+=r.slack*.28
        return cost

    plans=[]
    for mc in choice_sets:
        free=first-required(mc)
        if free<0:
            continue
        # Separately budget the written section heading on a mixed page.
        for split in (8,7,6):
            for w1 in layouts(6,split):
                f=free-(required(w1)+39 if w1 else 0)
                if f<0:
                    continue
                for w2 in layouts(split,12):
                    g=other-required(w2)
                    if g<0:
                        continue
                    score=penalty(mc+w1+w2)+.11*abs(f-g)+.05*(f+g)
                    score+=.53*max(0,48-f)+.4*max(0,25-g)
                    score+=10*(3-sum(r.paired for r in mc))
                    plans.append((score,[(mc,w1),([],w2)]))
    if not plans:
        # Longer worksheets get two roomy, balanced written pages.
        for mc in choice_sets:
            if required(mc)>first:
                continue
            for split in (9,8,10):
                for w1,w2 in product(layouts(6,split),layouts(split,12)):
                    h1,h2=required(w1),required(w2)
                    if max(h1,h2)>other:
                        continue
                    score=penalty(w1+w2)+abs(h1-h2)*.35+(first-required(mc))*.25
                    plans.append((score,[(mc,[]),([],w1),([],w2)]))
    if not plans:
        raise ValueError('Unable to fit the worksheet without splitting a question')
    return min(plans,key=lambda plan:plan[0])[1]


def draw_rows(c,rows,y,h,spaces):
    gaps=max(0,len(rows)-1)
    spare=h-required(rows)
    assert spare>=-.01, (spare,LESSON_LABEL)
    written=rows[0].written
    gap=(14 if written else 12)
    if gaps:
        gap+=min(6 if written else 12,spare/gaps*(.2 if written else 1))
    extra=(h-sum(r.height for r in rows)-gap*gaps)/len(rows)
    for i,r in enumerate(rows):
        room=r.height+extra
        r.draw(c,y,room,spaces)
        y-=room
        if i<gaps:
            if not written:
                rule(c,PAD,y-gap/2,PAGE_W-PAD)
            y-=gap
    return y


def build_student(data,destination):
    assert len(data['questions'])==12
    pages=worksheet_plan(data)
    c=canvas.Canvas(str(destination),pagesize=A4,pageCompression=1,invariant=True)
    c.setTitle(f'AP CSP {LESSON_LABEL} - {LESSON_TITLE} - Student Homework')
    c.setAuthor('Teacher-created AP-style practice')
    spaces={}
    for i,(mc,written) in enumerate(pages,1):
        y=student_header(c,data,i)
        if mc:
            y=section(c,y)
            h=y-BOTTOM
            if written:
                spare=h-required(mc)-required(written)-39
                h=required(mc)+min(45,spare*.44)
            y=draw_rows(c,mc,y,h,spaces)
            y-=14
        if written:
            y=section(c,y,True,bool(spaces))
            draw_rows(c,written,y,y-BOTTOM,spaces)
        student_footer(c,i,len(pages))
        c.showPage()
    c.save()
    return spaces


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_pages = []

    def showPage(self):
        self._saved_pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        count = len(self._saved_pages)
        for state in self._saved_pages:
            self.__dict__.update(state)
            footer(self, self._pageNumber, count, key=True)
            super().showPage()
        super().save()


def build_key(data, destination):
    doc = BaseDocTemplate(str(destination), pagesize=A4, leftMargin=MARGIN,
                          rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=51,
                          title=f"AP CSP {LESSON_LABEL} - Teacher Answer Key", author="Teacher-created AP-style practice")
    frame = Frame(MARGIN, 51, CONTENT_W, PAGE_H - MARGIN - 51,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate(id="normal", frames=frame))
    heading = style("key-heading", size=14.3, leading=18, spaceAfter=6)
    heading.fontName = "CSP-Bold"
    subhead = style("key-subhead", size=11, leading=14, spaceBefore=8, spaceAfter=6)
    subhead.fontName = "CSP-Bold"
    body = style("key-body", size=9.5, leading=12.5, spaceAfter=4)
    small = style("key-small", size=8.8, leading=11.5, spaceAfter=6)
    story = [
        Paragraph(f"AP CSP | {LESSON_LABEL}: {LESSON_TITLE}", heading),
        Paragraph("Teacher answer key and marking guide", subhead),
        Paragraph(markup(f"{data['totalMarks']} teacher marks. Original AP-style practice; this worksheet does not predict an AP score."), small),
        Paragraph("Award each written-response point independently. Accept equivalent correct wording and valid alternative methods. For Q5, award its one mark only for both correct choices and no others.", small),
        Paragraph("Questions 1-6 | 1 mark each", subhead),
    ]
    for q in data["questions"][:6]:
        block = [
            Paragraph(f"<b>{escape(q['id'])}. Answer: {markup(q['answer'])}</b>", body),
            Paragraph(markup(q["explanation"]), body),
            Spacer(1, 6),
        ]
        story.append(KeepTogether(block))
    story += [Paragraph("Written-response answers | Questions 7-12", subhead)]
    for q in data["questions"][6:]:
        block = [Paragraph(f"<b>{escape(q['id'])}. {q['marks']} marks</b>", body)]
        block.append(Paragraph(f"<b>Answer:</b> {markup(q['answer'])}", body))
        # The worked answer plus point-by-point rubric is complete for marking.
        # Longer teaching explanations remain available in the shared source.
        for item in q.get("rubric", []):
            block.append(Paragraph(f"<b>{item['marks']} mark:</b> {markup(item['criterion'])}", body))
        block.append(Spacer(1, 7))
        story.append(KeepTogether(block))
    doc.build(story, canvasmaker=NumberedCanvas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meta", type=Path)
    parser.add_argument("--source", type=Path, default=ROOT / "lesson-exercises.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output/pdf")
    args = parser.parse_args()
    global LESSON_LABEL, LESSON_TITLE, INSTRUCTIONS
    lesson_id = "L01"
    if args.meta:
        meta = json.loads(args.meta.read_text())
        lesson_id = meta['id']
        LESSON_LABEL = 'Lesson ' + meta['number']
        LESSON_TITLE = meta['shortTitle']
        INSTRUCTIONS = meta['homeworkInstructions']
    data = json.loads(args.source.read_text(encoding="utf-8"))
    assert sum(q["marks"] for q in data["questions"]) == data["totalMarks"]
    register_fonts()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    homework = args.output_dir / f"AP_CSP_{lesson_id}_Homework.pdf"
    key = args.output_dir / f"AP_CSP_{lesson_id}_Answer_Key.pdf"
    spaces = build_student(data, homework)
    build_key(data, key)
    print(json.dumps({"homework": str(homework), "answer_key": str(key),
                      "written_answer_lines": spaces}, indent=2))


if __name__ == "__main__":
    main()
