# data_mining_toolkit/config.py

SCHEMA_PADRAO = {
    # Demográficas
    'idade': ['age', 'Age'],
    'genero': ['gender', 'Choose your gender'],
    'estado_civil': ['Marital status'],
    
    # Acadêmicas
    'ano_curso': ['academic_year', 'Your current year of Study'],
    'curso': ['degree_major', 'What is your course?'],
    'nota_media_geral': ['cgpa', 'What is your CGPA?'],
    'nota_semestre_1': ['Curricular units 1st sem (grade)'],
    'disciplinas_aprovadas_s1': ['Curricular units 1st sem (approved)'],
    
    # Socioeconômicas
    'bolsista': ['Scholarship holder'],
    'preocupacao_financeira': ['financial_concerns'],
    
    # Saúde Mental & Comportamentais
    'tem_depressao': ['depression', 'Do you have Depression?'],
    'tem_ansiedade': ['anxiety', 'Do you have Anxiety?'],
    'tem_ataque_panico': ['Panic attack', 'Do you have Panic attack?'],
    'buscou_tratamento': ['Did you seek any specialist for a treatment?'],
    'pressao_academica': ['academic_pressure'],
    'isolamento': ['isolation'],
    
    # Variável Alvo
    'Target': ['Target'] 
}

FEATURE_TYPES = {
    'numerical': [
        'idade', 'ano_curso', 'nota_media_geral', 
        'nota_semestre_1', 'disciplinas_aprovadas_s1'
    ],
    'categorical': [
        'genero', 'curso', 'estado_civil', 'bolsista', 
        'preocupacao_financeira', 'tem_depressao', 'tem_ansiedade', 
        'tem_ataque_panico', 'buscou_tratamento', 'pressao_academica', 'isolamento'
    ]
}

# --- MAPAS DE VALORES PARA RÓTULOS AMIGÁVEIS ---
CATEGORICAL_MAPS = {
    'genero': { 1: 'Masculino', 0: 'Feminino', 'Male': 'Masculino', 'Female': 'Feminino' },
    'bolsista': { 1.0: 'Sim', 0.0: 'Não', 1: 'Sim', 0: 'Não' },
    'tem_depressao': { 1.0: 'Sim', 0.0: 'Não', 1: 'Sim', 0: 'Não', 'Yes': 'Sim', 'No': 'Não' },
    'tem_ansiedade': { 1.0: 'Sim', 0.0: 'Não', 1: 'Sim', 0: 'Não', 'Yes': 'Sim', 'No': 'Não' },
    'tem_ataque_panico': { 1.0: 'Sim', 0.0: 'Não', 1: 'Sim', 0: 'Não', 'Yes': 'Sim', 'No': 'Não' }
}

# --- GERAÇÃO AUTOMÁTICA DO MAPA DE COLUNAS (Não mexer) ---
COLUNA_MAPA = {
    nome_possivel: nome_padrao 
    for nome_padrao, lista_nomes_possiveis in SCHEMA_PADRAO.items() 
    for nome_possivel in lista_nomes_possiveis
}