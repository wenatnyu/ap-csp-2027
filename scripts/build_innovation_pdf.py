#!/usr/bin/env python3
"""Build one writable student record page for each innovation investigation."""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from build_homework_pdf import register_fonts, para, PAGE_W, PAGE_H, CONTENT_W

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf/AP_CSP_Innovation_Investigations.pdf'
WEB = 'https://wenatnyu.github.io/ap-csp-2027/Innovation_Investigations.html'
M = 42
SCENARIOS = {
    'I01': 'Fictional proposal: use OpenStreetMap for a neighborhood information map.',
    'I02': 'Fictional proposal: use eBird evidence in a school conservation display.',
    'I03': 'Fictional proposal: translate short museum visitor notices with Google Translate.',
}
PROMPTS = {
    'I01': [
        ('1. Purpose and data flow', 'Fields + input → processing → output; distinguish documented and proposed steps.', 83),
        ('2. Data use and quality', 'Geographic fields, metadata, a possible quality issue and a relevant check.', 70),
        ('3. Stored information and protection', 'Data + access/retention fact; privacy or security concern; precaution + limit.', 83),
        ('4. Beneficial and harmful effects', 'One benefit and one harm; stakeholder + mechanism; evidence or prediction?', 83),
        ('5. Recommendation and uncertainty', 'A bounded use or revision; reuse condition; open question + further evidence.', 73),
    ],
    'I02': [
        ('1. Scientific purpose and data flow', 'Research question; checklist input → documented processing → output.', 83),
        ('2. Quality and evidence', 'Evaluate the flagged-record claim; further evidence; remaining data limitation.', 70),
        ('3. Storage, access and publication', 'Compare information types; documented access distinction; concern + protection.', 83),
        ('4. Beneficial and harmful effects', 'Research/conservation benefit and publication harm; stakeholder + mechanism.', 83),
        ('5. Recommendation and uncertainty', 'What to show/omit; check + use condition; unresolved question + evidence.', 73),
    ],
    'I03': [
        ('1. Purpose and data flow', 'Text + languages → processing → output; unnecessary information to omit.', 83),
        ('2. Context and quality', 'Two contexts: predictions + observations (or untested); what the check establishes.', 70),
        ('3. History and protection', 'Android sync conditions; storage/security statement; control + remaining concern.', 83),
        ('4. Beneficial and harmful effects', 'Visitor benefit and misleading-translation harm; stakeholder + mechanism.', 83),
        ('5. Recommendation and uncertainty', 'Review workflow + data choice; vendor claim vs observation; further evidence.', 73),
    ],
}


def response_box(c, y, title, hint, height):
    bottom = y - height
    c.setLineWidth(.45)
    c.setStrokeColor(colors.HexColor('#9ba4aa'))
    c.rect(M, bottom, CONTENT_W, height, stroke=1, fill=0)
    text_y = para(c, title, M+9, y-7, CONTENT_W-18, size=10.2, leading=13, bold=True)
    text_y = para(c, hint, M+9, text_y-2, CONTENT_W-18, size=8.8, leading=11.4)
    c.setStrokeColor(colors.HexColor('#d4d9dd'))
    c.setLineWidth(.3)
    line_y = text_y - 18
    while line_y > bottom + 9:
        c.line(M+9, line_y, PAGE_W-M-9, line_y)
        line_y -= 18
    assert text_y > bottom+20, (title, text_y, bottom)
    return bottom - 7


def source_log(c, y, case):
    y = para(c, 'Source log | Use S1-S' + str(len(case['sources'])) + ' from the full task; titles below are clickable.', M, y,
             size=9.3, leading=12, bold=True)-5
    widths = [188, CONTENT_W-263, 75]
    rows = [['Source', 'Section / claim supported', 'Read date']]
    rows += [[f'S{i}. ' + s['title'].split(' — ')[-1], '', ''] for i,s in enumerate(case['sources'],1)]
    for i, row in enumerate(rows):
        h = 20 if i==0 else 26
        x = M
        for j, (value, w) in enumerate(zip(row,widths)):
            c.setStrokeColor(colors.HexColor('#9ba4aa')); c.setLineWidth(.4)
            c.rect(x,y-h,w,h,stroke=1,fill=0)
            if value:
                end=para(c,value,x+6,y-5,w-12,size=8.5,leading=10.5,bold=i==0)
                assert end>=y-h+2,(value,end,y-h)
            if i and j==0:
                c.linkURL(case['sources'][i-1]['url'],(x,y-h,x+w,y),relative=0,thickness=0)
            x+=w
        y-=h
    return y


def build():
    register_fonts()
    data=json.loads((ROOT/'audit/innovation-investigations.json').read_text())
    OUT.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(OUT),pagesize=(PAGE_W,PAGE_H),pageCompression=1)
    c.setTitle('AP CSP | Computing Innovation Investigation Records')
    c.setAuthor('Original AP CSP classroom materials')
    for number,case in enumerate(data['cases'],1):
        y=para(c,'AP CSP | Computing Innovation Investigation',M,PAGE_H-M,size=13.5,leading=18,bold=True)-4
        y=para(c,case['id']+' | '+case['title'],M,y,size=15.2,leading=19,bold=True)-5
        y=para(c,f"{case['placement']} | 40 extra minutes | Separate from the 41 lessons and Create's nine hours",M,y,size=9.2,leading=12)-7
        y=para(c,'Name: __________________________  Class: __________  Date: ______________',M,y,size=9.8,leading=13)-5
        y=para(c,SCENARIOS[case['id']],M,y,size=9.6,leading=12.5)-5
        c.setFillColor(colors.HexColor('#225a83')); c.setFont('CSP-Bold',9.5)
        c.drawString(M,y-10,'Open the complete five tasks and primary sources online')
        c.linkURL(WEB+'#'+case['id'],(M,y-14,PAGE_W-M,y),relative=0,thickness=0)
        c.setFillColor(colors.black)
        y-=20
        y=para(c,'Read the full tasks before writing. Use your own words, label untested claims, and attach extra notes if needed. Public documents suffice; do not submit personal data.',M,y,size=9,leading=11.7)-9
        for title,hint,height in PROMPTS[case['id']]:
            y=response_box(c,y,title,hint,height)
        y=source_log(c,y-1,case)
        assert y>48,(case['id'],y)
        c.setStrokeColor(colors.HexColor('#aaaaaa'));c.setLineWidth(.4)
        c.line(M,36,PAGE_W-M,36)
        c.setFillColor(colors.black);c.setFont('CSP',7.8)
        c.drawString(M,24,'Original course investigation record | Not an additional AP submission component')
        c.drawRightString(PAGE_W-M,24,f'{number} / {len(data["cases"])}')
        c.showPage()
        print(case['id'],'content bottom',round(y,1))
    c.save();print(OUT)


if __name__=='__main__':
    build()
