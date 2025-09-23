import dash
from dash import dcc, html, callback
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import joblib
import numpy as np
from sklearn.metrics import confusion_matrix
import sqlite3
import json

from processing.model_trainer import train_and_evaluate_model, DATA_PATH, MODEL_PATH

layout = dbc.Container([
    dbc.Row(dbc.Col(html.H2("Painel de Controle e Treinamento do Modelo"), width=12), className="mt-4"),
    dbc.Row(dbc.Col(html.P("Use o botão abaixo para treinar um modelo inicial a partir do arquivo CSV base."), width=12)),
    
    dbc.Row([
        dbc.Col([
            dbc.Button("Treinar Modelo a Partir do CSV", id="train-button-dash", color="primary", n_clicks=0, className="mb-3"),
            dcc.Loading(id="loading-train-output-dash", type="default", children=[
                dbc.Alert(id='train-status-dash', color="info", className="mt-2", is_open=False),
                html.H4("Métricas de Performance:", className="mt-4"),
                html.Div(id='model-metrics-dash')
            ])
        ], md=4),
        dbc.Col(dcc.Loading(id="loading-tpm-graph-dash", children=dcc.Graph(id='tpm-graph-dash')), md=8)
    ]),
    
    html.Hr(className="my-4"),
    html.H3("Aprendizagem Contínua", className="mt-4"),
    html.P("Use o botão abaixo para retreinar o modelo usando todos os dados históricos já coletados e etiquetados no banco de dados."),
    dbc.Button("Retreinar Modelo com Dados Históricos", id="retrain-button-dash", color="warning", n_clicks=0, className="mb-3"),
    dcc.Loading(id="loading-retrain-output", children=dbc.Alert(id='retrain-status-dash', is_open=False)),
], fluid=True)


@callback(
    [Output('train-status-dash', 'children'), Output('train-status-dash', 'is_open'), 
     Output('model-metrics-dash', 'children'), Output('tpm-graph-dash', 'figure')],
    Input('train-button-dash', 'n_clicks'),
    prevent_initial_call=True
)
def handle_initial_training(n_clicks):
    try:
        df_para_treino = pd.read_csv(DATA_PATH, low_memory=False)
        metrics, message = train_and_evaluate_model(df_para_treino)
        
        if metrics is None:
            # Cria um gráfico vazio em caso de erro para não quebrar o callback
            empty_fig = go.Figure().update_layout(template="plotly_dark", title_text="Falha no treinamento")
            return message, True, None, empty_fig

        metric_items = [dbc.ListGroupItem(f"{key}: {value}") for key, value in metrics.items()]
        
        model = joblib.load(MODEL_PATH)
        X, y = df_para_treino.drop('Target', axis=1), df_para_treino['Target']
        probabilities = model.predict_proba(X)[:, 1]
        
        thresholds = np.arange(0.01, 1.0, 0.01)
        tpm_metrics_list = []
        for thresh in thresholds:
            preds = (probabilities >= thresh).astype(int)
            tn, fp, fn, tp = confusion_matrix(y, preds, labels=[0, 1]).ravel()
            d_prec = tp / (tp + fp) if (tp + fp) > 0 else 0
            r_prec = tn / (tn + fn) if (tn + fn) > 0 else 0
            tpm_metrics_list.append({'Threshold': thresh, 'Precisão de Evasão': d_prec, 'Precisão de Retenção': r_prec})
            
        df_tpm = pd.DataFrame(tpm_metrics_list)
        fig = px.line(df_tpm, x='Threshold', y=['Precisão de Evasão', 'Precisão de Retenção'], title="Curva de Precisão vs. Limiar (TPM)")
        
        # --- CORREÇÃO APLICADA AQUI ---
        fig.update_layout(template="plotly_dark", height=500, legend_title_text='')
        
        return message, True, dbc.ListGroup(metric_items, flush=True), fig
        
    except Exception as e:
        empty_fig = go.Figure().update_layout(template="plotly_dark", title_text="Ocorreu um erro")
        return f"Erro no treinamento inicial: {e}", True, None, empty_fig

@callback(
    [Output('retrain-status-dash', 'children'), Output('retrain-status-dash', 'color'), 
     Output('retrain-status-dash', 'is_open')],
    Input('retrain-button-dash', 'n_clicks'),
    prevent_initial_call=True
)
def handle_retraining(n_clicks):
    try:
        conn = sqlite3.connect('salve_data.db')
        df_historico = pd.read_sql_query("SELECT * FROM historico_predicoes WHERE resultado_real IS NOT NULL", conn)
        conn.close()
        
        if df_historico.empty:
            return "Nenhum dado novo etiquetado para retreinamento.", "info", True
            
        dados_expandidos = df_historico['dados_aluno'].apply(json.loads).apply(pd.Series)
        df_para_treino = pd.concat([dados_expandidos, df_historico['resultado_real'].rename('Target')], axis=1)
        
        metrics, message = train_and_evaluate_model(df_para_treino)

        if metrics:
            return f"Retreinamento concluído! {message}", "success", True
        else:
            return f"Falha no retreinamento: {message}", "danger", True

    except Exception as e:
        return f"Ocorreu um erro durante o retreinamento: {e}", "danger", True