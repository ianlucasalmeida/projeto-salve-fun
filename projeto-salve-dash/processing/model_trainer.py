import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
import sqlite3
import json
import datetime

DATA_FILENAME = 'base_csv.csv'
DATA_PATH = os.path.join('data', DATA_FILENAME)
MODEL_PATH = 'models/salve_model.joblib'
METADATA_PATH = 'models/model_metadata.joblib' # Mantido para o formulário
DB_NAME = 'salve_data.db'

def train_and_evaluate_model(dataframe):
    """
    Recebe um DataFrame, treina um modelo, salva os artefatos e
    registra a performance no banco de dados.
    """
    os.makedirs('models', exist_ok=True)

    if dataframe.empty:
        return None, "Erro: O DataFrame fornecido para treinamento está vazio."
    if 'Target' not in dataframe.columns:
        return None, "Erro: A coluna 'Target' é obrigatória e não foi encontrada no dataset."

    X = dataframe.drop('Target', axis=1)
    y = dataframe['Target']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)
    
    joblib.dump(model, MODEL_PATH)
    
    preds = model.predict(X_test)
    f1 = f1_score(y_test, preds, zero_division=0)
    precision = precision_score(y_test, preds, zero_division=0)
    recall = recall_score(y_test, preds, zero_division=0)
    accuracy = accuracy_score(y_test, preds)

    metrics = {
        "Acurácia Geral": f"{accuracy:.2%}",
        "Precisão (Evasão)": f"{precision:.2%}",
        "Recall (Evasão)": f"{recall:.2%}",
        "F1-Score (Evasão)": f"{f1:.2%}"
    }
    
    # Salva a importância das features para os insights
    importances = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
    importances_json = importances.to_json()
    
    # Salva a performance no banco de dados
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO performance_modelos (f1_score, precisao, recall, acuracia, registros_treino, importancia_features)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (f1, precision, recall, accuracy, len(dataframe), importances_json))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"ERRO ao salvar performance no DB: {e}")

    return metrics, f"Modelo treinado com {len(dataframe)} registros!"