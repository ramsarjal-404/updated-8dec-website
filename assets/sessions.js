/* Live Sessions: countdowns to the next session, and the sign-up form on each session page.
   Concept form: it checks the fields and shows a confirmation; nothing is sent. */
(function(){
  var cds = [].slice.call(document.querySelectorAll('.ls-cd'));
  function tick(){
    cds = cds.filter(function(c){ return c.isConnected; });
    cds.forEach(function(c){
      var ms = new Date(c.dataset.at) - Date.now();
      if (ms <= -3600000){ c.remove(); return; }   // the hour-long session is over: no countdown, no "Live now"
      if (ms <= 0){ c.classList.add('is-live'); c.innerHTML = '<span class="ls-now"><i></i>Live now</span>'; return; }
      var s = Math.floor(ms / 1000), v = [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60];
      c.querySelectorAll('b').forEach(function(b, i){ var t = String(v[i]).padStart(2, '0'); if (b.textContent !== t) b.textContent = t; });
    });
  }
  if (cds.length){ tick(); setInterval(tick, 1000); }

  // the ticket: Register now tears the stub off, then opens the session page
  var tk = document.querySelector('[data-ticket]');
  if (tk){
    var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var stub = tk.querySelector('.tk-stub'), main = tk.querySelector('.tk-main'), anims = [];
    var stacked = function(){ return getComputedStyle(tk).gridTemplateColumns.split(' ').length < 2; };
    function tear(dragged){
      if (calm || !stub.animate){ stub.style.opacity = '0'; return 150; }
      var from = getComputedStyle(stub).transform; stub.style.transition = 'clip-path .3s';
      // torn by hand: it's already ripped, so just let go and let it fall from where the hand left it
      if (dragged){
        stub.style.transform = '';
        var end = stacked() ? 'rotate(-22deg) translate(60px,440px)' : 'rotate(34deg) translate(120px,540px)';
        anims.push(stub.animate([{ transform: from, opacity: 1 }, { transform: end, opacity: 1, offset: .82 }, { transform: end + ' translateY(40px)', opacity: 0 }],
                                { duration: 820, easing: 'cubic-bezier(.5,0,.85,.5)', fill: 'forwards' }));
        anims.push(main.animate([{ transform: 'translateX(-5px) rotate(-.35deg)' }, { transform: 'translateX(2px) rotate(.1deg)', offset: .5 }, { transform: 'none' }], { duration: 560, easing: 'cubic-bezier(.3,.7,.3,1)' }));
        return 700;
      }
      // 1 rip: the stub peels away along the perforation, top first  2 let go  3 fall under gravity, turning
      var k = stacked()
        ? [{ transform: from === 'none' ? 'none' : from, opacity: 1 },
           { transform: 'rotate(-5deg) translate(10px,16px)', offset: .3, opacity: 1, easing: 'cubic-bezier(.3,0,.2,1)' },
           { transform: 'rotate(-6deg) translate(14px,22px)', opacity: 1, offset: .4, easing: 'cubic-bezier(.55,0,.9,.5)' },
           { transform: 'rotate(-19deg) translate(52px,300px)', opacity: 1, offset: .85 },
           { transform: 'rotate(-24deg) translate(70px,420px)', opacity: 0 }]
        : [{ transform: from === 'none' ? 'none' : from, opacity: 1 },
           { transform: 'rotate(9deg) translate(14px,-12px)', offset: .3, opacity: 1, easing: 'cubic-bezier(.3,0,.2,1)' },
           { transform: 'rotate(10.5deg) translate(19px,-15px)', opacity: 1, offset: .4, easing: 'cubic-bezier(.55,0,.9,.5)' },
           { transform: 'rotate(29deg) translate(84px,380px)', opacity: 1, offset: .85 },
           { transform: 'rotate(36deg) translate(110px,540px)', opacity: 0 }];
      anims.push(stub.animate(k, { duration: 1150, fill: 'forwards' }));
      // the ticket gives a little as the stub rips off, then settles
      anims.push(main.animate([{ transform: 'none' }, { transform: 'translateX(-6px) rotate(-.45deg)', offset: .3 }, { transform: 'translateX(2px) rotate(.12deg)', offset: .62 }, { transform: 'none' }],
                              { duration: 760, easing: 'cubic-bezier(.3,.7,.3,1)' }));
      return 980;
    }
    var draggedAway = false;   // a drag ends in a click; don't let that click tear it a second time
    tk.querySelectorAll('[data-tear]').forEach(function(l){
      l.addEventListener('click', function(e){
        if (draggedAway){ e.preventDefault(); draggedAway = false; return; }
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;   // new tab etc.: no theatre
        e.preventDefault();
        if (tk.classList.contains('is-torn')) return;
        tk.classList.add('is-torn');
        setTimeout(function(){ location.href = l.href; }, tear());
      });
    });

    // drag to tear: pull the stub away from the perforation (right, or down when it sits below the ticket).
    // Pull far enough and it rips off and opens registration, like Register now; let go early and it snaps back.
    var drag = null, PULL = 110;
    stub.addEventListener('pointerdown', function(e){
      if (e.button || tk.classList.contains('is-torn')) return;
      drag = { x: e.clientX, y: e.clientY, down: stacked(), moved: false, p: 0 };
      stub.setPointerCapture(e.pointerId);
    });
    stub.addEventListener('pointermove', function(e){
      if (!drag) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!drag.moved && Math.abs(dx) + Math.abs(dy) < 6) return;
      if (!drag.moved){ drag.moved = true; tk.classList.add('is-pulling'); stub.style.transition = 'clip-path .25s'; }
      e.preventDefault();
      // only pulling away from the perforation counts; with a little give the other way
      var pull = drag.down ? Math.max(0, dy) : Math.max(0, dx), back = drag.down ? Math.min(0, dy) : Math.min(0, dx);
      drag.p = Math.min(pull / PULL, 1.25);
      var ang = (drag.down ? -1 : 1) * (2 + drag.p * 12), tx = drag.down ? dx * .25 : pull * .45 + back * .1, ty = drag.down ? pull * .45 + back * .1 : dy * .25 - drag.p * 10;
      stub.style.transform = 'rotate(' + ang.toFixed(2) + 'deg) translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px)';
      tk.style.setProperty('--pull', drag.p.toFixed(3));
    });
    function release(){
      if (!drag) return;
      var d = drag; drag = null; tk.classList.remove('is-pulling');
      if (!d.moved) return;   // a plain click: the click handler takes it from here
      draggedAway = true; setTimeout(function(){ draggedAway = false; }, 400);
      if (d.p >= 1){
        tk.classList.add('is-torn');
        setTimeout(function(){ location.href = stub.href; }, tear(true));
      } else {
        stub.style.transition = 'transform .55s cubic-bezier(.2,.9,.25,1.35), clip-path .4s';
        stub.style.transform = '';
        setTimeout(function(){ stub.style.transition = ''; }, 600);
      }
    }
    stub.addEventListener('pointerup', release);
    stub.addEventListener('pointercancel', release);
    stub.addEventListener('dragstart', function(e){ e.preventDefault(); });   // no ghost-image drag of the link
    // coming back with the back button: put the stub back on
    addEventListener('pageshow', function(){
      tk.classList.remove('is-torn', 'is-pulling'); anims.forEach(function(x){ x.cancel(); }); anims = []; stub.style.opacity = ''; stub.style.transition = ''; stub.style.transform = '';
    });
  }

  var f = document.querySelector('.ls-form'); if (!f) return;
  var err = f.querySelector('.ls-err'), done = document.querySelector('.ls-done');
  var bad = /@(gmail|yahoo|hotmail|outlook|live|aol|icloud|proton(mail)?)\./i;
  function check(el){
    var v = el.value.trim(), ok = !!v && (el.type !== 'email' || (/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v) && !bad.test(v)));
    el.closest('.ls-f').classList.toggle('is-bad', !ok); el.setAttribute('aria-invalid', ok ? 'false' : 'true');
    return ok;
  }
  f.addEventListener('input', function(e){ if (e.target.closest('.ls-f.is-bad')) check(e.target); });
  f.addEventListener('submit', function(e){
    e.preventDefault();
    var fields = [].slice.call(f.querySelectorAll('input[required]')), first = null;
    fields.forEach(function(el){ if (!check(el) && !first) first = el; });
    err.hidden = !first;
    if (first){ first.focus(); return; }
    f.hidden = true; done.hidden = false; done.focus();
  });
})();
