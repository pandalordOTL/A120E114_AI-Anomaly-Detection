import csv
rows=list(csv.DictReader(open('results.csv')))
import gradio as gr

def compare(name):
    data=[r for r in rows if r['Model']==name]
    return [[r[k] for k in list(r)[1:]] for r in data]

demo=gr.Interface(compare,gr.Dropdown(choices=list(dict.fromkeys(r['Model'] for r in rows)),label='選擇模型',value='RandomForestClassifier'),
    gr.Dataframe(headers=list(rows[0])[1:],label='測試結果'),title='信用卡異常偵測',description='比較原始資料、SMOTE 與 ADASYN。TP 是抓到的異常，FP 是誤報，FN 是漏報。')
demo.launch()
