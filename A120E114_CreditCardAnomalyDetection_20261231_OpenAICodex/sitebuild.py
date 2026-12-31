from pathlib import Path
import csv,json
from models import models
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==30
for r in rows:
 assert int(r['TP'])+int(r['FN'])==98 and int(r['FP'])+int(r['TN'])==56863
Path('docs').mkdir(exist_ok=True)
app="""import gradio as gr

def compare(name):
    data=[r for r in rows if r['Model']==name]
    return [[r[k] for k in list(r)[1:]] for r in data]

demo=gr.Interface(compare,gr.Dropdown(choices=list(dict.fromkeys(r['Model'] for r in rows)),label='選擇模型',value='RandomForestClassifier'),
    gr.Dataframe(headers=list(rows[0])[1:],label='測試結果'),title='信用卡異常偵測',description='比較原始資料、SMOTE 與 ADASYN。TP 是抓到的異常，FP 是誤報，FN 是漏報。')
demo.launch()
"""
Path('app.py').write_text("import csv\nrows=list(csv.DictReader(open('results.csv')))\n"+app,encoding='utf8')
from html import escape
lite = """<gradio-lite>
<gradio-lite-requirements>
huggingface-hub==0.34.4
</gradio-lite-requirements>
<gradio-lite-code>
""" + escape("rows="+repr(rows)+chr(10)+app) + """
</gradio-lite-code>
</gradio-lite>"""
Path('docs/gradio.html').write_text("""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>模型比較 | 信用卡異常偵測</title>
<style>body{margin:4% auto;width:94%;max-width:1120px;background:#f3f6fa;color:#14324b;font:16px/1.6 system-ui}main{padding:4%;background:white;border-radius:18px}a{color:#007368}select,button{padding:10px;max-width:100%;font:inherit;border:1px solid #bdcedb;border-radius:8px}button{background:#13526b;color:white;cursor:pointer}table{border-collapse:collapse;width:100%;white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:12px;border-bottom:1px solid #dde6ee}th{background:#d8e9ef}tr.best{background:#d8f6ec}td:first-child,th:first-child{text-align:left}gradio-lite:not(:defined){display:none}</style>
<main><a href="index.html">← 全部 30 組結果</a><h1>信用卡異常偵測</h1>
<label>比較模型　<select id="model"></select></label>
<p id="note" aria-live="polite"></p><div style="overflow:auto"><table><thead><tr><th>訓練組<th>抓到<th>誤報<th>漏報<th>正常判對<th>精確率<th>召回率<th>F1<th>AP</thead><tbody id="scores"></tbody></table></div>
<p>以 56,961 筆交易測試，其中 98 筆為異常。綠色標示此模型 F1 最高的組別。</p>
<button id="start">載入 Gradio Lite 介面</button> <span id="status">需要網路，首次載入較久。上方比較表可直接操作。</span></main>
<template id="lite">"""+lite+"""</template>
<script>
const data="""+json.dumps(rows)+""";
const pick=document.querySelector('#model');
for(const name of new Set(data.map(r=>r.Model)))pick.add(new Option(name,name));
pick.value='RandomForestClassifier';
function draw(){
 const group=data.filter(r=>r.Model===pick.value);
 const best=group.reduce((a,b)=>+a.F1>=+b.F1?a:b);
 document.querySelector('#note').textContent=best.Group+' 組 F1 最高，抓到 '+best.TP+' 筆異常，誤報 '+best.FP+' 筆。';
 document.querySelector('#scores').innerHTML=group.map(r=>'<tr class="'+(r===best?'best':'')+'">'+Object.values(r).slice(1).map((v,i)=>'<td>'+(i>=5?Number(v).toFixed(4):v)+'</td>').join('')+'</tr>').join('');
}
pick.onchange=draw;draw();
document.querySelector('#start').onclick=async function(){
 this.disabled=true;
 const msg=document.querySelector('#status');
 msg.textContent='正在下載 Gradio Lite…';
 const css=document.createElement('link');css.rel='stylesheet';css.href='https://cdn.jsdelivr.net/npm/@gradio/lite/dist/lite.css';document.head.append(css);
 try{
 document.body.append(document.querySelector('#lite').content.cloneNode(true));
 await import('https://cdn.jsdelivr.net/npm/@gradio/lite/dist/lite.js');
 msg.textContent='下方介面需另行啟動 Python。若載入失敗，仍可使用上方比較表。';
 }catch(e){msg.textContent='下載失敗，請直接使用上方比較表。';}
};
</script></html>""",encoding="utf8")
Path('docs/index.html').write_text("""<!doctype html><html lang="zh-Hant"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>信用卡異常偵測</title>
<style>body{background:#f3f6fa;color:#15314c;margin:5% auto;width:92%;max-width:1140px;font:16px/1.6 system-ui}header{background:#102f49;color:white;padding:4%;border-radius:18px}small,a{color:#56e0c6;letter-spacing:2px}h1{margin:.3em 0;font-size:clamp(26px,5vw,48px)}select{padding:10px;border:1px solid #bdcedb;border-radius:8px;font:inherit;margin:16px 6px}div{overflow:auto}table{width:100%;border-collapse:collapse;background:white;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:12px;border-bottom:1px solid #dde6ee}th{background:#d8e9ef}td:first-child,th:first-child{text-align:left}tr:hover{background:#ebfaf6}b{color:#007563}</style>
<header><small>A120E114　 /　2026.12.31</small><h1>信用卡異常偵測</h1>56,961 筆測試交易　·　98 筆異常　·　30 組實驗　 <a href="gradio.html">開啟 Gradio ↗</a></header>
<label>訓練資料<select id=g><option value="">全部</option><option>Original</option><option>SMOTE</option><option>ADASYN</option></select></label>
<label>排序<select id=k><option>F1</option><option>AP</option><option>Recall</option><option>Precision</option><option value=FP>誤報最少</option></select></label>
<p id=summary></p><div><table><thead><tr><th>模型<th>訓練組<th>抓到<th>誤報<th>漏報<th>正常判對<th>精確率<th>召回率<th>F1<th>AP</thead><tbody id=t></tbody></table></div>
<p>分數門檻為 0.5。F1 綜合精確率與召回率，AP 衡量不同門檻下的排序表現。色條表示 F1。資料僅供課堂實驗。</p>
<script>const rows="""+json.dumps(rows)+""";
function render(){
let a=rows.filter(r=>!g.value||g.value===r.Group).sort((x,y)=>(y[k.value]-x[k.value])*(k.value==='FP'?-1:1)),r=a[0];
summary.innerHTML='<b>'+r.Model+' · '+r.Group+'</b> 排名第一，抓到 '+r.TP+' 筆異常，需複查 '+(+r.TP + +r.FP)+' 筆交易。';
t.innerHTML=a.map(r=>'<tr>'+Object.values(r).map((v,i)=>'<td '+(i===8?'style="background:linear-gradient(90deg,#a7e9db '+100*v+'%,transparent 0)"':'')+'>'+(i>=6?Number(v).toFixed(3):v)+'</td>').join('')+'</tr>').join('')}
g.onchange=k.onchange=render;render()</script></html>""",encoding='utf8')
