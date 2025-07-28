import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd

# 示例数据
df = pd.DataFrame({
    "水果": ["苹果", "橙子", "香蕉", "苹果", "橙子", "香蕉"],
    "数量": [4, 1, 2, 2, 4, 5],
    "城市": ["北京", "北京", "北京", "上海", "上海", "上海"]
})

fig = px.bar(df, x="水果", y="数量", color="城市", barmode="group")

app = dash.Dash(__name__)

app.layout = html.Div(children=[
    html.H1(children='水果销售情况'),
    
    html.Div(children='''
        各城市水果销售对比
    '''),
    
    dcc.Graph(
        id='example-graph',
        figure=fig
    )
])

if __name__ == '__main__':
    app.run(debug=True)