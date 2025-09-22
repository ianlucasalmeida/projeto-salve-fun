import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc

from apps import dashboard, assistente, analise_causas

# Tema VAPOR é uma excelente opção escura e moderna
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.VAPOR], suppress_callback_exceptions=True)
server = app.server
app.title = "Plataforma SALVE"

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Dashboard Gestor", href="/dashboard")),
            dbc.NavItem(dbc.NavLink("Análise de Causas", href="/analise-causas")),
            dbc.NavItem(dbc.NavLink("Assistente Preditivo", href="/assistente")),
        ],
        brand="Plataforma SALVE",
        brand_href="/",
        color="primary",
        dark=True,
    ),
    html.Div(id='page-content', className='p-4')
])

@app.callback(Output('page-content', 'children'),
              Input('url', 'pathname'))
def display_page(pathname):
    if pathname == '/assistente':
        return assistente.layout
    elif pathname == '/analise-causas':
        return analise_causas.layout
    else:
        return dashboard.layout

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)