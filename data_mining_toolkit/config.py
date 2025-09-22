# data_mining_toolkit/config.py

# 1. Definimos nosso ESQUEMA PADRÃO. Este é o nosso objetivo final.
SCHEMA_PADRAO = {
    # Demográficas
    'idade': ['age', 'Age'],
    'genero': ['gender', 'Choose your gender'],
    
    # Acadêmicas
    'ano_curso': ['academic_year', 'Your current year of Study'],
    'curso': ['degree_major', 'What is your course?'],
    'nota_media_geral': ['cgpa', 'What is your CGPA?'],
    'nota_semestre_1': ['Curricular units 1st sem (grade)'],
    'disciplinas_aprovadas_s1': ['Curricular units 1st sem (approved)'],
    'bolsista': ['Scholarship holder'],
    
    # Saúde Mental (Enriquecimento)
    'tem_depressao': ['depression', 'Do you have Depression?'],
    'tem_ansiedade': ['anxiety', 'Do you have Anxiety?'],
    'tem_ataque_panico': ['Panic attack', 'Do you have Panic attack?'],
    
    # Alvo Principal (Evasão)
    'Target': ['Target'] # Supondo que um dos seus arquivos já tenha a coluna 'Target'
}
# --- NOVA SEÇÃO: DEFINIÇÃO DOS TIPOS DE FEATURES ---
# Aqui, listamos os NOMES PADRÃO das nossas colunas e dizemos se são
# numéricas (dados contínuos ou discretos) ou categóricas (texto, categorias).
FEATURE_TYPES = {
    'numerical': [
        'idade',
        'ano_curso',
        'nota_media_geral',
        'nota_semestre_1',
        'disciplinas_aprovadas_s1'
    ],
    'categorical': [
        'genero',
        'curso',
        'estado_civil',
        'bolsista',
        'tem_depressao',
        'tem_ansiedade',
        'tem_ataque_panico',
        'buscou_tratamento',
        'pressao_academica',
        'preocupacao_financeira',
        'isolamento'
    ]
}

# 2. Mapeamento Invertido (Gerado automaticamente para o script usar)
# Cria um dicionário para traduzir qualquer nome de coluna conhecido para o nosso nome padrão.
COLUNA_MAPA = {}
for nome_padrao, lista_nomes_possiveis in SCHEMA_PADRAO.items():
    for nome_possivel in lista_nomes_possiveis:
        COLUNA_MAPA[nome_possivel] = nome_padrao