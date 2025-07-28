import dash
from dash import html

app = dash.Dash(__name__)

app.layout = html.Div(children=[
    html.H1(children='Hello Dash'),
    html.Div(children='''
        Dash: 一个用于构建分析型 Web 应用程序的 Python 框架。
    ''')
])

if __name__ == '__main__':
    app.run(debug=True)