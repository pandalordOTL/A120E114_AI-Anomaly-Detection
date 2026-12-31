from zipfile import ZipFile,ZIP_DEFLATED
from xml.sax.saxutils import escape
from pathlib import Path
import csv,re
from models import models
rows=list(csv.DictReader(open("results.csv")))
assert len(rows)==30
def best(key,group=rows):return max(group,key=lambda r:float(r[key]))
def label(r):return r['Model'].replace('Classifier','')+' / '+r['Group']
def stat(r):return f"抓到 {r['TP']} 筆，漏掉 {r['FN']} 筆，誤報 {r['FP']} 筆。"
f=best('F1');a=best('AP');h=best('Recall')
intro=[
('信用卡異常偵測','10 種演算法 × 3 種訓練資料','A120E114　｜　2026 年 12 月 31 日','研究問題：增加異常樣本後，能否減少漏報，又不增加太多誤報？'),
('全部判為正常也有 99.83% 準確率','284,807 筆交易中只有 492 筆異常。','如果一律放行，正常交易都會答對，卻會漏掉所有異常。','因此我們同時看抓到幾筆，以及要多檢查幾筆。'),
('哪些資料用來預測？','Time 與 Amount 分別記錄交易時間和金額。','另外使用 V1 到 V28，合計 30 個特徵。','Class 是正確答案。訓練時用它學習，預測時不能偷看。'),
('保留 56,961 筆做共同測試','分層隨機切分，種子設為 42。訓練集有 394 筆異常。','測試集保留 98 筆異常與 56,863 筆正常交易。','標準化只用訓練資料的平均值和標準差。'),
('三種訓練方式','Original 保留 227,452 筆正常與 394 筆異常。','SMOTE 從五個異常近鄰中選一個，在兩點之間合成樣本。','ADASYN 讓附近正常交易較多的異常點有更高機會被選中。'),
('合成資料的限制','兩種方法都新增 227,058 筆，使兩類數量相同。','合成點源自既有交易，無法代表所有未來可能發生的詐騙。','測試集保留原始比例，避免在合成資料上評分。'),
('如何解讀警示？','精確率：系統發出的警示中，有多少真的異常？','召回率：真正異常的交易中，有多少被抓到？','分數達 0.5 就發出警示。各組分數沒有另做機率校準。'),
('如何比較模型？','F1 是精確率與召回率的調和平均，任一項低都會拉低分數。','AP 是平均精確率，依召回率增量加權各門檻下的精確率。','用 NumPy 自行實作，樹模型按訓練資料分位數切分。')]
slides=[(*item,None) for item in intro]
for i,(expr,desc) in enumerate(models):
 group=rows[i::10]
 title=label(group[0]).split(' /')[0]
 slides.append((title,desc,'三組 F1 比較，長條越長越好。','本模型最高 F1 出現在 '+best('F1',group)['Group']+' 組。',[(r['Group'],float(r['F1'])) for r in group]))
 slides.append((title+' 的警示量',*[r['Group']+'　'+stat(r) for r in group],None))
 slides.append((title+' 的排序表現','AP 衡量把異常交易排在前面的能力。','固定門檻的最佳組別與排序最佳組別可能不同。','本模型的最高 AP 為 '+best('AP',group)['AP']+'。',[(r['Group'],float(r['AP'])) for r in group]))
end=[
('F1 最高的組合',label(f),stat(f),f"精確率 {float(f['Precision']):.2%}，召回率 {float(f['Recall']):.2%}，F1 為 {f['F1']}。"),
('若優先減少漏報',label(h),stat(h),f"這組需要複查 {int(h['TP'])+int(h['FP']):,} 筆。實際採用前要先評估人力。"),
('若只能優先檢查高分交易',label(a),f"這組 AP 為 {a['AP']}，是本次實驗最高值。",'下一步可比較每天前 100 筆警示中有多少異常。'),
('隨機森林的取捨','原始組抓到 79 筆，誤報 5 筆。','SMOTE 組抓到 85 筆，誤報 381 筆。','多抓到 6 筆的同時，誤報多了 376 筆。'),
('結論與下一步','這次比較顯示，增加異常訓練資料可能同時增加誤報。','只做一次隨機切分，結果也可能受重複交易影響。','後續可用驗證集選門檻，再以較晚發生的交易獨立測試。')]
slides += [(*item,None) for item in end]
base='http://schemas.openxmlformats.org/'
R=base+'officeDocument/2006/relationships'
def rel(items):
 return '<Relationships xmlns="'+base+'package/2006/relationships">'+''.join(f'<Relationship Id="rId{i}" Type="{R}/{k}" Target="{v}"/>' for i,k,v in items)+'</Relationships>'
def types(items):
 return '<Types xmlns="'+base+'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+''.join(f'<Override PartName="/{k}" ContentType="application/vnd.openxmlformats-officedocument.{v}+xml"/>' for k,v in items)+'</Types>'
