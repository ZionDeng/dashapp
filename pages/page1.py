import dash
from dash import dcc, html, Input, Output, callback, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
from dash import callback
with open('config/data.json', 'r') as f:
    mover_data = json.load(f)
# 示例数据（使用您提供的JSON）

# 布局组件
def create_status_indicator(value, label):
    color = "success" if value else "danger"
    icon = "check-circle" if value else "x-circle"
    return dbc.Col([
        html.Div([
            html.I(className=f"fas fa-{icon} me-2"),
            label
        ], className=f"alert alert-{color} py-2 mb-2")
    ], width=6, md=4, lg=3)

def create_numeric_display(value, label, unit=""):
    return dbc.Col([
        html.Div([
            html.H5(label, className="text-muted mb-1"),
            html.H3(f"{value} {unit}", className="text-primary")
        ], className="card p-3 text-center")
    ], width=6, md=4, lg=3)

# 主布局
layout = dbc.Container([
    # 标题和选择器
    dbc.Row([
        dbc.Col([
            html.H1("Mover状态监控面板", className="text-center my-4"),
            html.Hr()
        ])
    ]),
    
    # 类别选择器
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("选择查看类别"),
                dbc.CardBody([
                    dbc.RadioItems(
                        id="category-selector",
                        options=[
                            {"label": "📊 概览", "value": "overview"},
                            {"label": "🔧 状态", "value": "state"},
                            {"label": "🚦 运行状态", "value": "status"},
                            {"label": "📡 传感器", "value": "sensors"},
                            {"label": "⚙️ 命令", "value": "command"},
                            {"label": "🏎️ 驱动", "value": "drive"},
                            {"label": "📦 传输", "value": "trans"}
                        ],
                        value="overview",
                        inline=True,
                        className="btn-group"
                    )
                ])
            ])
        ])
    ], className="mb-4"),
    
    # 内容显示区域
    html.Div(id="category-content")
], fluid=True)

# 回调函数
@callback(
    Output("category-content", "children"),
    Input("category-selector", "value")
)
def update_content(selected_category):
    if selected_category == "overview":
        return create_overview_tab()
    elif selected_category == "state":
        return create_state_tab()
    elif selected_category == "status":
        return create_status_tab()
    elif selected_category == "sensors":
        return create_sensors_tab()
    elif selected_category == "command":
        return create_command_tab()
    elif selected_category == "drive":
        return create_drive_tab()
    elif selected_category == "trans":
        return create_trans_tab()
    return html.Div("选择类别查看详细信息")

# 各个类别的标签页内容
def create_overview_tab():
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("系统概览"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(mover_data["initialized"], "已初始化"),
                        create_status_indicator(mover_data["state"]["thingExist"], "物体存在"),
                    ]),
                    html.Hr(),
                    dbc.Row([
                        create_numeric_display(mover_data["command"]["speed"], "当前速度", "units"),
                        create_numeric_display(mover_data["command"]["distance"], "距离", "mm"),
                        create_numeric_display(mover_data["drive"]["force"], "力", "N"),
                        create_numeric_display(mover_data["state"]["error"], "错误码", "")
                    ])
                ])
            ])
        ])
    ])

def create_state_tab():
    state_data = mover_data["state"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("状态信息"),
                dbc.CardBody([
                    dash_table.DataTable(
                        columns=[{"name": "参数", "id": "param"}, {"name": "值", "id": "value"}],
                        data=[{"param": k, "value": str(v)} for k, v in state_data.items()],
                        style_cell={'textAlign': 'left'},
                        style_header={'fontWeight': 'bold'}
                    )
                ])
            ])
        ])
    ])

def create_status_tab():
    status_data = mover_data["status"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("运行状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(status_data["stop"], "停止"),
                        create_status_indicator(status_data["start"], "启动"),
                        create_status_indicator(status_data["fast"], "快速"),
                        create_status_indicator(status_data["wait"], "等待")
                    ]),
                    dbc.Row([
                        create_status_indicator(status_data["slow"], "慢速"),
                        create_status_indicator(status_data["opareaOperate"], "操作区域运行"),
                        create_status_indicator(status_data["opareaMoved"], "操作区域移动"),
                        create_status_indicator(status_data["allowUnlift"], "允许解除")
                    ])
                ])
            ])
        ])
    ])

