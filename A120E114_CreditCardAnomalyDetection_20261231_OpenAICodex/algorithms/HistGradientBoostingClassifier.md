# HistGradientBoostingClassifier

直方圖梯度提升先把數值分箱，再逐輪修正預測誤差。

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
    model = HistGradientBoostingClassifier(max_iter=80,early_stopping=False,random_state=42)
    p = model.fit(x, y).predict_proba(T)[:,1]
    print(average_precision_score(Y,p))
```
