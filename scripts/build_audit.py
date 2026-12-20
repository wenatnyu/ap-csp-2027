"""Build the public curriculum audit from reviewed evidence, without rerunning checks."""
from pathlib import Path
from html import escape as e
import json
ROOT=Path(__file__).resolve().parents[1]
CSS='''
:root{--ink:#193148;--blue:#225a83;--muted:#5e7180;--line:#ccd6de;--paper:#f5f6f3;--gold:#d3ad62}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.75 Arial,"PingFang SC",sans-serif}a{color:var(--blue);text-underline-offset:4px}a:focus-visible,summary:focus-visible{outline:3px solid #b98420;outline-offset:4px}header,main{max-width:1120px;margin:auto;padding:24px 28px}header{display:flex;gap:20px;justify-content:space-between;font-size:14px}header a{text-decoration:none;font-weight:700}.hero{background:var(--ink);color:white;border-top:5px solid var(--gold);padding:42px 46px}.eyebrow{font-size:12px;letter-spacing:.15em;font-weight:bold;color:var(--gold)}h1{font-size:40px;line-height:1.25;margin:14px 0 18px}h2{font-size:25px;line-height:1.4;margin:0 0 18px}h3{font-size:19px;line-height:1.45}.hero p{color:#dbe5ec;max-width:790px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin:25px 0}.metrics div{padding:22px;background:white}.metrics strong{display:block;font-size:30px;line-height:1.3}.metrics span{font-size:13px;color:var(--muted)}nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin:24px 0}.panel{background:white;border:1px solid var(--line);padding:32px;margin:25px 0}.lede{font-size:18px}.muted{color:var(--muted);font-size:14px}.finding{display:grid;grid-template-columns:200px 1fr;gap:28px;padding:23px 0;border-top:1px solid var(--line)}.finding p{margin:0 0 9px}.badge{display:block;font-size:12px;color:#826122;margin-bottom:6px}.before{color:var(--muted)}.topic{border-top:1px solid var(--line);padding:17px 0}.topic summary{cursor:pointer;display:flex;justify-content:space-between;gap:20px;font-weight:700}.topic summary span:last-child{font-weight:normal;font-size:13px;color:var(--muted);overflow-wrap:anywhere}.topic summary span:last-child:after{content:" ＋"}.topic[open] summary span:last-child:after{content:" −"}.topic p{margin:10px 0}.topic-links{display:flex;gap:14px;flex-wrap:wrap;font-size:14px}.bigidea{font-size:20px;margin:28px 0 8px;color:var(--blue)}ul{padding-left:22px}li{margin:9px 0}footer{font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding:22px 0 40px}code{font-family:monospace} @media(max-width:650px){header,main{padding:18px 16px}header{font-size:12px}.hero{padding:28px 24px}h1{font-size:31px}.metrics{grid-template-columns:repeat(2,1fr)}.metrics div{padding:17px}.metrics strong{font-size:27px}.panel{padding:24px 20px}.finding{grid-template-columns:1fr;gap:8px}.topic summary{display:block}.topic summary span:last-child{display:block}.lede{font-size:16px}}@media print{body{background:white}header,nav{display:none}.hero{background:white;color:black;padding:0;border:0}.hero p,.eyebrow{color:black}.panel{border:0;padding:0}.finding,.topic{break-inside:avoid}details>summary{display:block}details>*{display:block!important}h1{font-size:26px}}
'''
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
 body=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AP CSP · 八章审校与考纲对应</title><style>{CSS}</style></head><body><header><a href="index.html">AP CSP / COURSEBOOK</a><span>2026–27 · 核查日期 {e(report['checked'])}</span></header><main>
