/* 펫플릭스 공통: 메뉴, 휴대폰 아래 고정 버튼 */
(function () {
  'use strict';
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); } });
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
      }, { threshold: 0 });
      io.observe(make);
      if (hero) io.observe(hero);
    }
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
