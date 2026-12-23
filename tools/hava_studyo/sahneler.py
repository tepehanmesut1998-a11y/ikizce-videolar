"""v3 stüdyosundaki büyük ekranın hareketli sahneleri. Sunucu neyi anlatıyorsa ekranda o canlanır.
sahne_html(veri) -> (ekran içeriği HTML, JS). JS: window.sahne(ad, u, t)  (u: sahnenin başından beri saniye)."""
import os, base64
R = os.path.dirname(os.path.abspath(__file__))
LOGO = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(R, '..', 'kanal_logo.jpg'), 'rb').read()).decode()

def bulut(i, w, top, op=1, renk='#FFFFFF'):
    return (f'<svg class="bl{i}" style="position:absolute;top:{top}px;left:0;width:{w}px;opacity:{op}" viewBox="0 0 120 64">'
            f'<path d="M20 60h80a22 22 0 0 0 0-44a30 30 0 0 0-56-8a22 22 0 0 0-24 52z" fill="{renk}"/></svg>')

def sahne_html(v):
    yild = ''.join(f'<i class="yz" style="left:{(37*k)%460+8}px;top:{(53*k)%360+20}px;width:{3+k%3}px;height:{3+k%3}px"></i>' for k in range(26))
    kristal = ''.join(f'<span class="kr" style="left:{(61*k)%440+10}px;top:{(89*k)%700+40}px;font-size:{22+(k%4)*8}px">❄</span>' for k in range(16))
    html = f'''<style>
.sc{{position:absolute;inset:0;opacity:0;overflow:hidden}}
.yz{{position:absolute;border-radius:50%;background:#fff;box-shadow:0 0 6px #fff}}
.kr{{position:absolute;color:#DFF3FF;text-shadow:0 0 8px #9FD8FF}}
.etk{{position:absolute;left:0;right:0;text-align:center;font-family:Anton;color:#fff;text-shadow:0 4px 14px rgba(0,0,0,.55)}}
.alt{{position:absolute;left:0;right:0;text-align:center;font-family:Inter;font-weight:800;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.6)}}
</style>
<div class="sc" id="sc_giris" style="background:radial-gradient(circle at 50% 40%,#1F4E9A,#0B1D45)">
 <img id="g_logo" src="{LOGO}" style="position:absolute;left:62px;top:170px;width:360px;border-radius:26px;box-shadow:0 10px 40px rgba(0,0,0,.5)">
 <div class="etk" style="top:560px;font-size:64px">HAVA DURUMU</div>
 <div class="alt" style="top:650px;font-size:30px">{v['tarih']}</div></div>
<div class="sc" id="sc_gece" style="background:linear-gradient(180deg,#060E2E 0%,#13285E 60%,#22427F 100%)">{yild}
 <div id="ay" style="position:absolute;left:300px;top:60px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle at 38% 38%,#FFFBE6,#E4DCB0);box-shadow:0 0 60px 18px rgba(255,248,210,.35)"></div>
 {bulut('a', 260, 150, .85, '#9FB2D6')}{bulut('b', 200, 250, .7, '#7F93BC')}{bulut('c', 300, 330, .55, '#5E739E')}
 <div class="alt" style="top:470px;font-size:32px;letter-spacing:2px">BU GECE</div>
 <div class="etk" style="top:510px;font-size:76px">İKİZCE</div>
 <div class="etk" id="g_der" style="top:590px;font-size:200px;line-height:1">{v['ik_gece']}°</div>
 <div class="alt" style="top:800px;font-size:30px">Parçalı bulutlu</div></div>
<div class="sc" id="sc_malatya" style="background:linear-gradient(180deg,#14275A 0%,#3F5E9A 70%,#8FA9D4 100%)">{kristal}
 <div id="buz" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 120%,rgba(220,240,255,.55),transparent 60%)"></div>
 <div style="position:absolute;left:66px;top:110px;width:70px;height:520px;border-radius:35px;background:rgba(255,255,255,.9);box-shadow:0 8px 24px rgba(0,0,0,.4)">
  <div id="cıva" style="position:absolute;left:20px;bottom:40px;width:30px;border-radius:15px;background:linear-gradient(#5FB4FF,#1A5FB4)"></div>
  <div style="position:absolute;left:-14px;bottom:-30px;width:98px;height:98px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#7EC8FF,#1A5FB4);border:6px solid rgba(255,255,255,.9)"></div></div>
 <div class="alt" style="top:150px;left:150px;font-size:30px;text-align:center">SABAHA KARŞI</div>
 <div class="etk" id="m_der" style="top:200px;left:150px;font-size:200px;line-height:1">−1°</div>
 <div class="etk" style="top:600px;left:150px;font-size:70px">MALATYA</div>
 <div class="alt" style="top:690px;left:150px;font-size:30px">merkez</div>
 <div class="alt" style="top:780px;font-size:30px">Don ve buzlanma riski</div></div>
<div class="sc" id="sc_yarin" style="background:linear-gradient(180deg,#2F7FD8 0%,#73B4EE 55%,#BFE0FA 100%)">
 <div id="gunes" style="position:absolute;left:40px;top:40px;width:200px;height:200px">
  <svg viewBox="0 0 200 200" width="200" height="200">{''.join(f'<rect x="96" y="4" width="8" height="34" rx="4" fill="#FFD24A" transform="rotate({a} 100 100)"/>' for a in range(0,360,30))}
  <circle cx="100" cy="100" r="54" fill="#FFC531"/><circle cx="88" cy="86" r="26" fill="#FFE68A" opacity=".7"/></svg></div>
 {bulut('d', 280, 120, 1)}{bulut('e', 200, 230, .9)}
 <div class="alt" style="top:360px;font-size:32px;letter-spacing:2px;color:#0B2A55;text-shadow:none">YARIN GÜNDÜZ</div>
 <div id="y1" style="position:absolute;left:30px;right:30px;top:420px;height:150px;border-radius:20px;background:rgba(10,40,90,.85);display:flex;align-items:center;justify-content:space-between;padding:0 30px">
  <span style="font-family:Anton;font-size:60px;color:#fff">İKİZCE</span><span style="font-family:Anton;font-size:110px;color:#FFD24A">{v['ik_yarin']}°</span></div>
 <div id="y2" style="position:absolute;left:30px;right:30px;top:590px;height:150px;border-radius:20px;background:rgba(10,40,90,.85);display:flex;align-items:center;justify-content:space-between;padding:0 30px">
  <span style="font-family:Anton;font-size:56px;color:#fff">MALATYA</span><span style="font-family:Anton;font-size:110px;color:#FFD24A">{v['ma_yarin']}°</span></div>
 <div class="alt" style="top:770px;font-size:30px;color:#0B2A55;text-shadow:none">Parçalı bulutlu</div></div>
<div class="sc" id="sc_uyari" style="background:linear-gradient(180deg,#5D6B80 0%,#8592A6 45%,#2C3442 46%,#1C222C 100%)">
 <svg id="yol" style="position:absolute;left:0;top:395px" width="484" height="465" viewBox="0 0 484 465"><path d="M222 0H262L484 465H0Z" fill="#2A313C"/>
  <g id="serit">{''.join(f'<rect x="238" y="{k*60}" width="8" height="30" fill="#E8EEF6"/>' for k in range(9))}</g>
  <path d="M222 0L0 465" stroke="#BFE6FF" stroke-width="5" opacity=".6"/><path d="M262 0L484 465" stroke="#BFE6FF" stroke-width="5" opacity=".6"/></svg>
 <div id="parilti" style="position:absolute;left:0;right:0;top:560px;height:300px;background:repeating-linear-gradient(115deg,rgba(220,245,255,0) 0 30px,rgba(220,245,255,.35) 30px 34px)"></div>
 <div id="sis1" style="position:absolute;left:-200px;top:250px;width:900px;height:260px;background:radial-gradient(ellipse,rgba(235,240,248,.85),transparent 65%)"></div>
 <div id="sis2" style="position:absolute;left:-300px;top:380px;width:1000px;height:300px;background:radial-gradient(ellipse,rgba(235,240,248,.7),transparent 65%)"></div>
 <div id="u_kutu" style="position:absolute;left:24px;right:24px;top:70px;background:#D7141A;border-radius:14px;padding:16px 10px;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.5)">
  <div style="font-size:54px">⚠️</div><div style="font-family:Anton;font-size:54px;color:#fff;line-height:1.1">PUS • SİS<br>BUZLANMA • DON</div>
  <div style="font-family:Inter;font-weight:800;font-size:26px;color:#fff;margin-top:8px">Sabah saatleri · Sürücüler dikkat</div></div></div>
<div class="sc" id="sc_kapanis" style="background:radial-gradient(circle at 50% 40%,#1F4E9A,#0B1D45)">
 <img src="{LOGO}" style="position:absolute;left:62px;top:200px;width:360px;border-radius:26px">
 <div class="etk" style="top:600px;font-size:60px">İYİ AKŞAMLAR</div>
 <div class="alt" style="top:690px;font-size:28px">@ikizce_hizmet_merkezi</div></div>'''
    js = '''
window.sahne=function(ad,u,t){
 document.querySelectorAll('.sc').forEach(s=>{s.style.opacity = (s.id==='sc_'+ad) ? Math.min(1,u/.35) : 0;});
 const q=s=>document.querySelector(s), sn=Math.sin;
 const dr=(sel,sp,w,off)=>{const e=q(sel); if(e) e.style.transform=`translateX(${((t*sp+off)%(484+w))-w}px)`};
 if(ad==='giris'){ const l=q('#g_logo'); l.style.transform=`scale(${.9+.1*Math.min(1,u/.6)+.015*sn(t*2)})`; }
 if(ad==='gece'){ document.querySelectorAll('.yz').forEach((y,k)=>y.style.opacity=.35+.65*Math.abs(sn(t*1.7+k*1.3)));
   dr('.bla',18,260,40); dr('.blb',12,200,300); dr('.blc',8,300,150);
   q('#ay').style.transform=`translateY(${sn(t*.8)*6}px)`; q('#g_der').style.transform=`scale(${Math.min(1,.6+u*1.2)})`; }
 if(ad==='malatya'){ const p=Math.min(1,u/2.2); const h=290-110*p; q('#cıva').style.height=h+'px';
   const d=Math.round(1-2*p); q('#m_der').textContent=(d<0?'−':'')+Math.abs(d)+'°';
   document.querySelectorAll('.kr').forEach((k,i)=>{k.style.opacity=Math.min(1,u*1.5)*(.4+.6*Math.abs(sn(t*1.2+i)));k.style.transform=`rotate(${t*20+i*30}deg)`});
   q('#buz').style.opacity=Math.min(1,u/1.5); }
 if(ad==='yarin'){ q('#gunes svg').style.transform=`rotate(${t*25}deg)`; dr('.bld',22,280,100); dr('.ble',15,200,350);
   const a=Math.max(0,Math.min(1,(u-.2)/.5)), b=Math.max(0,Math.min(1,(u-.6)/.5));
   q('#y1').style.transform=`translateX(${(1-a)*-520}px)`; q('#y2').style.transform=`translateX(${(1-b)*520}px)`; }
 if(ad==='uyari'){ q('#serit').style.transform=`translateY(${(t*120)%60}px)`;
   q('#sis1').style.transform=`translateX(${sn(t*.5)*80}px)`; q('#sis2').style.transform=`translateX(${-sn(t*.4)*90}px)`;
   q('#parilti').style.opacity=.4+.6*Math.abs(sn(t*3)); q('#u_kutu').style.transform=`scale(${1+.03*Math.max(0,sn(t*6))})`; }
};'''
    return html, js