with ZipFile('Report.docx','w',ZIP_DEFLATED) as z:
 z.writestr('_rels/.rels',rel([(1,'officeDocument','word/document.xml')]))
 z.writestr('[Content_Types].xml',types([('word/document.xml','wordprocessingml.document.main')]))
 paras=[]
 def para(t,size=24,color='213C51',br=False):
  paras.append(f'<w:p><w:pPr>'+('<w:pageBreakBefore/>' if br else '')+f'<w:spacing w:after="180" w:line="390"/></w:pPr><w:r><w:rPr><w:rFonts w:eastAsia="Microsoft JhengHei"/><w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr><w:t>{escape(t)}</w:t></w:r></w:p>')
 for i,(title,*body) in enumerate(intro+end):
  para(title,38 if i==0 else 30,'007568',i in [4,8])
  para(' '.join(body))
 para('附錄　各演算法的最高 F1',34,'007568',True)
 for i,(_,desc) in enumerate(models):
  r=best('F1',rows[i::10]);para(label(r)+'　'+r['F1'],25,'007568');para(desc,22)
 z.writestr('word/document.xml',f'<w:document xmlns:w="{base}wordprocessingml/2006/main"><w:body>'+''.join(paras)+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="950" w:bottom="950" w:left="1150" w:right="1150"/></w:sectPr></w:body></w:document>')
ns=f'xmlns:p="{base}presentationml/2006/main" xmlns:a="{base}drawingml/2006/main" xmlns:r="{R}"'
root='<p:nvGrpSpPr><p:cNvPr id="1" name="Group"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
def box(x,y,w,h,t='',size=20,color='14314B',fill=None):
 global sid
 sid+=1
 shade=f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
 return f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Box {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{int(x*12700)}" y="{int(y*12700)}"/><a:ext cx="{max(1,int(w*12700))}" cy="{int(h*12700)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{shade}<a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr anchor="ctr" lIns="0" rIns="0" tIns="0" bIns="0"/><a:lstStyle/><a:p><a:r><a:rPr lang="zh-TW" sz="{size*100}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Calibri"/><a:ea typeface="Microsoft JhengHei"/></a:rPr><a:t>{escape(t)}</a:t></a:r></a:p></p:txBody></p:sp>'
with ZipFile('Presentation.pptx','w',ZIP_DEFLATED) as z:
 put=z.writestr
 put('_rels/.rels',rel([(1,'officeDocument','ppt/presentation.xml')]))
 files=[('ppt/presentation.xml','presentation.main'),('ppt/slideMasters/slideMaster1.xml','slideMaster'),('ppt/slideLayouts/slideLayout1.xml','slideLayout')]
 theme=next(Path('C:/Program Files/Microsoft Office/root/Office16').glob('*/PREVIEWTEMPLATE.POTX'))
 put('ppt/theme/theme1.xml',ZipFile(theme).read('ppt/theme/theme1.xml'))
 put('ppt/slideMasters/slideMaster1.xml',f'<p:sldMaster {ns}><p:cSld><p:spTree>{root}</p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
 put('ppt/slideMasters/_rels/slideMaster1.xml.rels',rel([(1,'slideLayout','../slideLayouts/slideLayout1.xml'),(2,'theme','../theme/theme1.xml')]))
 put('ppt/slideLayouts/slideLayout1.xml',f'<p:sldLayout {ns} type="blank"><p:cSld name="Blank"><p:spTree>{root}</p:spTree></p:cSld></p:sldLayout>')
 put('ppt/slideLayouts/_rels/slideLayout1.xml.rels',rel([(1,'slideMaster','../slideMasters/slideMaster1.xml')]))
 links=[(1,'slideMaster','slideMasters/slideMaster1.xml')]
 ids=''
 for n,(title,b,c,d,bars) in enumerate(slides,1):
  sid=1
  dark=n in [1,39,43]
  ink='FFFFFF' if dark else '13334C'
  teal='52E1C2' if dark else '007868'
  shapes=box(0,0,960,540,fill='102E48' if dark else 'F4F8FA')+box(52,30,860,28,f'A120E114     /     CREDIT CARD ANALYSIS                                      {n:02}    /    {len(slides)}',15,teal)+box(52,72,865,62,title,32,ink)+box(52,143,74,5,fill=teal)
  for j,t in enumerate([b,c,d]):
   y=160+j*(53 if bars else 102)
   shapes+=box(52,y,35,55 if bars else 90,'0'+str(j+1),15,teal)+box(98,y,820,55 if bars else 90,t,18 if bars else 20,ink)
  for j,(k,v) in enumerate(bars or []):
   y=333+54*j
   shapes+=box(52,y,120,32,k,17)+box(178,y+6,592,20,fill='DCE7EC')+box(178,y+6,592*v,20,fill='008B79' if v==max(x[1] for x in bars) else '5386A5')+box(790,y,120,32,f'{v:.4f}',18)
  put(f'ppt/slides/slide{n}.xml',f'<p:sld {ns}><p:cSld><p:spTree>{root}{shapes}</p:spTree></p:cSld></p:sld>')
  put(f'ppt/slides/_rels/slide{n}.xml.rels',rel([(1,'slideLayout','../slideLayouts/slideLayout1.xml')]))
  files.append((f'ppt/slides/slide{n}.xml','slide'))
  links.append((n+1,'slide',f'slides/slide{n}.xml'))
  ids+=f'<p:sldId id="{255+n}" r:id="rId{n+1}"/>'
 put('ppt/presentation.xml',f'<p:presentation {ns}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>{ids}</p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
 put('ppt/_rels/presentation.xml.rels',rel(links))
 put('[Content_Types].xml',types([(k,'presentationml.'+v) for k,v in files]+[('ppt/theme/theme1.xml','theme')]))
