# 信用卡異常偵測｜A120E114

2026-12-31 · 284,807 筆交易 · 10 種分類器 · 30 組實驗

直接開啟 [互動比較表](docs/index.html)，依 F1、AP、召回率、精確率或誤報量排序。Gradio Lite 頁需要網路下載執行環境。兩個介面展示預先計算的測試結果，沒有上傳個人交易或即時預測功能。

## 主要發現

Bagging 原始組抓出 79 筆，誤報 4 筆，F1 為 0.872928。ADASYN 搭配二次判別分析抓到 88 筆，誤報 1,927 筆。提高召回率會增加複查成本。完整統計見 [results.csv](results.csv)。

## 重現實驗

在本目錄執行。Python 3.10.6，訓練只需 NumPy 1.26.4。將原始 creditcard.csv 保留在上一層。原始資料不隨專案散布。

```powershell
python -m pip install -r requirements.txt
python models.py
python train.py
python sitebuild.py
python report.py
python app.py
```

report.py 使用 Windows Office16 隨附的 PREVIEWTEMPLATE.POTX 主題。網站與報告也可直接從隨附的 results.csv 產生。algorithms 內的套件範例供教學對照。實驗程式自行計算五近鄰、插值、ADASYN 權重與評估指標。每次執行先分層取出 56,961 筆，再用訓練集標準化。固定種子 42。分數門檻 0.5。AP 在相同分數處合併計算。

樹使用 21 個分位切點，深度上限 8。隨機森林和極端隨機樹各 24 棵，每次抽 5 個欄位，Bagging 使用 12 棵。AdaBoost 用 24 棵決策樹樁。直方圖梯度提升用 40 棵深度 3 的樹，學習率 0.2。邏輯迴歸採帶步長回溯的牛頓法。單次切分的排名僅供課堂比較。

## 發布

目標為 pandalordOTL/agent_test。publish.ps1 會將專案放進同名子目錄，並在儲存庫根目錄的 docs 新增網站入口。只適用於尚無 main 的新儲存庫，遇到既有分支就停止。需先登入 Git 並安裝、登入 GitHub CLI 才能由腳本開啟 Pages。也可在儲存庫 Settings → Pages 選 main 和 /docs。
