const slides = __SLIDES__;
const exercises = __EXERCISES__;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $ = s => document.querySelector(s);
let index = 0, currentView = 'slides', notesVisible = false, bitValue = 0;
const reveals = new Map();
const lessonId = '__LESSON_ID__';
const practice = __PRACTICE__;
const deck = $('#deck'), slide = $('#slide');
function presenting() {
  return document.fullscreenElement === deck || deck.hasAttribute('data-window-mode');
}
function fit() {
  if (currentView !== 'slides') return;
  const project = presenting();
  const frame = $('.viewport');
  for (const figure of slide.querySelectorAll('figure.visual')) {
    figure.classList.toggle('wide',figure.scrollWidth>figure.clientWidth+2);
  }
  const scale = project && innerWidth > 720 ? Math.min(1,(frame.clientHeight-10)/slide.offsetHeight) : 1;
  slide.style.setProperty('--fit', Math.max(.1,scale));
  const action = project ? 'Exit full screen' : 'Full screen';
  $('#fullscreen').title = action+' (F)';
  $('#fullscreen').setAttribute('aria-label', action);
  $('#fullscreen').setAttribute('aria-pressed',String(project));
}
function practiceLinks(field, id) {
  return practice.filter(row => row[field].includes(id)).map(row => {
    const title = esc('Snakify '+row.chapter+' · '+row.chapterTitle);
    const chapter = '<a href="'+esc(row.chapterUrl)+'" target="_blank" rel="noopener" title="'+title+'" aria-label="'+title+'">Snakify '+row.chapter+'</a>';
    const problem = '<a href="'+esc(row.url)+'" target="_blank" rel="noopener" title="'+esc(row.why)+'">'+esc(row.problem)+' ↗</a>';
    return '<aside class="snakify">'+chapter+problem+'</aside>';
  }).join('');
}
function saveReveals() {
  reveals.set(index, Array.from(slide.querySelectorAll('details'), d=>d.open));
}
function renderSlide() {
  const s = slides[index];
  slide.className = index===0 ? 'slide opening' : 'slide';
  const title = s.kind==='opening' ? '' : '<h2>'+esc(s.title)+'</h2>';
  slide.innerHTML = title+s.html+practiceLinks('slides',index+1);
  $('#counter').textContent = (index+1)+' / '+slides.length;
  $('#jump').value = index;
  $('#previous').disabled = index===0;
  $('#next').disabled = index===slides.length-1;
  $('#note-tag').textContent = [s.tag,s.time,s.code].join(' · ');
  $('#note-text').textContent = s.note;
  slide.querySelectorAll('details').forEach((d,i)=>d.open=reveals.get(index)?.[i]||false);
  slide.querySelectorAll('pre.code').forEach(block=>{
    if(block.children.length) return;
    block.innerHTML=esc(block.textContent).replace(/\b(FOR EACH|IF|ELSE|REPEAT|TIMES|UNTIL|IN|RETURN|PROCEDURE|MOD|AND|OR|NOT|DISPLAY|INPUT|APPEND|INSERT|REMOVE|LENGTH|RANDOM)\b/g,'<strong>$1</strong>');
  });
  slide.querySelectorAll('figure svg').forEach(svg=>{
    const {width,height}=svg.viewBox.baseVal;
    if (!width) return;
    const fonts=Array.from(svg.querySelectorAll('text[font-size]'),t=>parseFloat(t.getAttribute('font-size'))).filter(n=>n>0);
    const minFont=fonts.length ? Math.min(...fonts) : 22;
    svg.style.setProperty('--diagram-min',Math.ceil(width*14/minFont)+'px');
    if(width<=500 || height/width>.55) svg.closest('figure').classList.add('compact');
  });
  if ($('#bits')) renderBits();
  if (typeof mountSlideDemo==='function') mountSlideDemo(lessonId,index+1,slide);
  fit();
}
function go(n) {
  saveReveals();
  index=Math.max(0,Math.min(slides.length-1,n));
  renderSlide();
  history.replaceState(null,'','#slide-'+(index+1));
  if(presenting()) deck.scrollTop=0;
  else window.scrollTo(0,0);
}
function setView(name, target) {
  if(name!=='slides' && presenting()) toggleFullscreen();
  currentView=name;
  $('#reading-toggle').hidden = name!=='slides';
  for (const key of ['slides','homework','guide']) {
    $('#'+key+'-view').hidden = name!==key;
    $('[data-view="'+key+'"]').setAttribute('aria-pressed',String(name===key));
  }
  const hash = target ? target.id : name==='slides' ? 'slide-'+(index+1) : name;
  history.replaceState(null,'','#'+hash);
  window.scrollTo(0,0);
  if(name==='slides') fit();
  if(target) {
    target.focus({preventScroll:true});
    target.scrollIntoView({block:'start'});
  }
}
function route() {
  const hash=location.hash.slice(1);
  if(hash==='guide') return setView('guide');
  if(/^homework(-Q\d+)?$/.test(hash)) return setView('homework',document.getElementById(hash));
  const match=hash.match(/^slide-(\d+)$/);
  if(match) go(Number(match[1])-1);
  setView('slides');
}
function renderBits() {
  const weights=[128,64,32,16,8,4,2,1];
  $('#bits').innerHTML=weights.map(w=>`<div><label>${w}</label><button data-weight="${w}" aria-label="Toggle bit with value ${w}" aria-pressed="${Boolean(bitValue&w)}">${bitValue&w ? 1 : 0}</button></div>`).join('');
  $('#bits').querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
    bitValue ^= Number(b.dataset.weight); renderBits();
  }));
  $('#bit-value').textContent=`${bitValue.toString(2).padStart(8,'0')}₂ = ${bitValue}₁₀`;
  const active=weights.filter(w=>bitValue&w);
  $('#bit-sum').textContent=active.length>1 ? `${active.join(' + ')} = ${bitValue}` : '';
  $('#bit-message').textContent='8 unsigned bits · 0–255';
  $('#reset-bits').onclick=()=>{bitValue=0;renderBits();};
  $('#increment-bits').onclick=()=>{
    if(bitValue===255) $('#bit-message').textContent='Overflow! 256 needs 9 bits. The display stays at 255.';
    else {bitValue++;renderBits();}
  };
}
function formatValue(a) {
  if(Array.isArray(a)) return a.join(' and ');
  if(typeof a === 'object' && a !== null) return Object.entries(a).map(([k,v])=>`${k}: ${v}`).join('\n');
  return a;
}
// Keep the text and indentation of multi-line pseudocode in the prompt.
function homeworkText(text) {
  if (typeof text!=='string') return esc(text);
  const lines=text.split('\n');
  const statement=/^\s*(?:[{}]$|[a-zA-Z_]\w*(?:\[\d+\])?\s*←\s|(?:IF|DISPLAY|APPEND|INSERT|REMOVE)\s*\(|REPEAT (?:UNTIL|\d+ TIMES)|ELSE$|FOR EACH |PROCEDURE |RETURN\()/;
  return lines.map(line=>lines.length>1 && statement.test(line)
    ? '<code>'+esc(line)+'</code>' : esc(line)).join('\n');
}
function homeworkOptions(options) {
  if (!options) return '';
  const length=Math.max(...options.map(o=>o.text.length));
  const size=length<=5 ? 'tiny' : length<=11 ? 'short' : length<=27 ? 'medium' : 'long';
  return '<div class="hw-options '+size+'">'+options.map(o=>
    '<div><b>'+esc(o.label)+'.</b><span>'+esc(o.text)+'</span></div>').join('')+'</div>';
}
function renderHomework() {
  $('#questions').innerHTML=exercises.questions.map(q=>{
    const text=homeworkText(q.prompt);
    const prompt=q.type==='multi' ? text.replace(/ Select exactly TWO(?: answers)?\./,'<span class="print-only">$&</span>') : text;
    const rubric=q.rubric ? '<ul>'+q.rubric.map(x=>
      '<li>'+esc(typeof x==='string' ? x : x.marks+' mark: '+x.criterion)+'</li>').join('')+'</ul>' : '';
    const space=q.type==='written'
      ? '<div class="response-line"></div>'.repeat(q.lines || 6)
      : '<span class="sub">Answer: __________</span>';
    return `<article class="question" id="homework-${q.id}" tabindex="-1" data-id="${q.id}">
      <div class="qhead"><b>${q.id}</b>${q.type==='multi' ? '<strong>Select TWO</strong>' : ''}<span>${q.marks} ${q.marks===1?'mark':'marks'}</span></div>
      <p>${prompt}</p>
      ${homeworkOptions(q.options)}
      <div class="working">${space}</div>
      <details>
        <summary aria-label="Answer for ${q.id}">Answer</summary>
        <div class="hw-answer"><b>${homeworkText(formatValue(q.answer))}</b><p>${esc(formatValue(q.explanation))}</p>${rubric}</div>
      </details>
      ${practiceLinks('questions',q.id)}
    </article>`;
  }).join('');
}
function toggleNotes() {
  if(presenting()) return;
  notesVisible=!notesVisible;
  $('#notes').hidden=!notesVisible;
  $('#notes-toggle').setAttribute('aria-pressed',String(notesVisible));
  if(notesVisible) $('#notes').scrollIntoView({block:'nearest'});
}
async function toggleFullscreen() {
  if (document.fullscreenElement===deck) await document.exitFullscreen();
  else if (deck.hasAttribute('data-window-mode')) deck.removeAttribute('data-window-mode');
  else {
    try { await deck.requestFullscreen(); }
    catch { deck.setAttribute('data-window-mode',''); }
  }
  fit();
}
$('#lesson-picker').onchange=e=>{location.href=e.target.value;};
$('#jump').innerHTML=slides.map((s,i)=>'<option value="'+i+'">'+String(i+1).padStart(2,'0')+' · '+esc(s.title)+'</option>').join('');
$('#jump').onchange=e=>{go(Number(e.target.value));e.target.blur();};
$('#previous').onclick=()=>go(index-1);
$('#next').onclick=()=>go(index+1);
$('#notes-toggle').onclick=toggleNotes;
$('#reading-toggle').onclick=()=>{
  const state=document.body.classList.toggle('reading');
  $('#reading-toggle').setAttribute('aria-pressed',String(state));
  fit();
};
$('#fullscreen').onclick=toggleFullscreen;
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));
// Leave the lesson visible when a user dismisses a disclosure.
function closeMenu(menu, returnFocus) {
  menu.open=false;
  if(returnFocus) menu.querySelector('summary').focus({preventScroll:true});
}
document.addEventListener('click',e=>{
  for(const menu of document.querySelectorAll('.menu[open]')) {
    if(!menu.contains(e.target)) closeMenu(menu,false);
    else if(e.target.closest('a,button')) closeMenu(menu,true);
  }
});
document.addEventListener('focusin',e=>{
  for(const menu of document.querySelectorAll('.menu[open]')) {
    if(!menu.contains(e.target)) closeMenu(menu,false);
  }
});
window.addEventListener('hashchange',route);
window.addEventListener('resize',fit);
document.addEventListener('fullscreenchange',fit);
new ResizeObserver(fit).observe(slide);
slide.addEventListener('toggle',fit,true);
document.addEventListener('keydown',e=>{
  const key=e.key.toLowerCase();
  const menu=$('.menu[open]');
  if(menu) {
    if(key==='escape') closeMenu(menu,true);
    return;
  }
  if(currentView!=='slides'||e.ctrlKey||e.metaKey||e.altKey)return;
  if(key==='escape' && deck.hasAttribute('data-window-mode')) return toggleFullscreen();
  if(e.target.closest('input,select,textarea,[contenteditable]'))return;
  if(key==='n' && !e.repeat) {e.preventDefault();toggleNotes();return;}
  if(key==='f' && !e.repeat) {e.preventDefault();toggleFullscreen();return;}
  if(key===' ' && e.target.closest('button,summary,a'))return;
  if(e.target.closest('figure.wide') && ['arrowleft','arrowright'].includes(key))return;
  if(['arrowright','pagedown',' '].includes(key)){e.preventDefault();go(index+1);}
  if(['arrowleft','pageup'].includes(key)){e.preventDefault();go(index-1);}
});
$('#questions').addEventListener('toggle',()=>{
  $('#all-answers').textContent=$('#questions details:not([open])')?'Show answers':'Hide answers';
},true);
$('#all-answers').onclick=()=>{
  const ds=[...$('#questions').querySelectorAll('details')];
  const show=!ds.every(d=>d.open);ds.forEach(d=>d.open=show);
  $('#all-answers').textContent=show?'Hide answers':'Show answers';
};
let printRestore=[];
function printSheet(withAnswers) {
  const ds=[...$('#questions').querySelectorAll('details')];
  printRestore=ds.map(d=>d.open);
  document.body.classList.toggle('print-answers',withAnswers);
  if(withAnswers)ds.forEach(d=>d.open=true);
  window.print();
}
window.addEventListener('afterprint',()=>{
  document.body.classList.remove('print-answers');
  $('#questions').querySelectorAll('details').forEach((d,i)=>{if(i<printRestore.length)d.open=printRestore[i];});
  printRestore=[];
});
$('#print-student').onclick=()=>printSheet(false);
$('#print-key').onclick=()=>printSheet(true);
renderHomework();
renderSlide();
route();
