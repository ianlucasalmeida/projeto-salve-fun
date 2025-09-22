# data_mining_toolkit/utils/dataset_comparator.py
import pandas as pd

def compare_datasets(df1: pd.DataFrame, df2: pd.DataFrame, name1: str = 'Dataset A', name2: str = 'Dataset B'):
    """
    Compara dois DataFrames Pandas e gera um relatório detalhado em texto.
    """
    report = []
    report.append(f"### RELATÓRIO COMPARATIVO: {name1} vs {name2} ###\n")
    cols1, cols2 = set(df1.columns), set(df2.columns)
    common_cols = sorted(list(cols1.intersection(cols2)))
    report.append("\n--- 1. ANÁLISE ESTRUTURAL ---\n")
    report.append(f"Total de Colunas em {name1}: {len(cols1)}")
    report.append(f"Total de Colunas em {name2}: {len(cols2)}")
    report.append(f"\nColunas em COMUM ({len(common_cols)}):")
    report.append(", ".join(common_cols) if common_cols else "Nenhuma")
    report.append(f"\nColunas APENAS em {name1} ({len(cols1 - cols2)}):")
    report.append(", ".join(sorted(list(cols1 - cols2))) if (cols1 - cols2) else "Nenhuma")
    report.append(f"\nColunas APENAS em {name2} ({len(cols2 - cols1)}):")
    report.append(", ".join(sorted(list(cols2 - cols1))) if (cols2 - cols1) else "Nenhuma")
    return "\n".join(report)