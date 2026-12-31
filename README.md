# 信用卡異常偵測

**[開啟 GitHub Pages 互動網站](https://pandalordotl.github.io/A120E114_AI-Anomaly-Detection/)**

在 284,807 筆信用卡交易中，只有 492 筆被標記為異常。這個專案想回答一個問題：增加訓練資料中的異常樣本，能多抓到多少異常交易，又會增加多少誤報？

我們用 10 種分類演算法，分別搭配原始資料、SMOTE 和 ADASYN，完成 30 組實驗。網站可依精確率、召回率、F1 和平均精確率（AP）排序，也能比較同一模型在三種訓練方式下的表現。

本次測試中，使用原始資料的 Bagging 取得最高 F1 分數（0.8729）。它抓到 98 筆異常中的 79 筆，另有 4 筆正常交易被誤報。

[程式碼與執行說明](./A120E114_CreditCardAnomalyDetection_20261231_OpenAICodex/) · [完整實驗數據](./A120E114_CreditCardAnomalyDetection_20261231_OpenAICodex/results.csv) · [Word 報告](./A120E114_CreditCardAnomalyDetection_20261231_OpenAICodex/A120E114_信用卡異常偵測_專題報告.docx) · [簡報](./A120E114_CreditCardAnomalyDetection_20261231_OpenAICodex/A120E114_信用卡異常偵測_成果簡報.pptx)
