import sqlite3
import os

DB_NAME = 'salve_data.db'

def create_database():
    """Cria o banco de dados e as tabelas necessárias se não existirem."""
    if os.path.exists(DB_NAME):
        print(f"Banco de dados '{DB_NAME}' já existe.")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabela para armazenar o histórico de predições e os resultados reais
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico_predicoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            dados_aluno TEXT NOT NULL, -- Armazenaremos os dados do aluno como um JSON
            probabilidade_predita REAL NOT NULL,
            resultado_real INTEGER -- Preenchido depois (1 para evadiu, 0 para permaneceu)
        )
    ''')

    # Tabela para armazenar a performance de cada versão do modelo
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance_modelos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp_treinamento DATETIME DEFAULT CURRENT_TIMESTAMP,
            f1_score REAL,
            precisao REAL,
            recall REAL,
            acuracia REAL,
            registros_treino INTEGER,
            importancia_features TEXT -- Armazenaremos a importância como JSON
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Banco de dados '{DB_NAME}' verificado e pronto para uso.")

if __name__ == '__main__':
    create_database()