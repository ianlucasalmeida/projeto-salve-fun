from dash import dcc, html, callback
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
import joblib
import numpy as np
from sklearn.metrics import confusion_matrix

from processing.model_trainer import train_and_evaluate_model, DATA_PATH, MODEL_PATH

layout = dbc.Container([
    dbc.Row(dbc.Col(html.H2("Painel de Controle e Treinamento do Modelo"), width=12), className="mt-4"),
    dbc.Row(dbc.Col(html.P("Use o botão abaixo para carregar o dataset da pasta /data e treinar um novo modelo de previsão."), width=12)),
    
    dbc.Row([
        dbc.Col([
            dbc.Button("Carregar Dados & Treinar Modelo", id="train-button-dash", color="primary", n_clicks=0, className="mb-3"),
            dcc.Loading(
                id="loading-train-output-dash",
                type="default",
                children=[
                    dbc.Alert(id='train-status-dash', color="info", className="mt-2"),
                    html.H4("Métricas de Performance:", className="mt-4"),
                    html.Div(id='model-metrics-dash')
                ]
            )
        ], md=4),
        
        dbc.Col(
            dcc.Loading(id="loading-tpm-graph-dash", children=dcc.Graph(id='tpm-graph-dash')),
            md=8
        )
    ])
], fluid=True)


@callback(
    [Output('train-status-dash', 'children'),
     Output('model-metrics-dash', 'children'),
     Output('tpm-graph-dash', 'figure')],
    Input('train-button-dash', 'n_clicks'),
    prevent_initial_call=True
)
def handle_training_and_tpm(n_clicks):
    metrics, message = train_and_evaluate_model()
    
    if metrics is None:
        return message, None, {}
        
    metric_items = [dbc.ListGroupItem(f"{key}: {value}") for key, value in metrics.items()]
    
    try:
        model = joblib.load(MODEL_PATH)
        df = pd.read_csv(DATA_PATH, low_memory=False)
        X = df.drop('Target', axis=1)
        y = df['Target']
    except FileNotFoundError:
        return "Erro ao carregar dados/modelo para o gráfico TPM.", dbc.ListGroup(metric_items), {}

    probabilities = model.predict_proba(X)[:, 1]
    thresholds = np.arange(0.01, 1.0, 0.01)
    tpm_metrics_list = []

    for thresh in thresholds:
        preds = (probabilities >= thresh).astype(int)
        tn, fp, fn, tp = confusion_matrix(y, preds, labels=[0, 1]).ravel()
        dropout_precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        retention_precision = tn / (tn + fn) if (tn + fn) > 0 else 0
        
        tpm_metrics_list.append({
            'Threshold': thresh,
            'Precisão de Evasão': dropout_precision,
            'Precisão de Retenção': retention_precision
        })
    
    df_tpm = pd.DataFrame(tpm_metrics_list)
    fig = px.line(df_tpm, x='Threshold', y=['Precisão de Evasão', 'Precisão de Retenção'],
                  title="Curva de Precisão vs. Limiar de Probabilidade (TPM)",
                  labels={'value': 'Precisão', 'variable': 'Métrica'})
    
    # CORREÇÃO: Usando um template compatível com o tema do app
    fig.update_layout(template="vapor", height=500, legend_title_text='')
    
    return message, dbc.ListGroup(metric_items, flush=True), fig