import dash
from dash import dcc, html, callback
from dash.dependencies import Input, Output, State, ALL
import dash_bootstrap_components as dbc
import joblib
import pandas as pd

MODEL_PATH = 'models/salve_model.joblib'
METADATA_PATH = 'models/model_metadata.joblib'

# AGORA O LAYOUT É UMA FUNÇÃO
def create_layout():
    """
    Esta função é chamada pelo app.py para criar a página inteira do assistente,
    já com o formulário dinâmico dentro dela.
    """
    try:
        # A lógica de carregar os metadados e criar os elementos do formulário
        # foi movida para DENTRO da criação do layout.
        metadata = joblib.load(METADATA_PATH)
        numerical_features = metadata.get('numerical_features', [])
        categorical_features = metadata.get('categorical_features', [])
        encoder = metadata.get('one_hot_encoder')
        
        form_elements = []
        
        if numerical_features:
            form_elements.append(html.H5("Dados Numéricos", className="mt-3"))
            for feature in numerical_features:
                element = dbc.Row([
                    dbc.Label(feature.replace("_", " ").title(), html_for=feature, width=4),
                    dbc.Col(dbc.Input(id={'type': 'assist-input', 'index': feature}, type='number'), width=8)
                ], className="mb-3")
                form_elements.append(element)
            
        if categorical_features:
            form_elements.append(html.H5("Dados Categóricos", className="mt-4"))
            for i, feature in enumerate(categorical_features):
                options = [{'label': str(cat), 'value': str(cat)} for cat in encoder.categories_[i]]
                element = dbc.Row([
                    dbc.Label(feature.replace("_", " ").title(), html_for=feature, width=4),
                    dbc.Col(dcc.Dropdown(id={'type': 'assist-input', 'index': feature}, options=options, placeholder=f"Selecione {feature.replace('_', ' ')}"), width=8)
                ], className="mb-3")
                form_elements.append(element)
        
        # O formulário é construído aqui
        form_content = dbc.Form(form_elements)

    except FileNotFoundError:
        # Se o modelo não foi treinado, o formulário terá um alerta
        form_content = dbc.Alert("Modelo ou metadados não encontrados. Treine um modelo no Dashboard do Gestor primeiro.", color="warning")
    except Exception as e:
        form_content = dbc.Alert(f"Ocorreu um erro ao gerar o formulário: {e}", color="danger")

    # A função retorna o layout completo da página
    layout = html.Div([
        html.H2("Assistente Preditivo SALVE", className="mt-4"),
        html.P("Preencha os dados do aluno abaixo para obter a probabilidade de evasão com base no modelo treinado."),
        html.Hr(),
        dbc.Card(dbc.CardBody([
            form_content, # O formulário (ou o alerta) é inserido aqui
            dbc.Button("Analisar Risco de Evasão", id="predict-button-assist", color="success", className="mt-4"),
            dcc.Loading(id="loading-prediction-assist", children=dbc.Alert(id='prediction-output-assist', className="mt-3", is_open=False))
        ]))
    ])
    return layout

# O CALLBACK DE PREDIÇÃO CONTINUA IGUAL, POIS ELE É ACIONADO PELO BOTÃO, NÃO PELA URL
@callback(
    [Output('prediction-output-assist', 'children'), Output('prediction-output-assist', 'color'), Output('prediction-output-assist', 'is_open')],
    Input('predict-button-assist', 'n_clicks'),
    [State({'type': 'assist-input', 'index': ALL}, 'id'),
     State({'type': 'assist-input', 'index': ALL}, 'value')],
    prevent_initial_call=True
)
def get_prediction_with_encoding(n_clicks, ids, values):
    if any(v is None or v == '' for v in values): return "Por favor, preencha todos os campos.", "danger", True
    try:
        model = joblib.load(MODEL_PATH)
        metadata = joblib.load(METADATA_PATH)
        encoder, numerical_features, categorical_features = metadata['one_hot_encoder'], metadata['numerical_features'], metadata['categorical_features']
        input_dict = {item['index']: val for item, val in zip(ids, values)}
        numerical_inputs = {k: v for k, v in input_dict.items() if k in numerical_features}
        categorical_inputs = {k: v for k, v in input_dict.items() if k in categorical_features}
        df_numerical = pd.DataFrame([numerical_inputs], columns=numerical_features)
        df_categorical = pd.DataFrame([categorical_inputs], columns=categorical_features)
        encoded_categorical_data = encoder.transform(df_categorical)
        df_encoded = pd.DataFrame(encoded_categorical_data, columns=encoder.get_feature_names_out(categorical_features))
        final_input_df = pd.concat([df_numerical, df_encoded], axis=1)[model.feature_names_in_]
        probability = model.predict_proba(final_input_df)[0][1]
        risco, cor = ("Baixo", "success")
        if probability > 0.75: risco, cor = "Muito Alto", "danger"
        elif probability > 0.5: risco, cor = "Alto", "warning"
        return f"Probabilidade de Evasão: {probability:.2%} | Nível de Risco: {risco}", cor, True
    except Exception as e:
        return f"Ocorreu um erro ao fazer a predição: {e}", "danger", True