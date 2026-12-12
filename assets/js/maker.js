/* 펫플릭스 의뢰 창: 사진 올리기 -> 스타일 -> 패키지 -> 결제(아임웹)로 이동
   결제하러 가기 전에 사진과 요청사항을 이 브라우저에 맡겨 두고, 결제가 끝나 /order/ 로 돌아오면 거기서 접수한다. */
(function () {
  'use strict';
  var C = window.PF, S = window.PFStore, U = window.PFUtil, form = document.getElementById('maker');
  if (!C || !S || !U || !form) return;
  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };
  var files = { person: [], pet: [] }, picked = [], busy = 0, seq = 0;
  var LIMIT = { person: C.maxPerson, pet: C.maxPet };
  var errBox = $('#mkErr'), payBtn = $('#mkPay'), sum = $('#mkSum'), note = $('#mkStyleNote'), req = $('#mkReq');

  function pack() { var r = $('input[name=pack]:checked', form); return r ? r.value : 'three'; }
  function maxStyles() { var p = C.packs[pack()]; return p ? (p.id === 'video' ? 1 : p.cuts) : 1; }
  function needPeople() { return picked.some(function (id) { return C.styles[id] && C.styles[id].people === 'need'; }); }
  function bytes() { return files.person.concat(files.pet).reduce(function (n, f) { return n + (f.size || 0); }, 0); }
  function err(msg, focusEl) {
    errBox.textContent = msg || '';
    errBox.hidden = !msg;
    if (msg && focusEl) { try { focusEl.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) {} }
  }

  /* 1. 사진 */
  function render(role) {
    var ul = $('.slot[data-role=' + role + '] .thumbs', form);
    ul.innerHTML = files[role].map(function (f, i) {
      return '<li>' + (f.url ? '<img src="' + f.url + '" alt="' + U.esc(f.name) + '">' : '<span class="file">' + U.esc(f.name) + '</span>') +
        (f.busy ? '<span class="busy">줄이는 중</span>' : '') +
        '<button type="button" data-rm="' + role + ':' + i + '" aria-label="' + U.esc(f.name) + ' 빼기">×</button></li>';
    }).join('');
    var btn = $('.slot[data-role=' + role + '] .add', form);
    btn.textContent = files[role].length ? (role === 'person' ? '내 사진 더 올리기' : '우리 아이 사진 더 올리기') + ' (' + files[role].length + '/' + LIMIT[role] + ')' : (role === 'person' ? '내 사진 고르기' : '우리 아이 사진 고르기');
    // 첫 화면의 작은 카드에도 첫 사진을 보여 준다
    $$('[data-pick=' + role + '] .ph').forEach(function (ph) {
      var f = files[role][0];
      if (f && f.url) ph.innerHTML = '<img src="' + f.url + '" alt="">';
      else if (!f && ph.getAttribute('data-ico')) ph.innerHTML = ph.getAttribute('data-ico');
    });
    $('.slot[data-role=' + role + ']', form).classList.remove('bad');
    update();
  }
  function add(role, list) {
    err('');
    var room = LIMIT[role] - files[role].length, over = false;
    Array.prototype.forEach.call(list || [], function (file) {
      if (!file || !file.size) return;
      if (!/^image\//.test(file.type || '') && !/\.(heic|heif|jpe?g|png|webp)$/i.test(file.name || '')) { err('사진 파일(JPG, PNG, HEIC 등)만 올릴 수 있어요.'); return; }
      if (room <= 0) { over = true; return; }
      if (file.size > 30 * 1048576) { err('사진 한 장은 30MB까지 올릴 수 있어요.'); return; }
      if (files[role].some(function (f) { return f.src === file.name + ':' + file.size; })) return;
      room--;
      var it = { id: ++seq, src: file.name + ':' + file.size, name: file.name || 'photo', size: file.size, type: file.type, busy: true, url: '' };
      try { it.url = URL.createObjectURL(file); } catch (e) {}
      files[role].push(it);
      busy++;
      U.prep(file).then(function (r) {
        it.blob = r.blob; it.name = r.name; it.type = r.type; it.size = r.size; it.raw = !!r.raw; it.w = r.w || 0; it.h = r.h || 0;
        if (r.blob !== file) { try { URL.revokeObjectURL(it.url); it.url = URL.createObjectURL(r.blob); } catch (e) {} }
        if (r.raw && !/^image\/(jpe?g|png|webp|gif)$/i.test(r.type || '')) it.url = '';
      }).then(function () { it.busy = false; busy--; render(role); if (bytes() > C.maxBytes) err('사진이 모두 합쳐 ' + Math.round(C.maxBytes / 1048576) + 'MB를 넘었어요. 몇 장을 빼 주세요.'); });
    });
    if (over) err((role === 'person' ? '사람 사진은 ' : '우리 아이 사진은 ') + LIMIT[role] + '장까지 올릴 수 있어요. 더 보낼 사진은 접수 확인 메일에 답장으로 보내 주세요.');
    render(role);
  }
  $$('.slot', form).forEach(function (slot) {
    var role = slot.getAttribute('data-role'), input = $('input[type=file]', slot);
    $('.add', slot).addEventListener('click', function () { input.click(); });
    input.addEventListener('change', function () { add(role, input.files); input.value = ''; });
    ['dragenter', 'dragover'].forEach(function (ev) { slot.addEventListener(ev, function (e) { e.preventDefault(); slot.classList.add('over'); }); });
    ['dragleave', 'dragend', 'drop'].forEach(function (ev) { slot.addEventListener(ev, function () { slot.classList.remove('over'); }); });
    slot.addEventListener('drop', function (e) { e.preventDefault(); if (e.dataTransfer) add(role, e.dataTransfer.files); });
  });
  form.addEventListener('click', function (e) {
    var b = e.target.closest('[data-rm]');
    if (!b) return;
    var p = b.getAttribute('data-rm').split(':'), arr = files[p[0]], f = arr[+p[1]];
    if (f) { try { URL.revokeObjectURL(f.url); } catch (x) {} arr.splice(+p[1], 1); render(p[0]); }
  });
  // 첫 화면의 '내 사진', '우리 아이 사진' 카드
  $$('[data-pick]').forEach(function (b) {
    var role = b.getAttribute('data-pick'), ph = $('.ph', b);
    if (ph) ph.setAttribute('data-ico', ph.innerHTML);
    b.addEventListener('click', function () { $('input[data-input=' + role + ']', form).click(); });
  });

  /* 2. 스타일 */
  function syncStyles() {
    $$('input[name=style]', form).forEach(function (cb) {
      var i = picked.indexOf(cb.value);
      cb.checked = i >= 0;
      cb.nextElementSibling.setAttribute('data-order', i >= 0 ? String(i + 1) : '');
    });
    update();
  }
  function pick(id, scroll) {
    if (!C.styles[id]) return;
    if (picked.indexOf(id) < 0) {
      picked.push(id);
      while (picked.length > maxStyles()) picked.shift();
    }
    syncStyles();
    if (scroll) { try { document.getElementById('make').scrollIntoView({ behavior: 'smooth' }); } catch (e) { location.hash = 'make'; } }
  }
  $$('input[name=style]', form).forEach(function (cb) {
    cb.addEventListener('change', function () {
      err('');
      if (cb.checked) pick(cb.value);
      else { picked = picked.filter(function (x) { return x !== cb.value; }); syncStyles(); }
    });
  });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-pick-style]');
    if (!b) return;
    e.preventDefault();
    pick(b.getAttribute('data-pick-style'), true);
  });
  $$('[data-chip]', form).forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-chip'), v = req.value.replace(/\s+$/, '');
      req.value = (v ? v + (/[.!?요]$/.test(v) ? ' ' : ', ') : '') + t;
      req.focus();
    });
  });

  /* 3. 패키지와 결제 */
  $$('input[name=pack]', form).forEach(function (r) {
    r.addEventListener('change', function () { while (picked.length > maxStyles()) picked.pop(); syncStyles(); });
  });
  function update() {
    var p = C.packs[pack()], n = maxStyles();
    if (note) note.textContent = p.id === 'video' ? '추억 영상은 장면 1개를 골라요' : p.name + '은 스타일을 ' + n + '개까지 골라요' + (n > 1 ? '. 덜 고르면 고른 스타일로 나눠 만들어요' : '');
    payBtn.textContent = U.won(p.price) + ' 결제하고 맡기기';
    var need = needPeople(), em = $('.slot[data-role=person] [data-need]', form);
    if (em) { em.textContent = need ? '필수' : '선택'; em.className = need ? '' : 'opt'; }
    var names = picked.map(function (id) { return C.styles[id].name; });
    sum.innerHTML = '<span>사진 <b>' + (files.person.length + files.pet.length) + '장</b></span><span>스타일 <b>' + (names.length ? U.esc(names.join(', ')) : '고르기 전') + '</b></span><span>' + U.esc(p.title) + ', <b>' + (p.hours <= 24 ? '24시간' : '48시간') + ' 안에</b> 이메일로</span>';
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var p = C.packs[pack()];
    if (busy) { err('사진을 정리하고 있어요. 잠시 뒤 다시 눌러 주세요.'); return; }
    if (!files.pet.length) { $('.slot[data-role=pet]', form).classList.add('bad'); err('우리 아이 사진을 한 장 이상 올려 주세요.', $('.slot[data-role=pet]', form)); return; }
    if (!picked.length) { err('스타일을 하나 이상 골라 주세요.', $('.opts', form)); return; }
    if (needPeople() && !files.person.length) { $('.slot[data-role=person]', form).classList.add('bad'); err('고르신 스타일은 우리 아이와 함께 사람도 나와요. 함께 나올 분의 사진을 올려 주세요. 아이만 나오게 하려면 벨벳 의자 화보, 증명사진처럼 반려동물만 나오는 스타일을 골라 주세요.', $('.slot[data-role=person]', form)); return; }
    if (bytes() > C.maxBytes) { err('사진이 모두 합쳐 ' + Math.round(C.maxBytes / 1048576) + 'MB를 넘었어요. 몇 장을 빼 주세요.'); return; }
    if (!p.idx) { err('결제 준비가 아직 끝나지 않았어요. ' + C.contact + ' 로 문의해 주세요.'); return; }
    err('');
    payBtn.disabled = true; payBtn.textContent = '사진을 보관하고 결제로 이동해요';
    var all = files.person.map(function (f) { return ['person', f]; }).concat(files.pet.map(function (f) { return ['pet', f]; }));
    Promise.all(all.map(function (x) {
      var b = x[1].blob;
      return (b && b.arrayBuffer ? b.arrayBuffer() : new Response(b).arrayBuffer()).then(function (buf) { return { role: x[0], name: x[1].name, type: x[1].type, size: x[1].size, w: x[1].w || 0, h: x[1].h || 0, buf: buf }; });
    })).then(function (list) {
      var pend = { v: 1, receipt: U.receipt(), pack: p.id, styles: picked.slice(), req: req.value.trim().slice(0, 2000), files: list, at: Date.now(), page: location.pathname };
      U.ls('pf:pend', JSON.stringify({ receipt: pend.receipt, pack: pend.pack, styles: pend.styles, req: pend.req, n: list.length, at: pend.at }));
      return S.set('pending', pend).then(function () { return true; }, function () { return false; });
    }).then(function (saved) {
      var go = function () { location.href = C.shop + p.idx; };
      if (saved) return go();
      payBtn.disabled = false; update();
      err('이 브라우저에서는 사진을 잠시 보관할 수 없어요(사생활 보호 모드 등). 결제 후 접수 화면에서 사진을 한 번 더 올려 주시면 돼요.');
      var again = document.createElement('button');
      again.type = 'button'; again.className = 'btn btn-ink'; again.textContent = '알겠어요, 결제하러 가기';
      again.addEventListener('click', go);
      errBox.appendChild(document.createElement('br')); errBox.appendChild(again);
    }).catch(function () {
      payBtn.disabled = false; update();
      err('사진을 보관하지 못했어요. 다시 눌러 주세요. 계속 안 되면 ' + C.contact + ' 로 알려 주세요.');
    });
  });

  // 처음 고른 상태: 주소(?style=, ?pack=) > 페이지 기본값
  var q = new URLSearchParams(location.search), sp = q.get('pack') || form.getAttribute('data-pack'), ss = (q.get('style') || form.getAttribute('data-style') || '').split(',');
  if (sp && C.packs[sp]) { var r = $('input[name=pack][value="' + sp + '"]', form); if (r) r.checked = true; }
  ss.forEach(function (id) { if (C.styles[id]) pick(id); });
  render('person'); render('pet');
  if (q.get('style') && location.hash !== '#make') { try { setTimeout(function () { document.getElementById('make').scrollIntoView(); }, 50); } catch (e) {} }
})();
