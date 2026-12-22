(function(){
  "use strict";
  function store(k,v){try{localStorage.setItem(k,v);}catch(e){}}
  function load(k){try{return localStorage.getItem(k);}catch(e){return null;}}

  var mains = {en: document.querySelector('main[lang="en"]'), ar: document.querySelector('main[lang="ar"]')};
  var langBtns = Array.prototype.slice.call(document.querySelectorAll('.lang button'));
  var title = document.title;

  function pickInitial(){
    var u = new URLSearchParams(location.search).get('lang');
    if(u==='ar'||u==='en') return u;
    var s = load('shabakah-lang');
    if(s==='ar'||s==='en') return s;
    return (navigator.language||'').toLowerCase().indexOf('ar')===0 ? 'ar' : 'en';
  }

  function setLang(lang){
    if(lang!=='ar') lang='en';
    document.documentElement.lang = lang;
    document.documentElement.dir = lang==='ar' ? 'rtl' : 'ltr';
    document.title = lang==='ar' ? 'شبكة | مختبر لأمن الشبكات على جهازك' : title;
    mains.en.hidden = lang!=='en';
    mains.ar.hidden = lang!=='ar';
    langBtns.forEach(function(b){b.setAttribute('aria-pressed', String(b.getAttribute('data-lang')===lang));});
    document.querySelectorAll('nav a[data-nav]').forEach(function(a){
      var key = a.getAttribute('data-nav');
      a.setAttribute('href', '#' + key + (lang==='ar' ? '-ar' : ''));
      a.textContent = a.getAttribute(lang==='ar' ? 'data-ar' : 'data-en');
    });
    store('shabakah-lang', lang);
  }
  langBtns.forEach(function(b){ b.addEventListener('click', function(){ setLang(b.getAttribute('data-lang')); }); });

  // Arrow keys move along a row of tabs, in the direction the page is read.
  function byKeys(tabs, choose){
    tabs.forEach(function(t, i){
      t.addEventListener('keydown', function(ev){
        var ahead = document.documentElement.dir==='rtl' ? 'ArrowLeft' : 'ArrowRight';
        var step = ev.key===ahead || ev.key==='ArrowDown' ? 1
          : ev.key==='ArrowLeft' || ev.key==='ArrowRight' || ev.key==='ArrowUp' ? -1
          : ev.key==='Home' ? -i : ev.key==='End' ? tabs.length-1-i : 0;
        if(!step) return;
        ev.preventDefault();
        var next = tabs[(i + step + tabs.length) % tabs.length];
        choose(next);
        next.focus();
      });
    });
  }
  function mark(tabs, tab){
    tabs.forEach(function(t){
      var on = t===tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    });
  }

  // The lab map: each port is a tab that shows its service.
  document.querySelectorAll('[data-map]').forEach(function(map){
    var tabs = Array.prototype.slice.call(map.querySelectorAll('.port'));
    var panels = map.querySelectorAll('.pdetail');
    function show(tab){
      mark(tabs, tab);
      panels.forEach(function(p){ p.hidden = p.id !== tab.getAttribute('aria-controls'); });
    }
    tabs.forEach(function(t){ t.addEventListener('click', function(){ show(t); }); });
    byKeys(tabs, show);
    show(tabs[0]);
  });

  // Screens of the guide
  ['en','ar'].forEach(function(lang){
    var scope = mains[lang];
    var tabs = Array.prototype.slice.call(scope.querySelectorAll('.shot-tabs button'));
    var stage = scope.querySelector('.shot-stage');
    var img = stage.querySelector('img');
    var cap = scope.querySelector('.shot-cap');
    function show(tab){
      mark(tabs, tab);
      img.src = (lang==='ar' ? 'screenshots/ar/' : 'screenshots/') + tab.getAttribute('data-shot') + '.png';
      img.alt = tab.querySelector('b').textContent;
      img.removeAttribute('height');
      cap.textContent = tab.querySelector('span').textContent;
      stage.scrollTop = 0;
    }
    tabs.forEach(function(t){ t.addEventListener('click', function(){ show(t); }); });
    byKeys(tabs, show);
    mark(tabs, tabs[0]);
  });

  // Copy buttons
  document.querySelectorAll('.copybtn').forEach(function(btn){
    btn.addEventListener('click', function(){
      var pre = document.getElementById(btn.getAttribute('data-copy'));
      if(!pre) return;
      var label = btn.textContent;
      var done = function(){ btn.textContent = document.documentElement.lang==='ar' ? 'في الحافظة' : 'Copied'; setTimeout(function(){ btn.textContent = label; }, 1400); };
      if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(pre.textContent).then(done, done); }
    });
  });

  setLang(pickInitial());
})();
