from dash import html
import dash_bootstrap_components as dbc

def create_header():
    return dbc.Navbar(
        dbc.Container(
            [
                html.A(
                    dbc.Row(
                        [
                            dbc.Col(html.Img(src="/assets/logo.png", height="30px")),
                            dbc.Col(dbc.NavbarBrand("我的Dash应用", className="ms-2")),
                        ],
                        align="center",
                        className="g-0",
                    ),
                    href="/home",
                    style={"textDecoration": "none"},
                ),
                dbc.NavbarToggler(id="navbar-toggler"),
            ]
        ),
        color="primary",
        dark=True,
        className="app-header"
    )