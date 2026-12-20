// Small, self-contained overlays on the lesson's original SVGs. Each fresh
// slide starts with the worked example or prediction prompt in the lesson.
function mountSlideDemo(lessonId, slideNumber, slideElement) {
  const setup = {
    'L05:6': sampling,
    'L18:7': accumulator,
    'L20:8': binarySearch,
    'L25:6': network
  }[lessonId + ':' + slideNumber];
  if (!setup) return;
  const figure = slideElement.querySelector('figure.visual');
  const svg = figure?.querySelector('svg');
  if (!svg || svg.hasAttribute('data-demo')) return;
  svg.dataset.demo = lessonId;
  const controls = document.createElement('div');
  controls.className = 'demo-actions';
  controls.setAttribute('role', 'group');
  figure.after(controls);
  const blue = '#344ec1', teal = '#007466', warm = '#a04814';
  setup();

  function button(label, action) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = label;
    btn.addEventListener('click', action);
    controls.append(btn);
    return btn;
  }

  function status() {
    const output = document.createElement('output');
    output.setAttribute('aria-live', 'polite');
    output.setAttribute('aria-atomic', 'true');
    controls.append(output);
    return output;
  }

  function paint(node, attrs) {
    node.setAttribute('data-demo-active', '');
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  }

  function trace(name, labels, render) {
    controls.setAttribute('aria-label', name);
    let step = 0;
    const back = button('Back', () => draw(step - 1));
    const next = button(labels[0], () => draw(step + 1));
    const reset = button('Reset', () => draw(0));
    const report = status();
    function draw(n) {
      step = n;
      back.disabled = reset.disabled = !step;
      next.disabled = step === labels.length;
      next.textContent = labels[step] || 'Done';
      report.textContent = render(step);
    }
    draw(0);
  }

  function sampling() {
    controls.setAttribute('aria-label', 'Sampling interval');
    controls.append('Interval');
    const normal = button('1 s', () => select(false));
    const dense = button('0.5 s', () => select(true));
    const report = status();
    const baseLabel = svg.getAttribute('aria-label');
    const wave = svg.querySelector('path[fill="none"]');
    const brackets = [...svg.querySelectorAll('path[fill="none"], text')]
      .filter(el => el !== wave && (el.tagName === 'path' || el.textContent.includes('interval')));
    const dots = [...svg.querySelectorAll('circle')];
    const extra = document.createElementNS(svg.namespaceURI, 'g');
    svg.append(extra);
    function mark(tag, attrs) {
      const node = document.createElementNS(svg.namespaceURI, tag);
      extra.append(node);
      return paint(node, attrs);
    }
    function sample(x, y) {
      mark('path', {d:'M' + x + ' 187V' + y, stroke:teal, 'stroke-dasharray':'6 5', 'stroke-width':3});
      const style = {r:8, fill:'#d3ad62', stroke:'#182d54', 'stroke-width':2};
      mark('circle', {...style, cx:x, cy:y});
      mark('text', {x, y:220, 'text-anchor':'middle', 'font-size':28, fill:'#182d54'})
        .textContent = ((x - 90) / 340) + ' s';
    }
    // The illustration's x-coordinate increases along the entire curve.
    // Locate its measured y at each half second without altering the signal.
    for (const dot of dots) paint(dot, {fill:'#d3ad62', stroke:'#182d54'});
    for (const x of [260,600,940]) {
      let low = 0, high = wave.getTotalLength();
      for (let i = 0; i < 18; i++) {
        const mid = (low + high) / 2;
        if (wave.getPointAtLength(mid).x < x) low = mid;
        else high = mid;
      }
      sample(x, wave.getPointAtLength(high).y);
    }
    for (let x = 90; x < 1110; x += 170) {
      mark('path', {d:'M' + x + ' 238v14h170v-14', stroke:teal, 'stroke-width':2, fill:'none'});
      mark('text', {x:x+85, y:283, 'text-anchor':'middle', 'font-size':25, fill:teal})
        .textContent = '0.5 s';
    }
    function select(half) {
      normal.setAttribute('aria-pressed', String(!half));
      dense.setAttribute('aria-pressed', String(half));
      for (const b of brackets) b.style.display = half ? 'none' : '';
      extra.style.display = half ? '' : 'none';
      svg.setAttribute('aria-label', half
        ? 'The same signal is measured every half second from 0 to 3 seconds, including both endpoints.'
        : baseLabel);
      report.textContent = half ? '2 samples per second' : '1 sample per second';
    }
    select(false);
  }

  function accumulator() {
    const values = [4, 7, 2];
    const cells = [...svg.querySelectorAll('rect')];
    const totals = [...svg.querySelectorAll('text')].filter(t => t.textContent === 'total = ?');
    const caption = svg.getAttribute('aria-label');
    trace('Running total', values.map(value => 'Add ' + value), step => {
      let total = 0, previous = 0;
      cells.forEach((cell, i) => {
        const done = i < step;
        if (done) { previous = total; total += values[i]; }
        paint(cell, {stroke:done ? teal : '#c2cadd', fill:step === i+1 ? '#eff8f6' : '#fff'});
        paint(totals[i], {fill:done ? teal : '#566173'}).textContent = 'total = ' + (done ? total : '?');
      });
      svg.setAttribute('aria-label', step ? totals.map((t,i) => 'Visit ' + values[i] + ', ' + t.textContent).join('. ') : caption);
      return step ? previous + ' + ' + values[step - 1] + ' = ' + total : 'No visits yet';
    });
  }

  function binarySearch() {
    const cells = [...svg.querySelectorAll('rect')];
    const [title, ...numbers] = svg.querySelectorAll('text');
    const labels = [title.textContent, 'Candidates at indices 5–7', 'Index 6 holds the target 34'];
    const baseLabel = svg.getAttribute('aria-label');
    trace('Binary search for 34', ['Narrow range', 'Check middle'], step => {
      title.textContent = labels[step];
      cells.forEach((cell,i) => {
        const excluded = step > 0 && i < 4;
        const middle = (step === 0 && i === 3) || (step === 2 && i === 5);
        const ink = excluded ? '#717988' : step === 2 && middle ? teal : blue;
        paint(cell, {stroke:excluded ? '#d6dce7' : ink, 'stroke-width':middle ? 5 : 2,
          fill:middle ? (step === 2 ? '#d9f3ec' : '#eaf0ff') : '#fff'});
        paint(numbers[i*2], {fill:ink});
        paint(numbers[i*2+1], {fill:excluded ? '#717988' : '#182d54'});
      });
      svg.setAttribute('aria-label', step ? labels[step] + '. Remaining values 27, 34 and 50.' : baseLabel);
      return ['First check · 19', '27, 34, 50 remain', 'Found in 2 checks'][step];
    });
  }

  function network() {
    controls.setAttribute('aria-label', 'Network link A–C');
    const lines = [...svg.querySelectorAll('line')];
    const cross = paint(svg.querySelector('path'), {stroke:warm, 'stroke-width':5});
    const caption = slideElement.querySelector('.visual-note');
    const original = caption.textContent;
    caption.setAttribute('aria-live', 'polite');
    let failed = true;
    const toggle = button('Restore A–C', () => { failed = !failed; draw(); });
    const report = status();
    function draw() {
      // Diagram edge order: SA, SB, AC, AD, BD, CT, DT, CD.
      const path = failed ? [0,3,6] : [0,2,5];
      lines.forEach((line,i) => {
        const onPath = path.includes(i), down = failed && i === 2;
        paint(line, {stroke:down ? warm : onPath ? teal : '#8794a9',
          'stroke-width':onPath ? 8 : 3, 'stroke-dasharray':down ? '10 8' : 'none'});
      });
      cross.style.display = failed ? '' : 'none';
      toggle.textContent = failed ? 'Restore A–C' : 'Disconnect A–C';
      report.textContent = failed ? 'S → A → D → T' : 'S → A → C → T';
      caption.textContent = failed ? original : 'All links are available. S–A–C–T is one working route.';
      svg.setAttribute('aria-label', 'Six-node network. ' + caption.textContent);
    }
    draw();
  }
}
