from dash import html, dcc
import dash_bootstrap_components as dbc

layout = html.Div([
    # 方式1：通过隐藏Div触发CSS加载
    html.Div(id='home-styles', style={'display': 'none'}),
    
    # 方式2：直接链接CSS文件（确保路径正确）
    html.Link(
        rel='stylesheet',
        href='/assets/home.css'  # 路径以 /assets/ 开头
    ),
    
    # 页面内容
    dbc.Container([
        html.H1("欢迎来到首页", className="page-title"),
        html.P("这是一个使用Dash构建的多页面应用模板。"),
    ], className="page-container")
])