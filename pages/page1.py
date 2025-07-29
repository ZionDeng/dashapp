from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd

# 示例数据
df = pd.DataFrame({
    "城市": ["北京", "上海", "广州", "深圳"],
    "人口": [2154, 2424, 1530, 1303],
    "GDP": [5033, 4321, 2823, 2767]
})

fig = px.bar(df, x="城市", y="人口", title="城市人口统计")
fig.update_layout(
    height=500,                  # 固定高度
)
layout = html.Div([
    html.Div(id='page1-styles', style={'display': 'none'}),
    dcc.Location(id='page1-url', refresh=False),
    
    dbc.Container([
        html.H1("页面1 - 数据可视化"),
        dbc.Row([
            dbc.Col(dcc.Graph(figure=fig)),
            dbc.Col([
                html.H3("城市GDP排名"),
                html.Ul([html.Li(f"{row['城市']}: {row['GDP']}亿元") 
                         for _, row in df.sort_values('GDP', ascending=False).iterrows()])
            ])
        ])
    ], className="page-container")
])