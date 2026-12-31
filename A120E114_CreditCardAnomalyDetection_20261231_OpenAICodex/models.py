from pathlib import Path
models=[
('LogisticRegression(max_iter=500)','邏輯迴歸將特徵加權後轉為機率，作為線性基準。'),
('GaussianNB()','高斯樸素貝氏假設各欄在類別內獨立，估計每筆交易的類別機率。'),
('LinearDiscriminantAnalysis()','線性判別分析使用共同共變異數，尋找分開兩類的方向。'),
('QuadraticDiscriminantAnalysis(reg_param=.01)','二次判別分析讓兩類有各自的共變異數，可形成彎曲邊界。'),
('DecisionTreeClassifier(max_depth=8,random_state=42)','決策樹逐層設定欄位門檻，限制深度以減少過度擬合。'),
('RandomForestClassifier(n_estimators=64,n_jobs=4,random_state=42)','隨機森林抽樣建立多棵樹，平均各樹的預測。'),
('ExtraTreesClassifier(n_estimators=64,n_jobs=4,random_state=42)','極端隨機樹加入隨機切點，增加樹之間的差異。'),
('AdaBoostClassifier(n_estimators=30,random_state=42)','自適應提升逐輪增加錯分樣本的權重，也可能放大雜訊。'),
('HistGradientBoostingClassifier(max_iter=80,early_stopping=False,random_state=42)','直方圖梯度提升先把數值分箱，再逐輪修正預測誤差。'),
('BaggingClassifier(n_estimators=16,n_jobs=4,random_state=42)','袋裝法對多份有放回抽樣資料訓練決策樹，再平均結果。')]
samplers={'Original':'None','SMOTE':'SMOTE(random_state=42)','ADASYN':'ADASYN(random_state=42)'}
if __name__=='__main__':
 for expr,desc in models:
  name=expr.split('(')[0]
  Path('algorithms/'+name+'.md').write_text(f"""# {name}

{desc}

分層保留 20% 測試資料。只用訓練集估計標準化參數，原始組保留比例，SMOTE 在少數類近鄰間插值，ADASYN 在周圍多數類較多的位置增加合成量。三組均用同一測試集，機率達 0.5 判為異常。

報告使用 train.py 的 NumPy 實作。以下為套件版教學範例，參數與分箱方式不同。可接在 train.py 完成標準化的步驟之後。

```python
from imblearn.over_sampling import SMOTE, ADASYN
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (RandomForestClassifier, ExtraTreesClassifier,
    AdaBoostClassifier, HistGradientBoostingClassifier, BaggingClassifier)
from sklearn.metrics import average_precision_score
for sampler in [None, SMOTE(random_state=42), ADASYN(random_state=42)]:
    x, y = sampler.fit_resample(X, train[:,-1]) if sampler else (X, train[:,-1])
    model = {expr}
    p = model.fit(x, y).predict_proba(T)[:,1]
    print(average_precision_score(Y,p))
```
""",encoding='utf8')
