import dash
from dash import dcc, html, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from processing.model_trainer import DATA_PATH

# O DataFrame original carregado do arquivo. Ele será nossa base.
df_original = pd.DataFrame() 
categorical_cols, numerical_cols = [], []

try:
    df_original = pd.read_csv(DATA_PATH, low_memory=False)
    if 'Target' in df_original.columns:
        df_original['Target_str'] = df_original['Target'].map({1: 'Evadiu', 0: 'Permaneceu'})
    
    categorical_cols = [col for col in df_original.select_dtypes(include=['object', 'category']).columns if col != 'Target_str']
    numerical_cols = [col for col in df_original.select_dtypes(include='number').columns if col != 'Target']

except FileNotFoundError:
    print(f"AVISO em analise_causas.py: Arquivo '{DATA_PATH}' não encontrado.")


# O layout da página não precisa de alterações.
layout = dbc.Container([
    dbc.Row(dbc.Col(html.H2("Análise de Causas da Evasão (com Simulação em Tempo Real)"), width=12), className="mt-4 mb-4"),
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Taxa de Evasão por Fator Categórico"),
            dbc.CardBody([
                dbc.Label("Selecione um fator para análise:"),
                dcc.Dropdown(id='causas-cat-dropdown', options=categorical_cols, placeholder="Selecione um fator..."),
                dcc.Graph(id='causas-bar-chart')
            ])
        ]), md=6),
        dbc.Col(dbc.Card([
            dbc.CardHeader("Distribuição de Fatores Numéricos por Desfecho"),
            dbc.CardBody([
                dbc.Label("Selecione um fator para análise:"),
                dcc.Dropdown(id='causas-num-dropdown', options=numerical_cols, placeholder="Selecione um fator..."),
                dcc.Graph(id='causas-dist-chart')
            ])
        ]), md=6)
    ])
], fluid=True)


# --- Callbacks ATUALIZADOS para Interatividade em Tempo Real ---

@callback(
    Output('causas-bar-chart', 'figure'),
    [Input('causas-cat-dropdown', 'value'),
     Input('store-novo-aluno', 'data')] # <-- NOVO INPUT: "Escuta" o mensageiro
)
def update_bar_chart(selected_column, novo_aluno_data):
    # Trabalha com uma cópia para não alterar o dataframe original
    df_copy = df_original.copy()

    # --- LÓGICA DE SIMULAÇÃO EM TEMPO REAL ---
    if novo_aluno_data:
        print(f"[Análise] Recebeu dados do aluno simulado: {novo_aluno_data}")
        novo_aluno_data['Target_str'] = 'Simulado' 
        df_novo_aluno = pd.DataFrame([novo_aluno_data])
        df_copy = pd.concat([df_copy, df_novo_aluno], ignore_index=True)
    # -----------------------------------------

    if not selected_column or df_copy.empty:
        fig = go.Figure()
        fig.update_layout(title_text="Selecione um fator para visualizar", template="plotly_dark", xaxis=dict(visible=False), yaxis=dict(visible=False))
        return fig

    # A lógica de plotagem agora usa o df_copy (que pode conter o aluno simulado)
    evasion_rate = df_copy.groupby(selected_column)['Target_str'].apply(lambda x: (x == 'Evadiu').mean() * 100).reset_index(name='Taxa de Evasão (%)').sort_values('Taxa de Evasão (%)', ascending=False)
    fig = px.bar(evasion_rate, x='Taxa de Evasão (%)', y=selected_column, orientation='h', title=f'Taxa de Evasão por {selected_column.replace("_", " ").title()}', text_auto='.2f')
    fig.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
    fig.update_layout(template="plotly_dark", yaxis_title=selected_column.replace("_", " ").title())
    return fig


@callback(
    Output('causas-dist-chart', 'figure'),
    [Input('causas-num-dropdown', 'value'),
     Input('store-novo-aluno', 'data')] # <-- NOVO INPUT: "Escuta" o mensageiro
)
def update_dist_chart(selected_column, novo_aluno_data):
    df_copy = df_original.copy()

    # --- LÓGICA DE SIMULAÇÃO EM TEMPO REAL ---
    if novo_aluno_data:
        novo_aluno_data['Target_str'] = 'Simulado'
        df_novo_aluno = pd.DataFrame([novo_aluno_data])
        df_copy = pd.concat([df_copy, df_novo_aluno], ignore_index=True)
    # -----------------------------------------

    if not selected_column or df_copy.empty:
        fig = go.Figure()
        fig.update_layout(title_text="Selecione um fator para visualizar", template="plotly_dark", xaxis=dict(visible=False), yaxis=dict(visible=False))
        return fig

    # A lógica de plotagem agora usa o df_copy
    fig = px.histogram(
        df_copy,
        x=selected_column,
        color='Target_str',
        barmode='overlay',
        marginal='box',
        title=f'Distribuição de {selected_column.replace("_", " ").title()} por Desfecho',
        color_discrete_map={'Evadiu': '#FF5E5E', 'Permaneceu': '#5EFFF2', 'Simulado': '#F2FF5E'} # Adicionamos cor para o simulado
    )
    fig.update_layout(template="plotly_dark", legend_title_text='Desfecho')
    return fig