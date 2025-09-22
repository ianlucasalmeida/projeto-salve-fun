import dash
from dash import dcc, html, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd

from processing.model_trainer import DATA_PATH

df = pd.DataFrame() 
categorical_cols, numerical_cols = [], []

try:
    df = pd.read_csv(DATA_PATH, low_memory=False)
    if 'Target' in df.columns:
        df['Target_str'] = df['Target'].map({1: 'Evadiu', 0: 'Permaneceu'})

    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    if 'Target_str' in categorical_cols:
        categorical_cols.remove('Target_str')

    numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
    if 'Target' in numerical_cols:
        numerical_cols.remove('Target')

except FileNotFoundError:
    print(f"AVISO em analise_causas.py: Arquivo '{DATA_PATH}' não encontrado.")

layout = dbc.Container([
    dbc.Row(dbc.Col(html.H2("Análise de Causas da Evasão"), width=12), className="mt-4 mb-4"),

    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Taxa de Evasão por Fator Categórico"),
            dbc.CardBody([
                dbc.Label("Selecione um fator para análise:"),
                dcc.Dropdown(
                    id='causas-cat-dropdown',
                    options=categorical_cols,
                    placeholder="Selecione um fator..."
                ),
                dcc.Graph(id='causas-bar-chart')
            ])
        ]), md=6),

        dbc.Col(dbc.Card([
            dbc.CardHeader("Distribuição de Fatores Numéricos por Desfecho"),
            dbc.CardBody([
                dbc.Label("Selecione um fator para análise:"),
                dcc.Dropdown(
                    id='causas-num-dropdown',
                    options=numerical_cols,
                    placeholder="Selecione um fator..."
                ),
                dcc.Graph(id='causas-dist-chart')
            ])
        ]), md=6)
    ], className="mb-4")

], fluid=True)


@callback(
    Output('causas-bar-chart', 'figure'),
    Input('causas-cat-dropdown', 'value')
)
def update_bar_chart(selected_column):
    if selected_column is None or df.empty:
        return px.bar(title="Selecione um fator para visualizar").update_layout(template="vapor")

    evasion_rate = df.groupby(selected_column)['Target_str'].apply(lambda x: (x == 'Evadiu').mean() * 100).reset_index(name='Taxa de Evasão (%)').sort_values('Taxa de Evasão (%)', ascending=False)
    fig = px.bar(evasion_rate, x='Taxa de Evasão (%)', y=selected_column, orientation='h', title=f'Taxa de Evasão por {selected_column.replace("_", " ").title()}', text_auto='.2f')
    fig.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
    fig.update_layout(template="vapor", yaxis_title=selected_column.replace("_", " ").title())
    return fig

@callback(
    Output('causas-dist-chart', 'figure'),
    Input('causas-num-dropdown', 'value')
)
def update_dist_chart(selected_column):
    if selected_column is None or df.empty:
        return px.histogram(title="Selecione um fator para visualizar").update_layout(template="vapor")

    fig = px.histogram(
        df,
        x=selected_column,
        color='Target_str',
        barmode='overlay',
        marginal='box',
        title=f'Distribuição de {selected_column.replace("_", " ").title()} por Desfecho',
        color_discrete_map={'Evadiu': '#FF5E5E', 'Permaneceu': '#5EFFF2'}
    )
    fig.update_layout(template="vapor", legend_title_text='Desfecho')
    return fig