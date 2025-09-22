import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os

# O nome do arquivo que a sua toolkit de mineração irá gerar.
DATA_FILENAME = 'base_csv.csv'

# Constantes para os caminhos dos arquivos
DATA_PATH = os.path.join('data', DATA_FILENAME)
MODEL_PATH = 'models/salve_model.joblib'
FEATURES_PATH = 'models/salve_model_features.joblib' # Mantido para compatibilidade, embora o metadata seja mais completo

def train_and_evaluate_model():
    """
    Carrega os dados limpos, treina um modelo Random Forest, avalia o desempenho
    e salva o modelo treinado.
    """
    os.makedirs('models', exist_ok=True)

    try:
        df = pd.read_csv(DATA_PATH, low_memory=False)
    except FileNotFoundError:
        return None, f"Erro: O arquivo de dados '{DATA_PATH}' não foi encontrado."

    if 'Target' not in df.columns:
        return None, "Erro: A coluna 'Target' é obrigatória e não foi encontrada no dataset."

    X = df.drop('Target', axis=1)
    y = df['Target']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)
    
    joblib.dump(model, MODEL_PATH)
    
    preds = model.predict(X_test)
    metrics = {
        "Acurácia Geral": f"{accuracy_score(y_test, preds):.2%}",
        "Precisão (Evasão)": f"{precision_score(y_test, preds, zero_division=0):.2%}",
        "Recall (Evasão)": f"{recall_score(y_test, preds, zero_division=0):.2%}",
        "F1-Score (Evasão)": f"{f1_score(y_test, preds, zero_division=0):.2%}"
    }
    
    return metrics, f"Modelo treinado com sucesso! Salvo em '{MODEL_PATH}'."