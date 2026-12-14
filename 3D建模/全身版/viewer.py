from pathlib import Path
import json,base64,cv2,os
os.chdir(Path(__file__).resolve().parent)
frames=[]
for i in range(48):
 a=cv2.imread(f'orbit/{i:02d}.png',-1)
 assert a.shape==(1120,680,4)
 a[:,:,:3]=cv2.bilateralFilter(a[:,:,:3],9,50,4)
 frames.append('data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',a,[cv2.IMWRITE_WEBP_QUALITY,92])[1]).decode())
Path("苏苏360.html").write_text("""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>苏苏 · 360°</title>
<style>
*{box-sizing:border-box}body{margin:0;background:linear-gradient(#cbdcf5,#f6faff);color:#1e385e;font:15px system-ui;display:grid;height:100dvh;grid-template-rows:auto 1fr auto}header,footer{display:flex;align-items:center;justify-content:center;gap:12px;padding:12px;flex-wrap:wrap}header{justify-content:space-between;width:min(100%,800px);margin:auto}b{letter-spacing:3px;font-size:21px}b:after{content:"";display:block;background:#f6ae32;height:3px;width:42px;margin-top:4px}main{position:relative;overflow:hidden;touch-action:none;cursor:grab}main:active{cursor:grabbing}img{width:100%;height:100%;object-fit:contain;position:absolute;inset:0;pointer-events:none;user-select:none}button{background:#ffffffaa;border:1px solid #bfd1e9;color:inherit;border-radius:20px;padding:8px 16px;cursor:pointer;font:inherit}button:hover,button[aria-pressed=true]{color:white;background:#234274}input{width:min(78vw,430px);accent-color:#264c82}section{display:flex;align-items:center;justify-content:center;gap:12px;width:100%}output{width:58px;text-align:right;font-variant-numeric:tabular-nums}footer{gap:8px}small{font-size:13px}
</style>
<header><b>SUSU</b><small>左右拖动旋转 · 放大后上下拖动</small></header>
<main><img alt="苏苏全身模型"></main>
<footer><section><input aria-label="旋转角度" type="range" min="0" max="47" value="0"><output>0°</output></section>
<button id="play">自动旋转</button><button data-i="0">正面</button><button data-i="12">侧面</button><button data-i="24">背面</button><button data-i="36">另一侧</button><button id="zoom">放大</button></footer>
<script>
const frames="""+json.dumps(frames)+""";
const el=s=>document.querySelector(s), img=el('img'),area=el('main'),slider=el('input'),play=el('#play'),zoom=el('#zoom');
let index=0,timer=null,scale=1,y=0,start=null;
function show(i){index=(i%48+48)%48;img.src=frames[index];slider.value=index;el('output').value=index*7.5+'°';img.style.transform='translateY('+y+'px) scale('+scale+')'}
function stop(){clearInterval(timer);timer=null;play.textContent='自动旋转';play.setAttribute('aria-pressed','false')}
play.onclick=()=>{if(timer)return stop();timer=setInterval(()=>show(index+1),125);play.textContent='暂停';play.setAttribute('aria-pressed','true')};
zoom.onclick=()=>{scale=scale===1?1.85:1;y=0;zoom.textContent=scale===1?'放大':'还原';show(index)};
slider.oninput=()=>{stop();show(+slider.value)};
document.querySelectorAll('[data-i]').forEach(btn=>btn.onclick=()=>{stop();show(+btn.dataset.i)});
area.onpointerdown=e=>{stop();area.setPointerCapture(e.pointerId);start=[e.clientX,e.clientY,index,y]};
area.onpointermove=e=>{if(!start)return;let lim=(scale-1)*area.clientHeight/2;y=Math.max(-lim,Math.min(lim,start[3]+e.clientY-start[1]));show(start[2]+Math.round((start[0]-e.clientX)/Math.min(16,area.clientWidth/32)))};
area.onlostpointercapture=()=>start=null;
document.onkeydown=e=>{if(e.target===slider)return;if(['ArrowLeft','ArrowRight'].includes(e.key)){stop();show(index+(e.key==='ArrowLeft'?-1:1))}};
show(0)
</script></html>""",encoding='utf8')
