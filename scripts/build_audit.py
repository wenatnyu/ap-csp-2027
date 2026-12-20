"""Build the public curriculum audit from reviewed evidence, without rerunning checks."""
from pathlib import Path
from html import escape as e
import json
ROOT=Path(__file__).resolve().parents[1]
CSS=(ROOT/'scripts/reference.css').read_text()
def main():
 report=json.loads((ROOT/'audit/findings.json').read_text());coverage=json.loads((ROOT/'audit/coverage.json').read_text())
 assert len(coverage)==35 and len({t['topic'] for t in coverage})==35
 urls={'L01':'AP_CSP_L01_Bits_and_Binary.html'}
 for p in sorted((ROOT/'lessons').glob('L*/meta.json')):
  m=json.loads(p.read_text());urls[m['id']]=m['filename']
 findings=[]
 for f in report['findings']:
  href=f.get('href') or urls[f['lesson']]+(f"#slide-{f['slide']}" if 'slide' in f else '#guide' if f['lesson']=='L20' else '#homework')
  findings.append(f'<article class="finding"><div><span class="badge">{e(f["kind"])}</span><a href="{e(href)}">{e(f["location"])}</a></div><div><p class="before">{e(f["before"])}</p><p>{e(f["after"])}</p></div></article>')
 topic_html=[];current=''
 names={'1':'Creative Development','2':'Data','3':'Algorithms and Programming','4':'Computer Systems and Networks','5':'Impact of Computing'}
 for t in sorted(coverage,key=lambda x:tuple(map(int,x['topic'].split('.')))):
  big=t['topic'].split('.')[0]
  if big!=current:topic_html.append(f'<h3 class="bigidea" id="big-{big}">Big Idea {big} · {names[big]}</h3>');current=big
  links=''.join(f'<a href="{urls[l]}">{l}</a>' for l in t['lessons'])
  page=str(t['cedPage']);first=page.split('–')[0].split('-')[0]
  topic_html.append(f'<details class="topic" id="topic-{t["topic"]}"><summary><span>{t["topic"]} · {e(t["title"])}</span><span>{e(" / ".join(t["lessons"]))}</span></summary><p><strong>讲解与练习　</strong>{e(t["evidence"])}</p><p><strong>教学范围　</strong>{e(t["scope"])}</p><div class="topic-links">{links}<a href="resources/AP_CSP_Course_and_Exam_Description.pdf#page={first}">CED PDF {e(page)}</a></div></details>')
 body=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AP CSP · 八章审校与考纲对应</title><style>{CSS}</style></head><body><header><a href="index.html">AP CSP</a><a href="Innovation_Investigations.html">创新调查</a></header><main>
<section id="coverage"><h1>考纲与课程对照</h1>
<nav aria-label="考纲主题">{''.join(f'<a href="#big-{i}">Big Idea {i}</a>' for i in range(1,6))}<a href="#changes">审校记录</a></nav>
{''.join(topic_html)}</section>
<details id="changes"><summary>审校记录 · {e(report["checked"])}</summary>
<p class="muted"><a href="audit/coverage.json">考纲对应数据</a> · <a href="audit/findings.json">修订数据</a></p>
{''.join(findings)}</details>
<details id="checks"><summary>核验方法</summary><ul>
<li><strong>内容</strong>　完整审读L01–L30的690张Slides、中文备注、30份指南和360道作业的题干、所有选项、解析及评分点。另复核40道复习选择题。第七、八章重点复核Create时间、反馈规则、题源与评分边界。</li>
<li><strong>答案与工具</strong>　重新计算采样、清洗、网络、调度和影响模型数据。第三、四章另做3314次独立模型／解释器核验，以及11段指南完整程序运行。8组既有功能测试均通过。第一章数值越界新增回归检查。</li>
<li><strong>课件显示</strong>　690页逐页检查正文与图解的显示范围，并检查展开答案后的布局。所有本轮新增概念页重新检查。尺寸检查结合代表页面截图，不等同于逐像素人工审图。</li>
<li><strong>打印与同步</strong>　修改前60份普通作业／答案PDF共158页与其生成源逐页文字一致。本次受影响的9课共18份PDF／50页重新生成并逐页检查版面。新增调查记录单另检3页。</li>
<li><strong>结构</strong>　核对30课各23页、0–90分钟连续时段、12题／30教师分。双选答案数量、书面评分合计、6次Create与5次复习时长，以及生成页面的本地链接与片段入口。</li>
</ul><p class="muted">运行自动检查可用 <a href="scripts/verify_course.py">verify_course.py</a>。它检查结构和本地链接，不会自动判定知识正确或证明学生掌握。外链重点核查College Board考试依据与新增10个案例官方来源。本报告不声称对全部外站做了持续可用性监测。</p></details>
<details id="rules"><summary>2027 考试与材料说明</summary><p>2026–27学年仍使用Effective Fall 2023 CED。计划于2027年春公布的新版用于2027–28学年。<a href="https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview">College Board课程变更表</a></p><ul>
<li>考试安排在2027年5月14日 Session 1。MCQ为70题／120分钟，占70%。Create与60分钟书面回答合计30%，书面回答为2题、4个提示。Create截止为4月30日23:59 ET。<a href="https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam">官方考试说明</a></li>
<li>正式Create至少九小时专用课堂。开始正式任务后，教师对正式或练习书面回答的反馈须等三个组件全部Final。换成旧练习程序不能绕过这一边界。<a href="https://apcentral.collegeboard.org/media/pdf/ap-csp-student-task-directions.pdf">学生任务说明</a> · <a href="https://apcentral.collegeboard.org/courses/ap-computer-science-principles/course/faq/about-ap-csp-exam">考试FAQ</a></li>
<li>CED要求至少三次计算创新调查。新增三案例是本课程安排，产品和40分钟时长由本课程选择。提供任务不等于学生已完成，也不是新增AP提交组件。<a href="resources/AP_CSP_Course_and_Exam_Description.pdf#page=165">CED PDF165／印刷158</a></li>
<li>360道普通作业和40道复习题均为原创。CED公开18题是官方样题，2024–2026公开FRQ为实际发布试题。完整官方选择题卷需要教师权限，本站暂未收录。R04四个WR评分行不能代替2026完整Create六个评分行。<a href="Official_Exam_Resources.html">官方题源与评分标准入口</a></li>
</ul></details><footer>审校前的版本 <a href="https://github.com/wenatnyu/ap-csp-2027/commit/{report['baseline']}">{report['baseline'][:7]}</a> · <a href="index.html">返回八章课程目录</a> · <a href="https://github.com/wenatnyu/ap-csp-2027">GitHub</a></footer></main>
<script>
function reveal() {{
 const target=document.getElementById(location.hash.slice(1));
 if(target?.tagName==='DETAILS') target.open=true;
}}
window.addEventListener('hashchange',reveal);
reveal();
</script></body></html>'''
 (ROOT/'Course_Audit.html').write_text(body)
 print('Built Course_Audit.html · 35 topic evidence entries')
if __name__=='__main__':main()
