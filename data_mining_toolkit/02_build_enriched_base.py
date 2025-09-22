import pandas as pd
import os
import joblib
from sklearn.preprocessing import OneHotEncoder
from config import COLUNA_MAPA, SCHEMA_PADRAO, FEATURE_TYPES

def main():
    """
    Função principal que orquestra todo o processo de mineração,
    harmonização, enriquecimento e salvamento da base de dados.
    """
    print("--- Ferramenta de Construção AUTOMATIZADA da Base de Dados (v3.5 - Final) ---")

    # --- 1. DESCOBERTA E CARREGAMENTO AUTOMÁTICO ---
    INPUT_DIR = 'input_datasets'
    arquivos_encontrados = [f for f in os.listdir(INPUT_DIR) if f.endswith('.csv')]
    if not arquivos_encontrados:
        print(f"ERRO: Nenhum arquivo .csv encontrado na pasta '{INPUT_DIR}'.")
        return
        
    print(f"Arquivos encontrados: {arquivos_encontrados}")
    
    lista_de_dataframes = []
    for filename in arquivos_encontrados:
        try:
            path = os.path.join(INPUT_DIR, filename)
            df = pd.read_csv(path, low_memory=False)
            df.rename(columns=COLUNA_MAPA, inplace=True)
            colunas_para_manter = [col for col in SCHEMA_PADRAO.keys() if col in df.columns]
            lista_de_dataframes.append(df[colunas_para_manter])
            print(f" - Arquivo '{filename}' processado.")
        except Exception as e:
            print(f" - AVISO: Falha ao processar {filename}. Erro: {e}")
    
    if not lista_de_dataframes:
        print("ERRO: Nenhum dataframe foi processado com sucesso.")
        return

    # --- 2. UNIFICAÇÃO DOS DADOS ---
    df_unificado = pd.concat(lista_de_dataframes, ignore_index=True, sort=False)
    print(f"\nDatasets unificados. Base bruta com {df_unificado.shape[0]} registros.")

    # --- 3. LIMPEZA E PROCESSAMENTO ---
    print("\nIniciando limpeza e processamento...")

    # Define a coluna alvo a partir dos dados disponíveis
    if 'Target' not in df_unificado.columns:
        if 'tem_depressao' in df_unificado.columns:
            print("AVISO: Usando 'tem_depressao' como alvo provisório.")
            df_unificado.rename(columns={'tem_depressao': 'Target'}, inplace=True)
        else:
            print("ERRO CRÍTICO: Não foi possível definir uma coluna 'Target'. Verifique seus dados e o config.py.")
            return

    # Mapeamento de valores para colunas-chave
    mapa_de_substituicao = {'Dropout': 1, 'Graduate': 0, 'Enrolled': 0, 'Yes': 1, 'No': 0, 1: 1, 0: 0}
    colunas_para_mapear = ['tem_depressao', 'tem_ansiedade', 'tem_ataque_panico', 'Target']
    for col in colunas_para_mapear:
        if col in df_unificado.columns:
            df_unificado[col] = df_unificado[col].replace(mapa_de_substituicao)

    # Limpeza específica para colunas numéricas com texto
    if 'ano_curso' in df_unificado.columns:
        df_unificado['ano_curso'] = df_unificado['ano_curso'].astype(str).str.extract(r'(\d+)').astype(float)

    # Separa as features com base na configuração
    numerical_features = [col for col in FEATURE_TYPES['numerical'] if col in df_unificado.columns]
    categorical_features = [col for col in FEATURE_TYPES['categorical'] if col in df_unificado.columns]
    df_processed = df_unificado[numerical_features + categorical_features + ['Target']].copy()
    
    # Tratamento de nulos de forma segura
    print("Tratando valores nulos...")
    for col in numerical_features:
        numeric_series = pd.to_numeric(df_processed[col], errors='coerce')
        median_value = numeric_series.median()
        if pd.isna(median_value): median_value = 0 # Segurança extra: se a mediana for nula, usa 0
        df_processed.loc[:, col] = numeric_series.fillna(median_value)
    
    for col in categorical_features:
        df_processed.loc[:, col] = df_processed.loc[:, col].astype(str).fillna('Desconhecido')

    # Remove linhas APENAS se o Target for nulo (etapa crucial de limpeza)
    linhas_antes = len(df_processed)
    df_processed.dropna(subset=['Target'], inplace=True)
    df_processed['Target'] = pd.to_numeric(df_processed['Target'], errors='coerce')
    df_processed.dropna(subset=['Target'], inplace=True)
    linhas_depois = len(df_processed)
    
    if linhas_antes > linhas_depois:
        print(f"AVISO: {linhas_antes - linhas_depois} linhas foram removidas por não terem um valor de Target válido.")

    if df_processed.empty:
        print("ERRO CRÍTICO: Nenhuma linha restou após a limpeza do Target. Verifique seus dados de entrada.")
        return

    df_processed['Target'] = df_processed['Target'].astype(int)
    print(f"Base de dados agora tem {len(df_processed)} registros válidos para o One-Hot Encoding.")
    
    # One-Hot Encoding para features categóricas
    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    encoded_data = encoder.fit_transform(df_processed[categorical_features])
    df_encoded = pd.DataFrame(encoded_data, columns=encoder.get_feature_names_out(categorical_features))
    
    # Montagem do DataFrame final para o modelo
    df_final_model = pd.concat([
        df_processed[numerical_features].reset_index(drop=True),
        df_encoded.reset_index(drop=True),
        df_processed['Target'].reset_index(drop=True)
    ], axis=1)

    # Verificação de segurança final
    if df_final_model.empty:
        print("\nERRO CRÍTICO: A base de dados final ficou vazia após o processamento. Abortando.")
        return
        
    print(f"\nBase de dados final preparada com {df_final_model.shape[0]} registros.")

    # --- 4. SALVAMENTO AUTOMÁTICO ---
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
    print(f"Destino: '{os.path.abspath(os.path.dirname(CAMINHO_SAIDA_CSV))}'")


if __name__ == "__main__":
    main()