<section class="hero"><div class="eyebrow">COURSE REVIEW · EVIDENCE &amp; REVISIONS</div><h1>八章审校与考纲对应</h1><p>这份报告把考试大纲中的每个主题对应到课件、练习或活动。备课时可以按主题找到相关课程，也可以查看这次改过的题目、评分标准和实验工具。</p></section>
<div class="metrics"><div><strong>35</strong><span>官方主题可查到对应课程</span></div><div><strong>690</strong><span>页普通课课件已审阅</span></div><div><strong>400</strong><span>360道作业＋40道复习题</span></div><div><strong>3</strong><span>次新增计算创新调查</span></div></div>
<nav aria-label="审校导航"><a href="#changes">具体修订</a><a href="#coverage">35项对应</a><a href="#checks">核验方法</a><a href="#rules">2027考试依据</a><a href="Innovation_Investigations.html">调查活动与记录单 →</a></nav>
<section class="panel"><h2>如何使用这份报告</h2><p class="lede">展开一个主题，找到对应的课次和题号。点击课次打开讲义，点击 CED 页码查看 College Board 原文。</p><p>这份对照表按主题整理。各条具体知识点的教学深度有所不同，部分示例放在中文教师备注中。学生是否掌握，需要结合实际作答判断。</p><p>原计划仍为30节普通课、6次Create工作课、5次复习课，共41次／61.5课堂小时。新增三次调查各40分钟，建议在L08、L26、L30后课外另排。额外120分钟不包含在原普通作业的35–45分钟估计中，也不抵扣正式Create九小时。Create课前准备仍另排。</p></section>
<section class="panel" id="changes"><h2>具体修订</h2><p class="muted">链接直接进入相关课页、作业或活动。内容修订同步到网页与受影响的打印卷。</p>{''.join(findings)}</section>
<section class="panel" id="coverage"><h2>35 个官方主题的讲解与练习</h2><p class="muted">S代表Slide，Q代表本课作业题。CED页码按含封面的PDF计数。课程章序是自定教学顺序。点击条目展开证据与范围。</p><nav aria-label="主题跳转">{''.join(f'<a href="#big-{i}">Big Idea {i}</a>' for i in range(1,6))}</nav>{''.join(topic_html)}<p class="muted"><a href="audit/coverage.json">下载对应数据 JSON</a> · <a href="audit/findings.json">修订记录 JSON</a></p></section>
<section class="panel" id="checks"><h2>核验了什么</h2><ul>
<li><strong>内容</strong>　完整审读L01–L30的690张Slides、中文备注、30份指南和360道作业的题干、所有选项、解析及评分点。另复核40道复习选择题。第七、八章重点复核Create时间、反馈规则、题源与评分边界。</li>
<li><strong>答案与工具</strong>　重新计算采样、清洗、网络、调度和影响模型数据。第三、四章另做3314次独立模型／解释器核验，以及11段指南完整程序运行。8组既有功能测试均通过。第一章数值越界新增回归检查。</li>
<li><strong>课件显示</strong>　690页逐页检查正文与图解的显示范围，并检查展开答案后的布局。所有本轮新增概念页重新检查。尺寸检查结合代表页面截图，不等同于逐像素人工审图。</li>
<li><strong>打印与同步</strong>　修改前60份普通作业／答案PDF共158页与其生成源逐页文字一致。本次受影响的9课共18份PDF／50页重新生成并逐页检查版面。新增调查记录单另检3页。</li>
<li><strong>结构</strong>　核对30课各23页、0–90分钟连续时段、12题／30教师分。双选答案数量、书面评分合计、6次Create与5次复习时长，以及生成页面的本地链接与片段入口。</li>
</ul><p class="muted">运行自动检查可用 <a href="scripts/verify_course.py">verify_course.py</a>。它检查结构和本地链接，不会自动判定知识正确或证明学生掌握。外链重点核查College Board考试依据与新增10个案例官方来源。本报告不声称对全部外站做了持续可用性监测。</p></section>
<section class="panel" id="rules"><h2>2027考试与材料边界</h2><p>2026–27学年仍使用Effective Fall 2023 CED。计划于2027年春公布的新版用于2027–28学年。<a href="https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview">College Board课程变更表</a></p><ul>
<li>考试安排在2027年5月14日 Session 1。MCQ为70题／120分钟，占70%。Create与60分钟书面回答合计30%，书面回答为2题、4个提示。Create截止为4月30日23:59 ET。<a href="https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam">官方考试说明</a></li>
<li>正式Create至少九小时专用课堂。开始正式任务后，教师对正式或练习书面回答的反馈须等三个组件全部Final。换成旧练习程序不能绕过这一边界。<a href="https://apcentral.collegeboard.org/media/pdf/ap-csp-student-task-directions.pdf">学生任务说明</a> · <a href="https://apcentral.collegeboard.org/courses/ap-computer-science-principles/course/faq/about-ap-csp-exam">考试FAQ</a></li>
<li>CED要求至少三次计算创新调查。新增三案例是本课程安排，产品和40分钟时长由本课程选择。提供任务不等于学生已完成，也不是新增AP提交组件。<a href="resources/AP_CSP_Course_and_Exam_Description.pdf#page=165">CED PDF165／印刷158</a></li>
<li>360道普通作业和40道复习题均为原创。CED公开18题是官方样题，2024–2026公开FRQ为实际发布试题。完整官方选择题卷需要教师权限，本站暂未收录。R04四个WR评分行不能代替2026完整Create六个评分行。<a href="Official_Exam_Resources.html">官方题源与评分标准入口</a></li>
</ul></section><footer>审校前的版本 <a href="https://github.com/wenatnyu/ap-csp-2027/commit/{report['baseline']}">{report['baseline'][:7]}</a> · <a href="index.html">返回八章课程目录</a> · <a href="https://github.com/wenatnyu/ap-csp-2027">GitHub</a></footer></main></body></html>'''
 (ROOT/'Course_Audit.html').write_text(body)
 print('Built Course_Audit.html · 35 topic evidence entries')
if __name__=='__main__':main()
