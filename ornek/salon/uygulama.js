// İşletmeye göre yalnızca bu bölüm değişir. whatsapp boşsa sayfa örnek olarak çalışır.
const S={ad:'Salon Tarçın',whatsapp:'',harita:'',
hizmet:[['Saç kesimi','Yıkama dahil',450],['Fön','Kısa ve orta saç',250],['Dip boya','Boya dahil',1100],['Tüm boya','Saç boyuna göre değişebilir',1900],['Keratin bakım','Yaklaşık 2 saat',2200],['Manikür','Kalıcı oje dahil',500]],
saat:[null,['09.30','19.30'],['09.30','19.30'],['09.30','19.30'],['09.30','19.30'],['09.30','20.30'],['09.00','20.30']],randevu:['10.00','11.30','13.00','14.30','16.00','17.30','19.00']};
const $=s=>document.querySelector(s),G=['Pazar','Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi'],dk=x=>{const[a,b]=x.split('.');return a*60+ +b};
const n=new Date(new Date().toLocaleString('en-US',{timeZone:'Europe/Istanbul'})),sd=n.getHours()*60+n.getMinutes(),bg=S.saat[n.getDay()],ac=bg&&sd>=dk(bg[0])&&sd<dk(bg[1]);
$('#ac').textContent=ac?'Şu an açık, '+bg[1]+"'a kadar":bg&&sd<dk(bg[0])?'Bugün '+bg[0]+"'da açılıyor":'Şu an kapalı';$('#ac').classList.toggle('k',!ac);
$('#l').innerHTML=S.hizmet.map((h,i)=>`<label class="s"><input type="checkbox" value="${i}"><span>${h[0]}<small>${h[1]}</small></span><b>${h[2].toLocaleString('tr')} TL</b></label>`).join('');
const gun=[];for(let i=0;gun.length<4;i++){const d=new Date(n);d.setDate(n.getDate()+i);const s=S.saat[d.getDay()];if(s&&(i||sd<dk('17.30')))gun.push([d,i])}
const ga=([d,i])=>i==0?'Bugün':i==1?'Yarın':G[d.getDay()].replace('Cumartesi','C.tesi').replace('Pazartesi','P.tesi').replace('Çarşamba','Çarş.').replace('Perşembe','Perş.');
$('#g').innerHTML=gun.map((x,i)=>`<label><input type="radio" name="g" value="${i}"><span>${ga(x)}</span></label>`).join('');
$('#sa').innerHTML=S.randevu.map(x=>`<label><input type="radio" name="s" value="${x}"><span>${x}</span></label>`).join('');
$('#g').addEventListener('change',e=>{const[d,i]=gun[e.target.value];document.querySelectorAll('[name=s]').forEach(r=>{r.disabled=!i&&dk(r.value)<=sd+30;if(r.disabled)r.checked=false})});
const sec=()=>[...document.querySelectorAll('#l input:checked')].map(x=>S.hizmet[x.value]);
document.addEventListener('change',()=>{$('#tp').textContent=sec().reduce((a,h)=>a+h[2],0).toLocaleString('tr')+' TL';$('#h').textContent='';$('#m').hidden=true});
$('#go').addEventListener('click',()=>{const h=sec(),g=$('[name=g]:checked'),s=$('[name=s]:checked');if(!h.length||!g||!s)return $('#h').textContent=!h.length?'Önce bir işlem seç.':!g?'Gününü seç.':'Saatini seç.';
const d=gun[g.value][0],t='Merhaba, randevu almak istiyorum.\n\n'+h.map(x=>'- '+x[0]).join('\n')+'\n\n'+d.getDate()+' '+d.toLocaleString('tr',{month:'long'})+' '+G[d.getDay()]+', saat '+s.value+'\nToplam: '+$('#tp').textContent;
if(S.whatsapp)return location.href='https://wa.me/'+S.whatsapp+'?text='+encodeURIComponent(t);
const m=$('#m');m.textContent=t;const b=document.createElement('b');b.textContent="Gerçek sayfada bu mesaj salonun WhatsApp'ına gider:";m.prepend(b);m.hidden=false;m.scrollIntoView({block:'nearest'})});
$('#st').innerHTML=[1,2,3,4,5,6,0].map(i=>`<tr class="${i==n.getDay()?'b':''}"><th scope="row">${G[i]}</th><td>${S.saat[i]?S.saat[i].join(' - '):'Kapalı'}</td></tr>`).join('');
$('#yt').addEventListener('click',e=>{if(S.harita)return;e.preventDefault();$('#yt').textContent='Gerçek sayfada harita açılır'});if(S.harita)$('#yt').href=S.harita;
