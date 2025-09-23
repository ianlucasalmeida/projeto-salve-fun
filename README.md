# Plataforma SALVE - Análise Preditiva de Evasão Escolar

Bem-vindo à Plataforma SALVE (Sistema de Análise e Longevidade V discente com IA), uma aplicação web desenvolvida em Plotly Dash para a análise preditiva e controle da evasão escolar.

Este sistema permite processar e unificar múltiplos datasets de alunos, treinar um modelo de Machine Learning para prever o risco de evasão e oferecer interfaces interativas para gestores e tutores, viabilizando intervenções focadas e eficientes.

## Arquitetura do Projeto

O projeto é dividido em duas partes principais:

1.  **`data_mining_toolkit/`**: A "oficina de dados". É uma suíte de scripts Python responsável pela análise exploratória, harmonização, limpeza e unificação dos seus diversos datasets brutos. O resultado final desta toolkit é um único arquivo CSV limpo e pronto para o modelo.
2.  **`projeto-salve-dash/`**: A "aplicação web". É um projeto Plotly Dash autocontido que consome o CSV gerado pela toolkit para treinar modelos, exibir dashboards interativos e realizar predições individuais.

---

## Pré-requisitos

Antes de começar, garanta que você tenha os seguintes softwares instalados no seu sistema:

* **Python** (versão **3.12** é a recomendada para máxima compatibilidade com as bibliotecas).
* **pip** (geralmente vem com o Python).
* **venv** (geralmente vem com o Python).
* **Git** (para controle de versão).

---

## Guia de Instalação e Execução

Siga os passos abaixo na ordem correta para configurar e executar todo o projeto.

### Parte 1: Executando a `data_mining_toolkit` (A Preparação dos Dados)

O objetivo desta parte é processar seus arquivos CSV brutos e gerar o arquivo `base_csv.csv`.

1.  **Prepare os Dados de Entrada:**
    * Coloque todos os seus arquivos CSV brutos (ex: `dataset.csv`, `MentalHealthSurvey.csv`, etc.) dentro da pasta `data_mining_toolkit/input_datasets/`.

2.  **Navegue até a Pasta da Toolkit:**
    * Abra seu terminal e navegue até o diretório da toolkit:
      ```bash
      cd caminho/para/projeto-salve/data_mining_toolkit
      ```

3.  **Crie e Ative o Ambiente Virtual:**
    ```bash
    # Crie o ambiente usando Python 3.12 (recomendado)
    python3.12 -m venv venv

    # Ative o ambiente
    source venv/bin/activate
    ```

4.  **Instale as Dependências da Toolkit:**
    * Crie um arquivo `requirements.txt` dentro de `data_mining_toolkit/` com o seguinte conteúdo:
      ```txt
      pandas
      scikit-learn
      thefuzz
      python-Levenshtein
      ```
    * Em seguida, instale as dependências:
      ```bash
      pip install -r requirements.txt
      ```

5.  **Configure a Mineração:**
    * Abra o arquivo `data_mining_toolkit/config.py` em um editor de texto.
    * **Este é o passo mais importante:** ajuste os dicionários `SCHEMA_PADRAO` e `FEATURE_TYPES` para mapear corretamente as colunas dos seus datasets e definir seus tipos (numérico ou categórico).

6.  **Execute o Script de Construção da Base:**
    * Com tudo configurado, execute o script principal:
      ```bash
      python 02_build_enriched_base.py
      ```

7.  **Verifique o Resultado:**
    * Ao final da execução, o script deve ter criado o arquivo `base_csv.csv` dentro da pasta `projeto-salve/projeto-salve-dash/data/`. Se o arquivo está lá, a primeira parte foi um sucesso.

### Parte 2: Executando a `projeto-salve-dash` (A Aplicação Web)

Agora, com os dados prontos, vamos iniciar a interface interativa.

1.  **Navegue até a Pasta da Aplicação:**
    * No mesmo terminal, navegue para o diretório da aplicação Dash:
      ```bash
      # Se você está em data_mining_toolkit
      cd ../projeto-salve-dash
      ```

2.  **Crie e Ative o Ambiente Virtual:**
    ```bash
    # Crie o ambiente
    python3.12 -m venv venv

    # Ative o ambiente
    source venv/bin/activate
    ```

3.  **Instale as Dependências da Aplicação:**
    * O arquivo `requirements.txt` já deve estar nesta pasta. Execute:
      ```bash
      pip install -r requirements.txt
      ```

4.  **Inicie a Aplicação:**
    ```bash
    python app.py
    ```

5.  **Acesse no Navegador:**
    * O terminal mostrará uma mensagem indicando que o servidor está rodando. Abra seu navegador de internet e acesse o endereço:
      **`http://127.0.0.1:8050`**

---

## Como Usar a Aplicação

1.  **Dashboard Gestor:**
    * Ao acessar a aplicação, você estará nesta página.
    * Clique no botão **"Carregar Dados & Treinar Modelo"**. Isso irá ler o `base_csv.csv`, treinar o modelo de IA e exibir as métricas de performance e o gráfico TPM.

2.  **Análise de Causas:**
    * Clique no link na barra de navegação.
    * Use os menus suspensos para explorar interativamente as taxas de evasão e a distribuição dos dados, entendendo melhor os motivos por trás da evasão.

3.  **Assistente Preditivo:**
    * Após treinar um modelo, clique no link na barra de navegação.
    * A página irá gerar um formulário dinâmico baseado nas features do modelo treinado.
    * Preencha os dados e clique em "Analisar Risco de Evasão" para obter uma predição individual.

## Tecnologias Utilizadas

* **Backend & Frontend:** Python, Plotly Dash, Dash Bootstrap Components
* **Análise de Dados:** Pandas
* **Machine Learning:** Scikit-learn, Joblib