def create_sensors_tab():
    sensors_data = mover_data["sensors"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("传感器状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(sensors_data["lower"], "下限传感器"),
                        create_status_indicator(sensors_data["upper"], "上限传感器"),
                        create_status_indicator(sensors_data["infeed"], "进料传感器"),
                        create_status_indicator(sensors_data["outfeed"], "出料传感器")
                    ]),
                    html.Hr(),
                    html.H5("信号状态", className="mt-3"),
                    dbc.Row([
                        dbc.Col([
                            dash_table.DataTable(
                                columns=[
                                    {"name": "信号", "id": "signal"},
                                    {"name": "减速", "id": "slowDown"},
                                    {"name": "到位", "id": "inPosition"},
                                    {"name": "超程", "id": "overTravel"}
                                ],
                                data=[
                                    {
                                        "signal": f"信号 {i+1}",
                                        "slowDown": "✅" if sig["slowDown"] else "❌",
                                        "inPosition": "✅" if sig["inPosition"] else "❌",
                                        "overTravel": "✅" if sig["overTravel"] else "❌"
                                    }
                                    for i, sig in enumerate(sensors_data["signals"])
                                ],
                                style_cell={'textAlign': 'center'},
                                style_header={'fontWeight': 'bold'}
                            )
                        ], width=12)
                    ])
                ])
            ])
        ])
    ])

def create_command_tab():
    command_data = mover_data["command"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("命令信息"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(command_data["forward"], "前进"),
                        create_status_indicator(command_data["backward"], "后退"),
                        create_status_indicator(command_data["fast"], "快速"),
                        create_status_indicator(command_data["slow"], "慢速")
                    ]),
                    html.Hr(),
                    dbc.Row([
                        create_numeric_display(command_data["speed"], "速度", "units"),
                        create_numeric_display(command_data["distance"], "距离", "mm"),
                        create_status_indicator(command_data["running"], "运行中")
                    ])
                ])
            ])
        ])
    ])

def create_drive_tab():
    drive_data = mover_data["drive"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("驱动设置"),
                dbc.CardBody([
                    dash_table.DataTable(
                        columns=[{"name": "参数", "id": "param"}, {"name": "值", "id": "value"}, {"name": "单位", "id": "unit"}],
                        data=[
                            {"param": "自动模式", "value": str(drive_data["auto"]), "unit": ""},
                            {"param": "快速速度", "value": drive_data["fastSpeed"], "unit": "units"},
                            {"param": "慢速速度", "value": drive_data["slowSpeed"], "unit": "units"},
                            {"param": "最大距离", "value": drive_data["maxDistance"], "unit": "mm"},
                            {"param": "最大延迟", "value": drive_data["maxDelay"], "unit": "ms"},
                            {"param": "超时延迟", "value": drive_data["overDelay"], "unit": "ms"},
                            {"param": "延迟时间", "value": drive_data["delayTime"], "unit": "ms"},
                            {"param": "力", "value": drive_data["force"], "unit": "N"},
                            {"param": "启用力控制", "value": str(drive_data["enableForce"]), "unit": ""},
                            {"param": "联锁", "value": str(drive_data["interlocked"]), "unit": ""}
                        ],
                        style_cell={'textAlign': 'left'},
                        style_header={'fontWeight': 'bold'}
                    )
                ])
            ])
        ])
    ])

def create_trans_tab():
    trans_data = mover_data["trans"]
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("传输状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(trans_data["outIdle"], "输出空闲"),
                        create_status_indicator(trans_data["outlet"], "输出口"),
                        create_status_indicator(trans_data["transmit"], "传输中"),
                        create_status_indicator(trans_data["unload"], "卸载")
                    ]),
                    dbc.Row([
                        create_status_indicator(trans_data["handover"], "交接"),
                        create_status_indicator(trans_data["inIdle"], "输入空闲"),
                        create_status_indicator(trans_data["readyIn"], "准备输入"),
                        create_status_indicator(trans_data["load"], "加载")
                    ]),
                    html.Hr(),
                    dbc.Row([
                        dbc.Col([
                            html.H5("输入物体信息"),
                            dash_table.DataTable(
                                columns=[{"name": "属性", "id": "prop"}, {"name": "值", "id": "value"}],
                                data=[{"prop": k, "value": v} for k, v in trans_data["thingIn"].items()],
                                style_cell={'textAlign': 'left'}
                            )
                        ], width=6),
                        dbc.Col([
                            html.H5("输出物体信息"),
                            dash_table.DataTable(
                                columns=[{"name": "属性", "id": "prop"}, {"name": "值", "id": "value"}],
                                data=[{"prop": k, "value": v} for k, v in trans_data["thingOut"].items()],
                                style_cell={'textAlign': 'left'}
                            )
                        ], width=6)
                    ])
                ])
            ])
        ])
    ])

