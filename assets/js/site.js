/* 펫플릭스 공통: 메뉴, 휴대폰 아래 고정 버튼 */
(function () {
  'use strict';
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    });
    var shut = function () { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-label', '메뉴 열기'); };
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) shut(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { shut(); btn.focus(); } });
  }
  var sticky = document.querySelector('.sticky-cta'), make = document.getElementById('make');
  if (sticky) {
    document.body.classList.add('has-sticky');
    if (make && 'IntersectionObserver' in window) {
      var hero = document.querySelector('.hero');
      var seen = { make: false, hero: true };
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { seen[en.target === make ? 'make' : 'hero'] = en.isIntersecting; });
        sticky.classList.toggle('hide', seen.make || seen.hero);
        document.body.classList.toggle('sticky-on', !(seen.make || seen.hero));   // 아래 단추가 보이는 동안 머리글 단추는 쉰다
      }, { threshold: 0 });
      io.observe(make);
      if (hero) io.observe(hero);
    }
  }
  // 첫 화면 홍보 사진: 예시를 천천히 바꾸고, 단추로 고를 수 있다
  var show = document.querySelector('[data-show]');
  if (show) {
    var groups = show.querySelectorAll('[data-group]'), dots = show.querySelectorAll('[data-i]');
    var cur = 0, n = dots.length, timer = null, hold = false;
    var go = function (i) {
      cur = (i + n) % n;
      Array.prototype.forEach.call(groups, function (g) {
        Array.prototype.forEach.call(g.children, function (c, k) { c.classList.toggle('on', k === cur); c.setAttribute('aria-hidden', k === cur ? 'false' : 'true'); });
      });
      Array.prototype.forEach.call(dots, function (d, k) { d.setAttribute('aria-pressed', k === cur ? 'true' : 'false'); });
    };
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!still && n > 1) timer = setInterval(function () { if (!hold && !document.hidden) go(cur + 1); }, 5500);
    show.addEventListener('mouseenter', function () { hold = true; });
    show.addEventListener('mouseleave', function () { hold = false; });
    show.addEventListener('focusin', function () { hold = true; });
    show.addEventListener('focusout', function () { hold = false; });
    Array.prototype.forEach.call(dots, function (d) {
      d.addEventListener('click', function () { clearInterval(timer); timer = null; go(Number(d.getAttribute('data-i'))); });
    });
  }
  // 스타일 분류
  var bar = document.querySelector('.filters');
  if (bar) {
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('[data-filter]');
      if (!b) return;
      var f = b.getAttribute('data-filter');
      Array.prototype.forEach.call(bar.querySelectorAll('[data-filter]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      Array.prototype.forEach.call(document.querySelectorAll('.looks-grid .look'), function (li) {
        li.hidden = f !== 'all' && (' ' + (li.getAttribute('data-tags') || '') + ' ').indexOf(' ' + f + ' ') < 0;
      });
    });
  }
})();
