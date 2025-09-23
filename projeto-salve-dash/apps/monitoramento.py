import dash
from dash import dcc, html, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sqlite3
import json

DB_NAME = 'salve_data.db'

layout = dbc.Container([
    dbc.Row(dbc.Col(html.H2("Monitoramento de Performance e Insights do Modelo"), width=12), className="mt-4 mb-4"),
    dbc.Row([
        dbc.Col(dcc.Loading(dcc.Graph(id='performance-graph')), md=6),
        dbc.Col(dcc.Loading(dcc.Graph(id='feature-drift-graph')), md=6),
    ])
], fluid=True)


@callback(
    [Output('performance-graph', 'figure'),
     Output('feature-drift-graph', 'figure')],
    Input('url', 'pathname') # Atualiza quando a página é carregada
)
def update_monitoring_page(pathname):
    if pathname != '/monitoramento':
        return dash.no_update, dash.no_update

    try:
        conn = sqlite3.connect(DB_NAME)
        df_perf = pd.read_sql_query("SELECT * FROM performance_modelos ORDER BY timestamp_treinamento ASC", conn)
        conn.close()
    except Exception as e:
        print(f"Erro ao ler banco de dados de performance: {e}")
        # Retorna gráficos vazios em caso de erro
        fig_empty = go.Figure().update_layout(template="plotly_dark", title_text="Dados de performance não encontrados")
        return fig_empty, fig_empty

    if df_perf.empty:
        fig_empty = go.Figure().update_layout(template="plotly_dark", title_text="Nenhum modelo foi treinado ainda")
        return fig_empty, fig_empty

    # Gráfico 1: Evolução da Performance
    fig_perf = px.line(
        df_perf, 
        x='timestamp_treinamento', 
        y=['f1_score', 'precisao', 'recall'],
        title="Evolução da Performance do Modelo",
        labels={'value': 'Score', 'timestamp_treinamento': 'Data do Treinamento', 'variable': 'Métrica'},
        markers=True
    )
    # --- CORREÇÃO APLICADA AQUI ---
    fig_perf.update_layout(template="plotly_dark")

    # Gráfico 2: Drift de Importância das Features
    fig_drift = go.Figure().update_layout(template="plotly_dark", title_text="Aguardando pelo menos 2 modelos para comparar")
    if len(df_perf) >= 2:
        # Compara o último modelo com o penúltimo
        last_model_features = json.loads(df_perf.iloc[-1]['importancia_features'])
        prev_model_features = json.loads(df_perf.iloc[-2]['importancia_features'])
        
        df_last = pd.Series(last_model_features, name='Modelo Atual').reset_index()
        df_prev = pd.Series(prev_model_features, name='Modelo Anterior').reset_index()
        
        df_drift = pd.merge(df_last, df_prev, on='index', how='outer').fillna(0)
        df_drift.rename(columns={'index': 'Feature'}, inplace=True)
        
        # Derrete o dataframe para o formato longo, ideal para o px.bar
        df_melted = pd.melt(df_drift, id_vars=['Feature'], value_vars=['Modelo Atual', 'Modelo Anterior'],
                            var_name='Versão do Modelo', value_name='Importância')
        
        fig_drift = px.bar(
            df_melted,
            x='Feature', 
            y='Importância', 
            color='Versão do Modelo', 
            barmode='group',
            title="Mudança na Importância das Features (Drift)"
        )
        # --- CORREÇÃO APLICADA AQUI ---
        fig_drift.update_layout(template="plotly_dark")

    return fig_perf, fig_drift