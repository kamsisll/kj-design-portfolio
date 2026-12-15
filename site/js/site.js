/* KJ Design V5: menu button and image enlarge (lightbox). No libraries. */
(function(){
  var btn=document.querySelector('.menu-btn'),nav=document.getElementById('nav');
  if(btn&&nav)btn.addEventListener('click',function(){var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o);btn.textContent=o?'Close':'Menu';});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav&&nav.classList.contains('open')){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';btn.focus();}});
  var dlg=document.createElement('dialog');dlg.className='lb fit';dlg.setAttribute('aria-label','Enlarged image');
  dlg.innerHTML='<div class="bar"><span id="lbcap"></span><button type="button" id="lbx">Close</button></div><div class="box"><img id="lbimg" alt=""></div>';
  document.body.appendChild(dlg);
  var img=dlg.querySelector('#lbimg'),cap=dlg.querySelector('#lbcap'),last=null;
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a.zoom');if(!a)return;e.preventDefault();last=a;
    img.src=a.getAttribute('href');img.alt=a.dataset.alt||'';cap.textContent=a.dataset.cap||'';dlg.classList.add('fit');
    if(dlg.showModal)dlg.showModal();else dlg.setAttribute('open','');dlg.querySelector('#lbx').focus();});
  img.addEventListener('click',function(){dlg.classList.toggle('fit');});
  dlg.querySelector('#lbx').addEventListener('click',function(){dlg.close();});
  dlg.addEventListener('close',function(){if(last)last.focus();});
})();
