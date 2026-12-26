// İkizce Cepte sayfa işlemleri
const V=window.VERI,$=s=>document.querySelector(s),bugun=new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Istanbul'});
$('#gun').textContent=V.guncelleme;
function satir(k){const r=document.createElement('div'),a=document.createElement('div'),b=document.createElement('b'),s=document.createElement('span'),d=document.createElement('div');
r.className='r';d.className='b';b.textContent=k.ad;s.textContent=[k.is,k.saat].filter(Boolean).join(' · ');a.append(b,s);
const dg=(t,h,c)=>{const x=document.createElement('a');x.textContent=t;x.href=h;x.className=c||'';x.setAttribute('aria-label',k.ad+': '+t);d.append(x)};
if(k.tel)dg('Ara','tel:'+k.tel);if(k.wa)dg('WhatsApp','https://wa.me/9'+k.tel,'wa');if(k.link)dg('Başvur',k.link);r.append(a,d);return r}
function doldur(id,l,bos){const e=$(id+' .l');if(l.length)l.forEach(k=>e.append(satir(k)));else{const p=document.createElement('p');p.className='n';p.textContent=bos;e.append(p)}}
doldur('#ustalar',V.ustalar,'');doldur('#esnaf',V.esnaf,'Esnaf listesi hazırlanıyor. İlk sırada sen ol.');
doldur('#ilanlar',V.ilanlar.filter(i=>i.son>=bugun),'Şu an açık ilan yok. Pazartesi ve perşembe yeniliyoruz.');
const gun=(a,b)=>Math.max(0,Math.round((new Date(b)-new Date(a))/864e5));
if(V.sorunlar.length)V.sorunlar.forEach(k=>{const e=satir({ad:k.ad,is:k.yer}),c=document.createElement('div');c.className='c'+(k.cozuldu?' ok':'');c.textContent=k.cozuldu?gun(k.basla,k.cozuldu)+'. günde çözüldü':gun(k.basla,bugun)+' gündür bekliyor';e.lastChild.replaceWith(c);$('#sorun .l').append(e)});
else{const p=document.createElement('p');p.className='n';p.textContent='Henüz kayıt yok. İlk bildirimi sen yap.';$('#sorun .l').append(p)}
const AC={'Doğalgaz':['Gaz kokusu varsa hiçbir düğmeye dokunma, evden çık ve dışarıdan ara: ','187'],'Elektrik':['Kopan tel ya da kıvılcım varsa yaklaşma. Arıza için hemen ara: ','186'],'Su':['Arıza kaydı için doğrudan ara: ','185'],'Asansör ve ortak alan':['Asansörde kalan ya da yaralanan varsa hemen ara: ','112']};
$('#tur').addEventListener('change',e=>{const a=AC[e.target.value],k=$('#acil');k.hidden=!a;k.textContent='';if(a){k.append(a[0]);const l=document.createElement('a');l.href='tel:'+a[1];l.textContent=a[1];k.append(l)}});
[['#tur','#h1'],['#yer','#h2'],['#not','#h3']].forEach(([a,b])=>$(a).addEventListener('input',()=>$(b).textContent=''));
$('#f').addEventListener('submit',e=>{e.preventDefault();let ilk;[['#tur','#h1','Sorunun türünü seç.'],['#yer','#h2','Nerede olduğunu yaz.'],['#not','#h3','Sorunu kısaca anlat.']].forEach(([a,b,m])=>{const bos=!$(a).value.trim();$(b).textContent=bos?m:'';if(bos&&!ilk)ilk=$(a)});if(ilk)return ilk.focus();
location.href='https://wa.me/905394129745?text='+encodeURIComponent('İkizce Cepte sorun bildirimi\n\nSorun: '+$('#tur').value+'\nYer: '+$('#yer').value.trim()+'\nAçıklama: '+$('#not').value.trim())});
const AI={'Elektrik':'Elektrik işini yalnızca yetki belgesi olan ustaya yönlendiririz.','Kombi ve doğalgaz':'Bu işi yalnızca yetkili servis ya da firma yapabilir. Gaz kokusu varsa evden çık, dışarıdan 187\'yi ara.','Musluk ve su tesisatı':'Su akıyorsa önce ana vanayı kapat.'};
$('#ii').addEventListener('change',e=>$('#iu').textContent=AI[e.target.value]||'');
const FI=[['#ii','#i1','Hangi iş olduğunu seç.'],['#iy','#i2','Bölgeni yaz.'],['#in','#i3','İşi kısaca anlat.']];FI.forEach(([a,b])=>$(a).addEventListener('input',()=>$(b).textContent=''));
$('#fi').addEventListener('submit',e=>{e.preventDefault();let ilk;FI.forEach(([a,b,m])=>{const bos=!$(a).value.trim();$(b).textContent=bos?m:'';if(bos&&!ilk)ilk=$(a)});if(ilk)return ilk.focus();
location.href='https://wa.me/905394129745?text='+encodeURIComponent('İkizce Cepte usta isteği\n\nİş: '+$('#ii').value+'\nBölge: '+$('#iy').value.trim()+'\nZaman: '+$('#iz').value+'\nAçıklama: '+$('#in').value.trim()+'\nNumaram ustaya iletilebilir: '+($('#io').checked?'Evet':'Önce bana sorun'))});
const cv=()=>$('#cevrim').hidden=navigator.onLine;addEventListener('online',cv);addEventListener('offline',cv);cv();
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
const ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1),ici=/Instagram|FBAN|FBAV|; wv\)/.test(ua),kurulu=matchMedia('(display-mode: standalone)').matches||navigator.standalone;let ist;
$('#kur').hidden=!!kurulu;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();ist=e});
addEventListener('appinstalled',()=>{$('#kurb').hidden=true;$('#kurn').textContent='Eklendi. Ana ekranında İkizce Cepte simgesini ara.'});
$('#kurb').addEventListener('click',async()=>{if(ist){const i=ist;ist=null;i.prompt();await i.userChoice;return}
$('#kurn').textContent=ici?'Önce sayfayı tarayıcıda aç: sağ üstteki üç noktaya dokun, '+(ios?'"Safari\'de aç"':'"Tarayıcıda aç" ya da "Chrome\'da aç"')+' seç. Sonra bu düğmeye yeniden bas.':ios?'Safari\'de Paylaş düğmesine (yukarı oklu kare) dokun, aşağı kaydır, "Ana Ekrana Ekle"yi seç.':'Tarayıcının sağ üstündeki üç noktaya dokun, "Ana ekrana ekle" ya da "Uygulamayı yükle"yi seç.'});
const R=V.rampa,D={acik:'Rampalar açık',dikkat:'Rampalarda dikkat',buzlu:'Rampalar buzlu'};
if(R.tarih===bugun&&D[R.durum]){const e=$('#rampa');e.hidden=false;e.className=R.durum;e.textContent=D[R.durum];const m=document.createElement('small');m.textContent='Saat '+R.saat+' itibarıyla. Resmî uyarı değildir, hava değişebilir.';e.append(m)}
const kz=t=>t.toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i');
$('#ara').addEventListener('input',e=>{const q=kz(e.target.value.trim());let n=0;$('#menu').hidden=!!q;
document.querySelectorAll('main section:not(#rampa)').forEach(s=>{const bas=kz(s.querySelector('h2').textContent+(s.id=='iste'?' '+$('#ii').textContent:s.id=='sorun'?' '+$('#tur').textContent:'')).includes(q);let v=0;s.querySelectorAll('.r').forEach(r=>{const u=!q||bas||kz(r.textContent).includes(q);r.hidden=!u;if(u)v++});const g=!q||bas||v>0;s.hidden=!g;if(g)n++});
$('#yok').textContent=q&&!n?'Bulamadık. WhatsApp\'tan yaz, biz bulalım: 0539 412 97 45':''});

document.querySelectorAll('.gl').forEach(a=>a.onclick=()=>{document.querySelector('#gizlilik').open=true});if(location.hash==='#gizlilik')document.querySelector('#gizlilik').open=true;
