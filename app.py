import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc

# 导入页面
from pages import home, page1, page2
from components import sidebar, header

# 初始化应用 - 添加 assets 配置
app = dash.Dash(
    __name__,
    suppress_callback_exceptions=True,
    external_stylesheets=["/assets/css/bootstrap.min.css"],  # 本地路径
    assets_folder='assets',
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)

# 确保静态文件服务已启用
app.css.config.serve_locally = True
app.scripts.config.serve_locally = True

# 其他代码保持不变...
app.title = "My Dash App"

# 应用布局 = 侧边栏 + 内容区域
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content'),
    # 存储共享数据
    dcc.Store(id='store-global-data')
])

# 注册页面
page_registry = {
    '/': home.layout,
    '/home': home.layout,
    '/view': page1.layout,
    '/update': page2.layout
}

# 回调函数 - 根据URL显示不同页面
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname')]
)
def display_page(pathname):
    # 获取对应页面布局
    layout = page_registry.get(pathname, home.layout)
    
    # 完整页面结构 = 页眉 + 侧边栏和内容
    return html.Div([
        header.create_header(),
        dbc.Container(
            dbc.Row([
                dbc.Col(sidebar.create_sidebar(), md=2),
                dbc.Col(layout, md=10)
            ]),
            fluid=True
        )
    ])

if __name__ == '__main__':
    app.run(debug=True)