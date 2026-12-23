(function(){
  var detail = document.getElementById('layer-detail');
  var buttons = Array.prototype.slice.call(document.querySelectorAll('.stratum'));
  var panels = Array.prototype.slice.call(detail.querySelectorAll('.panel'));
  function show(id){
    buttons.forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.layer === String(id))); });
    panels.forEach(function(p){ p.classList.toggle('on', p.dataset.panel === String(id)); });
  }
  buttons.forEach(function(b){ b.addEventListener('click', function(){ show(b.dataset.layer); }); });

  var toggle = document.querySelector('.nav-toggle'), menu = document.getElementById('menu');
  toggle.addEventListener('click', function(){
    var open = menu.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
  });
  menu.addEventListener('click', function(e){
    if(e.target.tagName === 'A'){ menu.classList.remove('open'); toggle.setAttribute('aria-expanded','false'); }
  });

  var copyBtn = document.getElementById('copy-mail'), copied = document.getElementById('copied');
  copyBtn.addEventListener('click', function(){
    var addr = 'info@dataocean.vn';
    function ok(){ copied.textContent = copyBtn.dataset.ok; }
    function fail(){ copied.textContent = copyBtn.dataset.fail; }
    try{
      if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(addr).then(ok, fail); }
      else { fail(); }
    }catch(e){ fail(); }
  });

  var lang = document.querySelector('.lang');
  if(lang){
    document.addEventListener('click', function(e){ if(lang.open && !lang.contains(e.target)) lang.open = false; });
    document.addEventListener('keydown', function(e){ if(e.key === 'Escape') lang.open = false; });
  }

  var chat = document.querySelector('.fabchat');
  if(chat){
    document.addEventListener('click', function(e){ if(chat.open && !chat.contains(e.target)) chat.open = false; });
    document.addEventListener('keydown', function(e){ if(e.key === 'Escape') chat.open = false; });
  }

  document.getElementById('year').textContent = new Date().getFullYear();
})();
