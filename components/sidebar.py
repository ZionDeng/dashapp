import dash_bootstrap_components as dbc
from dash import html, dcc

def create_sidebar():
    return html.Div(
        className="sidebar",
        children=[
            html.H2("导航菜单", className="sidebar-header"),
            html.Hr(),
            dbc.Nav(
                [
                    dbc.NavLink("首页", href="/home", active="exact"),
                    dbc.NavLink("查看", href="/view", active="exact"),
                    dbc.NavLink("修改", href="/update", active="exact")
                ],
                vertical=True,
                pills=True,
            )
        ]
    )