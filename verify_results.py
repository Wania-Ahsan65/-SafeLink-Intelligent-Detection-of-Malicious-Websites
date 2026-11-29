import warnings; warnings.filterwarnings("ignore")
import joblib, pandas as pd
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix)

model = joblib.load("models/best_model.pkl")
df = pd.read_csv("data/processed_data.csv")
test = df[df.split == "test"]
X, y = test.drop(columns=["split", "CLASS_LABEL"]), test.CLASS_LABEL
pred, prob = model.predict(X), model.predict_proba(X)[:, 1]

print("Model:", type(model).__name__, "| test rows:", len(test))
print(f"Accuracy  {accuracy_score(y, pred):.4f}")
print(f"Precision {precision_score(y, pred):.4f}")
print(f"Recall    {recall_score(y, pred):.4f}")
print(f"F1        {f1_score(y, pred):.4f}")
print(f"ROC-AUC   {roc_auc_score(y, prob):.4f}")
print("TN, FP, FN, TP =", confusion_matrix(y, pred).ravel().tolist())
