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
# Word report. All tables and bar lengths remain editable in Word.
W=base+'wordprocessingml/2006/main'
navy,teal,gray='153451','00776D','52677B'
body=[]
def text(t,size=23,color=navy,bold=False,after=125,before=0,align='left',br=False,style='Normal'):
 return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>'+('<w:pageBreakBefore/>' if br else '')+f'<w:spacing w:before="{before}" w:after="{after}" w:line="{int(size*15.5)}" w:lineRule="exact"/><w:jc w:val="{align}"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft JhengHei"/>'+('<w:b/>' if bold else '')+f'<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">{escape(str(t))}</w:t></w:r></w:p>'
def p(*args,**kw):body.append(text(*args,**kw))
def sub(t):p(t,28,teal,True,100,200,style='Heading2')
def page(n,t):
 p(f'信用卡異常偵測     /     A120E114                                       第 {n:02} 節',19,teal,True,170,br=True)
 p(t,40,navy,True,230,style='Heading1')
def table(data,widths,size=21,highlight=(),heat=False,pad=68,bar=False):
 assert sum(widths)==9600
 xml='<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar>'+''.join(f'<w:{k} w:w="{pad if k in ["top","bottom"] else 80}" w:type="dxa"/>' for k in ['top','left','bottom','right'])+'</w:tblCellMar></w:tblPr><w:tblGrid>'+''.join(f'<w:gridCol w:w="{v}"/>' for v in widths)+'</w:tblGrid>'
 for i,row in enumerate(data):
  assert len(row)==len(widths)
  xml+='<w:tr><w:trPr><w:cantSplit/>'+('<w:tblHeader/>' if not i else '')+'</w:trPr>'
  for j,(v,w) in enumerate(zip(row,widths)):
   bg=navy if not i else 'D5F1EA' if i in highlight else 'EDF3F8' if i%2 else 'F8FAFC'
   if heat and i and j:bg=['F0F4F7','D9EBEF','ABDED6','78C9BC'][min(3,int(float(v)*4))]
   if bar and i and j==1:bg=teal
   xml+=f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:shd w:val="clear" w:fill="{bg}"/><w:vAlign w:val="center"/></w:tcPr>'+text(v,size,'FFFFFF' if not i else navy,not i or i in highlight,0,align='left' if not j else 'center')+'</w:tc>'
  xml+='</w:tr>'
 body.append(xml+'</w:tbl>')
