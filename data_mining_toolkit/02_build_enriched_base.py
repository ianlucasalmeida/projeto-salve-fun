import pandas as pd
import os
import joblib
from sklearn.preprocessing import OneHotEncoder
from config import COLUNA_MAPA, SCHEMA_PADRAO, FEATURE_TYPES, CATEGORICAL_MAPS

def main():
    print("--- Ferramenta de Construção da Base (v5.1 - Imputação Inteligente) ---")

    INPUT_DIR = 'input_datasets'
    arquivos_encontrados = [f for f in os.listdir(INPUT_DIR) if f.endswith('.csv')]
    if not arquivos_encontrados: exit("ERRO: Nenhum arquivo .csv encontrado.")
    
    lista_de_dataframes = []
    for filename in arquivos_encontrados:
        try:
            path = os.path.join(INPUT_DIR, filename)
            df = pd.read_csv(path, low_memory=False)
            df.rename(columns=COLUNA_MAPA, inplace=True)
            colunas_para_manter = [col for col in SCHEMA_PADRAO.keys() if col in df.columns]
            lista_de_dataframes.append(df[colunas_para_manter])
        except Exception as e: print(f" - AVISO: Falha ao processar {filename}. Erro: {e}")
            
    if not lista_de_dataframes: exit("ERRO: Nenhum dataframe processado.")
    
    df_unificado = pd.concat(lista_de_dataframes, ignore_index=True, sort=False)
    print(f"\nDatasets unificados. Base bruta com {df_unificado.shape[0]} registros.")
    
    print("\nIniciando limpeza e processamento avançado...")

    if 'Target' not in df_unificado.columns:
        if 'tem_depressao' in df_unificado.columns:
            df_unificado.rename(columns={'tem_depressao': 'Target'}, inplace=True)
        else: exit("ERRO CRÍTICO: Não foi possível definir uma coluna 'Target'.")

    # Mapeamento explícito de valores usando o config.py
    for col_name, value_map in CATEGORICAL_MAPS.items():
        if col_name in df_unificado.columns:
            df_unificado[col_name] = df_unificado[col_name].replace(value_map)

    mapa_target = {'Dropout': 1, 'Graduate': 0, 'Enrolled': 0, 'Sim': 1, 'Não': 0}
    if 'Target' in df_unificado.columns:
         df_unificado['Target'] = df_unificado['Target'].replace(mapa_target)

    if 'ano_curso' in df_unificado.columns:
        df_unificado['ano_curso'] = df_unificado['ano_curso'].astype(str).str.extract(r'(\d+)').astype(float)
    
    numerical_features = [col for col in FEATURE_TYPES['numerical'] if col in df_unificado.columns]
    categorical_features = [col for col in FEATURE_TYPES['categorical'] if col in df_unificado.columns]
    df_processed = df_unificado[numerical_features + categorical_features + ['Target']].copy()
    
    # Tratamento de nulos com mediana (numéricos) e moda (categóricos)
    print("Tratando valores nulos...")
    for col in numerical_features:
        numeric_series = pd.to_numeric(df_processed[col], errors='coerce')
        df_processed.loc[:, col] = numeric_series.fillna(numeric_series.median())
    
    for col in categorical_features:
        mode_value = df_processed[col].mode()
        if not mode_value.empty:
            df_processed.loc[:, col] = df_processed.loc[:, col].fillna(mode_value[0])
        else:
            df_processed.loc[:, col] = df_processed.loc[:, col].fillna('Desconhecido')
        df_processed.loc[:, col] = df_processed.loc[:, col].astype(str)

    df_processed.dropna(subset=['Target'], inplace=True)
    df_processed['Target'] = pd.to_numeric(df_processed['Target'], errors='coerce')
    df_processed.dropna(subset=['Target'], inplace=True)
    
    if df_processed.empty: exit("ERRO CRÍTICC: Nenhuma linha restou após a limpeza.")
    df_processed['Target'] = df_processed['Target'].astype(int)
    
    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    encoded_data = encoder.fit_transform(df_processed[categorical_features])
    df_encoded = pd.DataFrame(encoded_data, columns=encoder.get_feature_names_out(categorical_features))
    
    df_final_model = pd.concat([df_processed[numerical_features].reset_index(drop=True), df_encoded.reset_index(drop=True), df_processed['Target'].reset_index(drop=True)], axis=1)
        
    print(f"\nBase de dados final preparada com {df_final_model.shape[0]} registros.")

    NOME_ARQUIVO_FINAL = 'base_csv.csv'
    CAMINHO_SAIDA_CSV = os.path.join('..', 'projeto-salve-dash', 'data', NOME_ARQUIVO_FINAL)
    CAMINHO_SAIDA_METADADOS = os.path.join('..', 'projeto-salve-dash', 'models', 'model_metadata.joblib')
    os.makedirs(os.path.dirname(CAMINHO_SAIDA_CSV), exist_ok=True)
    os.makedirs(os.path.dirname(CAMINHO_SAIDA_METADADOS), exist_ok=True)
    
    df_final_model.to_csv(CAMINHO_SAIDA_CSV, index=False)
    metadata = { 'numerical_features': numerical_features, 'categorical_features': categorical_features, 'one_hot_encoder': encoder }
    joblib.dump(metadata, CAMINHO_SAIDA_METADADOS)
    
    print("\n--- PROCESSO CONCLUÍDO ---")
    print(f"Arquivo '{NOME_ARQUIVO_FINAL}' e metadados salvos com sucesso.")

if __name__ == "__main__":
    main()