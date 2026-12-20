"""Audit generated local links and curriculum source structure (read-only)."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json,re
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.ids=[];self.links=[];self.attrs=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.attrs.append(a)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='a' and 'href' in a:self.links.append(a['href'])
  if tag in ('img','script') and 'src' in a:self.links.append(a['src'])
def main():
 errors=[];all_links=[];sources=[('L01',ROOT/'scripts/slides.json',ROOT/'lesson-exercises.json',ROOT/'AP_CSP_L01_Bits_and_Binary.html')]
 for folder in sorted((ROOT/'lessons').glob('L*')):
  m=json.loads((folder/'meta.json').read_text());sources.append((m['id'],folder/'slides.json',folder/'exercises.json',ROOT/m['filename']))
 practice=json.loads((ROOT/'scripts/snakify.json').read_text())
 assert set(practice).issubset({s[0] for s in sources})
 for ident,sp,qp,target in sources:
  slides=json.loads(sp.read_text());ex=json.loads(qp.read_text());qs=ex['questions']
  assert len(slides)==23 and len(qs)==12,(ident,'counts')
  assert len({q['id'] for q in qs})==12 and sum(q['marks'] for q in qs)==ex['totalMarks']==30,(ident,'marks')
  end=0
  for i,s in enumerate(slides):
   m=re.fullmatch(r'(\d+)[–-](\d+) min',s['time']);assert m,(ident,i,s['time'])
   a,b=map(int,m.groups());assert a==end and b>a,(ident,i,'time');end=b
   for href in Page(s['html']).links:all_links.append((target,href))
  assert end==90,(ident,end)
  for item in practice.get(ident,[]):
   assert item['slides'] and set(item['slides'])<=set(range(1,len(slides)+1)),(ident,item)
   assert item['questions'] and set(item['questions'])<={q['id'] for q in qs},(ident,item)
   assert item['chapterUrl'].startswith('https://snakify.org/en/lessons/')
   assert item['url'].startswith(item['chapterUrl']+'problems/'),(ident,item)
  for q in qs:
   assert q.get('answer') and q.get('explanation'),(ident,q['id'])
   if q['type'] in ('mcq','multi'):
    labels=[o['label'] for o in q['options']]
    a=q['answer'] if isinstance(q['answer'],list) else re.findall(r'\b[A-D]\b',q['answer'])
    assert len(labels)==4 and len(set(labels))==4 and all(x in labels for x in a),(ident,q['id'],'labels')
    assert len(a)==(2 if q['type']=='multi' else 1) and len(a)==len(set(a)),(ident,q['id'],'answer count')
   else:assert sum(r['marks'] for r in q['rubric'])==q['marks'],(ident,q['id'],'rubric')
 pages={p:Page(p.read_text()) for p in ROOT.glob('*.html')}
 home=pages[ROOT/'index.html']
 for n in range(1,9):
  assert f'Chapter_{n}.html' in home.links,('chapter link',n)
 for ident,_,_,target in sources:
  assert target.name in home.links and target.name+'#homework' in home.links,('directory',ident)
  assert 'lesson-menu' in pages[target].ids and 'print-menu' in pages[target].ids,('lesson controls',ident)
 for link in ['Official_Exam_Resources.html','Snakify_Practice.html','Course_Audit.html#coverage']:
  assert link in home.links,('resource missing',link)
 for path,page in pages.items():
  if len(page.ids)!=len(set(page.ids)):errors.append(f'{path.name}: duplicate DOM ids')
  all_links += [(path,x) for x in page.links]
 checked=0;external=set()
 for base,href in all_links:
  u=urlsplit(href)
  if u.scheme or u.netloc:
   if u.scheme in ('https','http'):external.add(href)
   continue
  if not u.path and not u.fragment:continue
  target=(base.parent/unquote(u.path)).resolve() if u.path else base
  if not target.exists():errors.append(f'{base.name}: missing {href}');continue
  checked+=1
  if u.fragment and target.suffix=='.html':
   page=pages.get(target) or Page(target.read_text());frag=unquote(u.fragment)
   aliases=set(page.ids)
   aliases.update(a.get('data-tab','') for a in page.attrs)
   aliases.update(a.get('data-workspace','') for a in page.attrs)
   aliases.update(x.removeprefix('workspace-') for x in page.ids if x.startswith('workspace-'))
   if target.name.startswith('AP_CSP_L'):
    aliases.update(['guide','homework','slides']+[f'slide-{n}' for n in range(1,24)])
    aliases.update(f'homework-Q{n}' for n in range(1,13))
   if target.name=='Chapter_7_Create_Workspace.html':aliases.update(f'C0{n}' for n in range(1,7))
   if target.name=='Chapter_8_Quiz.html':aliases.update(['diagnostic','algorithms','mixed'])
   # These hash routes are declared by the corresponding lab UI; they are not DOM ids.
   if target.name=='Chapter_2_Data_Lab.html':aliases.update(['sampling','compression','data'])
   if target.name=='Chapter_3_Programming_Lab.html':
    aliases.update(p['id'] for p in json.loads((ROOT/'scripts/programming-presets.json').read_text()))
   if target.name=='Chapter_4_Algorithms_Lab.html':aliases.update(['lists','traversal','procedures','project'])
   if frag not in aliases:errors.append(f'{base.name}: unresolved fragment {href}')
 for folder,number in [('create',6),('review',5)]:
  d=json.loads((ROOT/folder/'sessions.json').read_text());assert len(d['sessions'])==number
  for s in d['sessions']:
   direct='Chapter_7_Create_Workspace.html#'+s['id'] if folder=='create' else 'Chapter_8_'+s['id']+'.html'
   assert direct in home.links,('directory',direct)
   end=0
   for b in s['blocks']:assert b['start']==end and b['end']>end;end=b['end']
   assert end==90
 bank=json.loads((ROOT/'review/questions.json').read_text());assert len(bank['questions'])==40
 flat=[q for s in bank['sets'] for q in s['questionIds']];assert len(flat)==len(set(flat))==40
 print(json.dumps({'lessons':len(sources),'slides':len(sources)*23,'homeworkQuestions':len(sources)*12,'reviewQuestions':40,'htmlFiles':len(pages),'localLinksChecked':checked,'uniqueExternalLinks':len(external),'errors':errors},ensure_ascii=False,indent=2))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
