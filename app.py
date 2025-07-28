import dash
from dash import dcc, html
from dash.dependencies import Input, Output

app = dash.Dash(__name__, suppress_callback_exceptions=True)

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

index_page = html.Div([
    dcc.Link('前往页面1', href='/page-1'),
    html.Br(),
    dcc.Link('前往页面2', href='/page-2'),
])

page_1_layout = html.Div([
    html.H1('页面 1'),
    dcc.Link('返回首页', href='/'),
])

page_2_layout = html.Div([
    html.H1('页面 2'),
    dcc.Link('返回首页', href='/'),
])

@app.callback(Output('page-content', 'children'),
              Input('url', 'pathname'))
def display_page(pathname):
    if pathname == '/page-1':
        return page_1_layout
    elif pathname == '/page-2':
        return page_2_layout
    else:
        return index_page

if __name__ == '__main__':
    app.run(debug=True)