/* Lepide AI Shield page: sticky step list (S2) and the policy action switcher (S3). */
(function () {
  // S2: open the step whose screenshot is nearest the middle of the screen; clicking a step scrolls to its screenshot
  var steps = [].slice.call(document.querySelectorAll('.sh2-steps li'));
  var shots = [].slice.call(document.querySelectorAll('.sh2-shot'));
  if (steps.length && shots.length) {
    var cur = -1, ticking = false;
    var set = function (i) {
      if (i === cur) return; cur = i;
      steps.forEach(function (li, k) {
        li.classList.toggle('on', k === i);
        li.querySelector('button').setAttribute('aria-current', k === i ? 'step' : 'false');
      });
    };
    var pick = function () {
      ticking = false;
      var mid = innerHeight * 0.5, best = 0, bestD = Infinity;
      shots.forEach(function (s, k) {
        var r = s.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - mid);
        if (d < bestD) { bestD = d; best = k; }
      });
      set(best);
    };
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(pick); } }, { passive: true });
    addEventListener('resize', pick);
    steps.forEach(function (li, k) {
      li.querySelector('button').addEventListener('click', function () {
        var r = shots[k].getBoundingClientRect();
        scrollTo({ top: scrollY + r.top + r.height / 2 - innerHeight / 2, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
        set(k);
      });
    });
    pick();
  }

  // S3: Allow / Warn / Block & Report changes the explanation and the notice on the screenshot
  var sw = document.querySelector('.sh3-sw');
  if (sw) {
    var D = {
      a: { t: 'Allow', c: '#108470', o: 'The interaction goes ahead. With Flagged only, clean allowed prompts keep activity metadata for review.', p: 'Allowed. No policy matched, so the prompt was sent.' },
      w: { t: 'Warn', c: '#B54700', o: 'The employee sees why the content is risky and decides whether to proceed, without needing approval.', p: 'Sensitive data detected. You can remove it, or continue and send.' },
      b: { t: 'Block & Report', c: '#C62828', o: 'The matching interaction is stopped and recorded. The employee can request approval for a legitimate exception.', p: 'Blocked by the Customer Personal Data policy. Request approval from your administrator.' }
    };
    var btns = [].slice.call(sw.querySelectorAll('button'));
    var out = document.getElementById('sh3Out'), pop = document.getElementById('sh3Pop');
    var esc = function (s) { return s.replace(/&/g, '&amp;'); };
    var show = function (k, anim) {
      var d = D[k];
      btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-k') === k ? 'true' : 'false'); });
      out.innerHTML = '<b>' + esc(d.t) + '</b><p>' + esc(d.o) + '</p>';
      pop.innerHTML = '<b><i style="background:' + d.c + '"></i>' + esc(d.t) + '</b>' + esc(d.p);
      if (anim) { pop.classList.remove('flip'); void pop.offsetWidth; pop.classList.add('flip'); }
    };
    btns.forEach(function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-k'), true); }); });
    show('b', false);
  }
})();
