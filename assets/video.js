document.addEventListener('click',function(ev){var b=ev.target.closest('[data-video]');if(!b)return;
var box=b.closest('.ava-video');var f=document.createElement('iframe');f.src=box.dataset.src+'&sid='+Math.random();f.title=box.dataset.title;
f.width=400;f.height=225;f.setAttribute('allow','autoplay; fullscreen');f.setAttribute('scrolling','no');box.innerHTML='';box.appendChild(f);});
