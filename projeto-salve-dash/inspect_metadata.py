# inspect_metadata.py
import joblib
import os

METADATA_PATH = 'models/model_metadata.joblib'

print(f"--- Inspecionando o arquivo de metadados em '{METADATA_PATH}' ---")

if not os.path.exists(METADATA_PATH):
    print("\nERRO: O arquivo 'model_metadata.joblib' não foi encontrado na pasta 'models'.")
    print("Causa provável: O treinamento do modelo no dashboard ainda não foi executado ou falhou.")
else:
    try:
        metadata = joblib.load(METADATA_PATH)
        print("\nArquivo de metadados carregado com sucesso!")
        print("-" * 40)

        numerical_features = metadata.get('numerical_features', 'NÃO ENCONTRADO')
        categorical_features = metadata.get('categorical_features', 'NÃO ENCONTRADO')

        print(f"Features Numéricas: {numerical_features}")
        print(f"Features Categóricas: {categorical_features}")
        print(f"Encoder: {metadata.get('one_hot_encoder', 'NÃO ENCONTRADO')}")

        print("-" * 40)
        if not numerical_features and not categorical_features:
            print("\nDIAGNÓSTICO: As listas de features estão vazias! O formulário não pode ser construído.")
            print("Causa provável: Verifique o arquivo 'config.py' na sua 'data_mining_toolkit'. As listas em FEATURE_TYPES podem estar vazias ou não correspondem às colunas do seu dataset.")
        else:
            print("\nDIAGNÓSTICO: O arquivo de metadados parece estar correto. O problema pode estar no callback do 'assistente.py'.")

    except Exception as e:
        print(f"\nERRO: Ocorreu um erro ao ler o arquivo: {e}")
        print("Causa provável: O arquivo pode estar corrompido. Apague a pasta 'models' e treine o modelo novamente.")