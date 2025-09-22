# data_mining_toolkit/01_run_comparator.py
import pandas as pd
from utils.dataset_comparator import compare_datasets
import os

# --- CONFIGURAÇÃO ---
# Coloque os nomes dos seus arquivos CSV brutos aqui.
# Eles devem estar dentro da pasta /input_datasets/
DATASET_A_FILENAME = 'MentalHealthSurvey.csv'
DATASET_B_FILENAME = 'Student Mental health.csv'

# --- EXECUÇÃO ---
print("--- Ferramenta de Diagnóstico de Datasets ---")

try:
    path_a = os.path.join('input_datasets', DATASET_A_FILENAME)
    path_b = os.path.join('input_datasets', DATASET_B_FILENAME)
    df_a = pd.read_csv(path_a)
    df_b = pd.read_csv(path_b)
    print("Datasets carregados com sucesso!")
except FileNotFoundError as e:
    print(f"\nERRO: Arquivo não encontrado. Verifique se os nomes dos arquivos estão corretos e se eles estão na pasta 'input_datasets'.")
    print(f"Detalhe: {e}")
    exit()

# Executa a comparação
report_text = compare_datasets(df_a, df_b, name1='Dataset A', name2='Dataset B')

# Salva o relatório
output_filename = 'relatorio_comparativo.txt'
with open(output_filename, 'w', encoding='utf-8') as f:
    f.write(report_text)

print(f"\n{report_text}")
print(f"\nRelatório de diagnóstico salvo em '{output_filename}'. Use este relatório para guiar a harmonização no próximo script.")