def note(s):p(s,19,gray,False,140,85)
def bars(data):
 for title,value in data:
  n=round(5600*value)
  body.append('<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>'+''.join(f'<w:gridCol w:w="{w}"/>' for w in [2450,n,5600-n,1550])+'</w:tblGrid><w:tr>'+''.join(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:shd w:fill="{bg}"/></w:tcPr>'+text(t,21,navy,True,0,align='center')+'</w:tc>' for w,bg,t in [(2450,'FFFFFF',title),(n,teal,''),(5600-n,'E6EEF4',''),(1550,'FFFFFF',f'{value:.2%}')])+'</w:tr></w:tbl>')
  p('',8,after=24)
names=['邏輯迴歸','高斯樸素貝氏','線性判別分析','二次判別分析','決策樹','隨機森林','極端隨機樹','AdaBoost','直方圖梯度提升','Bagging']
p('A120E114     /     資料分析專題                                      2026.12.31',22,teal,True,500,350)
p('信用卡異常偵測',62,navy,True,170,style='Title')
p('增加異常樣本，能讓警示更準確嗎？',33,teal,True,440)
table([['交易總數','異常交易','實驗組合'],['284,807 筆','492 筆','10 種模型 × 3 組']],[3200]*3,26,[1],pad=170)
sub('摘要')
p('假設今天收到 83 筆交易警示，其中 79 筆真的有問題，另外 4 筆是誤報。這是本次測試中，Bagging 使用原始訓練資料得到的結果。它仍漏掉 19 筆異常，因此值得追問：如果希望再多抓幾筆，要多檢查多少交易？')
p('本專題比較原始資料、SMOTE 和 ADASYN。在相同的 0.5 門檻下，十種模型都以原始組的 F1 最高。合成資料通常能減少漏報，卻也增加誤報。報告以實際筆數說明兩者如何取捨。')
sub('閱讀順序')
p('01　交易金額與異常分布　　　　02　實驗設計與抽樣方法\n'.strip(),21)
p('03　如何看懂警示　　　　　　　04　十種模型的比較',21)
p('05　隨機森林案例　　　　　　　06　結論與學習心得',21)
p('07　完整實驗數據　　　　　　　08　操作說明與資料來源',21)
page(1,'只看金額，會漏掉多少異常？')
p('拿到資料後，最直覺的方法是先檢查金額高的交易。為了測試這個想法，我把 Amount 分成四個區間，分別計算異常筆數和區間內的異常比例。')
sub('表 1　全資料集的交易金額分布')
table([['金額區間','交易筆數','異常筆數','區間異常率']]+[[k,f'{n:,}',str(v),f'{v/n:.3%}'] for k,n,v in [('低於 100',227422,362),('100 至未滿 200',28070,45),('200 至未滿 300',11026,22),('300 以上',18289,63)]],[3200,2200,2000,2200],highlight=[1])
note('資料來源為 creditcard.csv。金額沿用原始數值，未自行假設幣別。異常率以各區間的交易筆數為分母。')
sub('圖 1　若只檢查金額達 300 的交易')
bars([('能找到的異常',63/492),('會漏掉的異常',429/492)])
p('金額達 300 的區間異常率最高，但其中只有 63 筆異常。反過來看，金額低於 100 的交易雖然異常率較低，卻占全部異常的 362 ÷ 492，約 73.58%。')
p('如果只查 300 以上的交易，就要檢查 18,289 筆，還會漏掉 429 筆異常。這讓我決定同時使用其他欄位，測試能否更精準地找出需要複查的交易。')
note('這是全體資料的描述統計。後續模型成績只計算保留的測試集，兩者的筆數不能直接比較。')
page(2,'如何公平比較 30 組實驗？')
p('資料已經標出每一筆交易的類別，因此這次使用監督式二元分類。模型讀取 Time、Amount 和 V1 到 V28 共 30 個特徵。Class 是答案，0 代表正常，1 代表異常。')
sub('第一步　先留出測試資料')
table([['用途','正常','異常','合計'],['訓練集','227,452','394','227,846'],['測試集','56,863','98','56,961'],['全部','284,315','492','284,807']],[2400]*4,highlight=[2])
note('採分層隨機切分，種子設為 42。各組都使用同樣的 98 筆異常和 56,863 筆正常交易接受測試。')
sub('第二步　讓各欄位能一起比較')
p('時間與金額的數值範圍不同。如果直接計算距離，數值較大的欄位可能主導結果。程式先從訓練集算出各欄平均值和標準差，再用同一組數字轉換訓練集與測試集。')
sub('第三步　只改變訓練資料')
p('原始組保留 394 筆異常。SMOTE 會從一筆異常交易的五個異常近鄰中抽一筆，在兩筆資料之間取一個新點。例如某欄的值為 2 和 6，走四分之一的距離，合成值就是 3。')
p('ADASYN 會先看每個異常點附近有多少正常交易。附近正常交易越多，該異常點獲分配的合成機會越高。兩種方法各增加 227,058 筆異常，使訓練集兩類各有 227,452 筆。')
note('先切分再合成，可避免拿測試資料參與近鄰計算。合成資料只用於訓練，並未增加真實異常案例。')
page(3,'83 筆警示，哪些真的有問題？')
p('以原始資料訓練的 Bagging 為例。它用有放回抽樣建立 12 棵決策樹，將每棵樹的分數平均。平均分數達到 0.5，就把該筆交易列為異常。')
sub('表 2　Bagging 原始組的混淆矩陣')
table([['實際類別','模型判為異常','模型判為正常','合計'],['異常','79　抓到','19　漏報','98'],['正常','4　誤報','56,859　判對','56,863'],['合計','83','56,878','56,961']],[2000,2750,2850,2000],22,[1],pad=105)
note('沿著第一列看，可以知道 98 筆異常的去向。沿著第一個數字欄往下看，可以知道 83 筆警示的組成。')
sub('圖 2　同樣抓到 79 筆，分母不同就有不同意義')
bars([('精確率',79/83),('召回率',79/98),('F1',158/181)])
p('精確率用全部警示當分母。79 ÷ 83 約為 95.18%，表示被標出的交易中，大部分確實異常。召回率用全部異常當分母。79 ÷ 98 約為 80.61%，表示仍有約五分之一沒被找到。')
p('F1 同時考慮兩者。本例可用 2 × 79 ÷ (2 × 79 ＋ 4 ＋ 19) 算出 0.8729。只要誤報或漏報增加，其他條件相同時，F1 就會下降。')
sub('為什麼沒有用準確率排名？')
p('假如把全部交易都判為正常，也會答對 56,863 筆，準確率高達 99.83%，但 98 筆異常全部漏掉。這個例子說明，只看準確率很容易高估模型的用途。')
page(4,'十種模型，哪一組表現最好？')
p('表中每一列代表同一種演算法，每一欄代表不同的訓練資料。橫向看可以比較重採樣的影響，直向看則能比較相同資料下的模型表現。')
sub('表 3　三種訓練方式的 F1 分數')
table([['演算法','原始資料','SMOTE','ADASYN']]+[[names[i]]+[f"{float(r['F1']):.4f}" for r in rows[i::10]] for i in range(10)],[3300,2100,2100,2100],21,heat=True,pad=58)
note('分數越接近 1 越好。底色依分數分為四段，每段 0.25，綠色越深表示 F1 越高。')
sub('第一名和第二名只差一筆誤報')
p('Bagging 和隨機森林都抓到 79 筆異常，也都漏掉 19 筆。兩者分別誤報 4 筆和 5 筆，F1 相差約 0.0048。只憑這次切分，還不能斷定 Bagging 每次都會領先。')
sub('換個問題，排名就會改變')
p('如果要依風險分數排出複查順序，可以看平均精確率 AP。它把不同門檻下的精確率依召回率增量加權。原始組的直方圖梯度提升以 0.8431 取得最高 AP，稍高於 Bagging 的 0.8411。')
page(5,'多抓到 6 筆，要多查幾筆？')
p('隨機森林由 24 棵樹組成，每次分割時隨機挑選 5 個特徵來比較。這一節固定演算法與判定門檻，觀察改變訓練資料後，複查工作量會有什麼變化。')
sub('表 4　隨機森林在同一批交易上的結果')
table([['訓練方式','抓到','漏報','誤報','需複查','精確率'],['原始資料','79','19','5','84','94.05%'],['SMOTE','85','13','381','466','18.24%'],['ADASYN','87','11','1,335','1,422','6.12%']],[2100,1200,1200,1500,1700,1900],21,[1])
note('需複查筆數是抓到的異常加上誤報。假設每筆警示都交由一人檢查一次。')
sub('圖 3　發出的警示中，有多少比例真的異常？')
bars([(r['Group'],float(r['Precision'])) for r in rows[5::10]])
p('比較原始組與 SMOTE，抓到的異常從 79 筆增加到 85 筆，警示卻從 84 筆增加到 466 筆。這 382 筆額外警示中，有 376 筆是增加的誤報。平均多抓到 1 筆，就要多查約 64 筆。')
sub('如果一次只能檢查 100 筆')
p('原始組的 84 筆警示可以全部檢查完。SMOTE 會剩下 366 筆，ADASYN 會剩下 1,322 筆。這時只比較抓到的總數並不公平，還要知道排名前 100 筆中有多少真正異常。')
note('100 筆是用來理解人力限制的假設。本次只保存各組合計，無法從合計反推出前 100 筆的命中數。')
page(6,'結論與學習心得')
sub('在這次測試中，我會先選哪一組？')
p('如果每一筆警示都要人工確認，我會先用原始資料的 Bagging 當作比較基準。它只發出 83 筆警示，精確率達 95.18%。但若漏掉異常的代價很高，仍要另外比較高召回率的組合。')
p('例如二次判別分析搭配 ADASYN，抓到 88 筆，召回率為 89.80%，是本次最高。與 Bagging 原始組相比，它少漏了 9 筆，卻要再複查 1,932 筆。哪一種選擇更合適，和實際能投入的時間有關。')
sub('最讓我意外的結果')
p('一開始很容易認為，只要把正常與異常的數量補到一樣多，模型就會更準。做完比較後，我才發現訓練時的一半異常，和測試時不到千分之二的異常相差很大。若沿用同一個判定門檻，正常交易就可能大量被標記。')
p('我也學到，報告裡寫「F1 提高」還不夠。把數字換成每天可能收到幾筆警示、還有幾筆異常沒被抓到，才能說清楚這個模型能幫上什麼忙。')
sub('下次實驗可以怎麼改？')
p('1　把訓練資料再切出驗證集，讓每組分別挑選適合的門檻。最後只用保留的測試集評分，避免依測試結果反覆調整。')
p('2　檢查重複交易，並依時間先後切分。用較早的交易訓練，再預測較晚的交易，觀察資料改變後是否仍然有效。')
p('3　保留每筆預測分數，計算排名前 100 筆的命中數，也重複不同隨機切分，確認一筆誤報的差距是否穩定。')
page(7,'附錄　30 組測試結果')
note('每列依序列出抓到的異常、誤報、漏報及評估分數。精確率與召回率以百分比表示。完整精度及正常判對筆數見 results.csv。')
for k,title in enumerate(['原始資料','SMOTE','ADASYN']):
 p(title,21,teal,True,40,65)
 data=[['演算法','抓到','誤報','漏報','精確率','召回率','F1','AP']]
 for i,r in enumerate(rows[k*10:k*10+10]):
  data.append([names[i],r['TP'],r['FP'],r['FN']]+[f'{float(r[q]):.1%}' for q in ['Precision','Recall']]+[f'{float(r[q]):.3f}' for q in ['F1','AP']])
 table(data,[2350,750,900,750,1300,1300,1125,1125],17,[1+max(range(10),key=lambda i:float(rows[k*10+i]['F1']))],pad=18)
note('每張表的綠底列標示該組 F1 最高的演算法。所有模型均使用 0.5 為警示門檻。')
page(8,'操作說明與資料來源')
sub('用網站重做一次比較')
p('1　開啟下方的專案網站，保持「全部」與 F1 排序，先看第一列的 Bagging。確認抓到 79 筆、誤報 4 筆。')
p('2　把排序改為 Recall，查看二次判別分析搭配 ADASYN 的結果。比較第一列的漏報和誤報如何變化。')
p('3　開啟模型比較頁，從下拉選單選擇 RandomForestClassifier。三列資料就是第 05 節的案例。基本比較表可獨立使用，Gradio Lite 介面需另行下載執行環境。')
sub('表 5　專案檔案與用途')
table([['檔案','用途'],['creditcard.csv','原始交易資料，存放在專案上一層。'],['train.py','以 NumPy 實作抽樣、模型訓練與評分。'],['results.csv','每組保留一列，供網站與報告讀取。'],['algorithms/','十份演算法說明及套件版教學範例。'],['app.py、sitebuild.py','啟動本機 Gradio 或產生靜態網頁。'],['report.py','使用實驗數據產生 Word 報告及簡報。']],[3150,6450],20,pad=58)
note('本次實驗使用 Python 3.10.6 與 NumPy 1.26.4。教學範例使用的套件與實際實作不同，重現分數請以 train.py 為準。')
sub('資料與連結')
p('原始資料由課堂專案資料夾提供。本報告的金額分布取自 creditcard.csv，模型數據取自實驗輸出 results.csv。',21)
links=[('專案網站','https://pandalordotl.github.io/agent_test/'),('原始碼','https://github.com/pandalordOTL/agent_test')]
for j,(title,url) in enumerate(links):
 body.append(f'<w:p><w:hyperlink r:id="rId{j+3}"><w:r><w:rPr><w:color w:val="00776D"/><w:sz w:val="21"/><w:u w:val="single"/></w:rPr><w:t>{title}　{url}</w:t></w:r></w:hyperlink></w:p>')
with ZipFile('A120E114_信用卡異常偵測_專題報告.docx','w',ZIP_DEFLATED) as z:
 put=z.writestr
 put('_rels/.rels',rel([(1,'officeDocument','word/document.xml')]))
 put('[Content_Types].xml',types([('word/'+k+'.xml','wordprocessingml.'+v) for k,v in [('document','document.main'),('footer1','footer'),('styles','styles')]]))
 put('word/_rels/document.xml.rels',rel([(1,'styles','styles.xml'),(2,'footer','footer1.xml')]).replace('</Relationships>',''.join(f'<Relationship Id="rId{i+3}" Type="{R}/hyperlink" Target="{u}" TargetMode="External"/>' for i,(_,u) in enumerate(links))+'</Relationships>'))
 put('word/styles.xml',f'<w:styles xmlns:w="{W}"><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'+''.join(f'<w:style w:type="paragraph" w:styleId="{k}"><w:name w:val="{v}"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:outlineLvl w:val="{n}"/></w:pPr></w:style>' for k,v,n in [('Title','Title',9),('Heading1','heading 1',0),('Heading2','heading 2',1)])+'</w:styles>')
 put('word/footer1.xml',f'<w:ftr xmlns:w="{W}">'+text('A120E114     /     信用卡異常偵測                                         ',18,gray,False,0,align='right').replace('</w:p>','<w:fldSimple w:instr="PAGE"/><w:r><w:t> / </w:t></w:r><w:fldSimple w:instr="NUMPAGES"/></w:p>')+'</w:ftr>')
 put('word/document.xml',f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>'+''.join(body)+'<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1100" w:bottom="1150" w:left="1153" w:right="1153" w:header="500" w:footer="600" w:gutter="0"/></w:sectPr></w:body></w:document>')
ns=f'xmlns:p="{base}presentationml/2006/main" xmlns:a="{base}drawingml/2006/main" xmlns:r="{R}"'
root='<p:nvGrpSpPr><p:cNvPr id="1" name="Group"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
def box(x,y,w,h,t='',size=20,color='14314B',fill=None):
 global sid
 sid+=1
 shade=f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
 return f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Box {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{int(x*12700)}" y="{int(y*12700)}"/><a:ext cx="{max(1,int(w*12700))}" cy="{int(h*12700)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{shade}<a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr anchor="ctr" lIns="0" rIns="0" tIns="0" bIns="0"/><a:lstStyle/><a:p><a:r><a:rPr lang="zh-TW" sz="{size*100}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Calibri"/><a:ea typeface="Microsoft JhengHei"/></a:rPr><a:t>{escape(t)}</a:t></a:r></a:p></p:txBody></p:sp>'
with ZipFile('A120E114_信用卡異常偵測_成果簡報.pptx','w',ZIP_DEFLATED) as z:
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
