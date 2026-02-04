import dash
from dash import dcc, html, Input, Output, callback, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
import requests
from dash import callback

# API服务器地址
API_BASE_URL = "http://localhost:8000"

def fetch_mover_data():
    """从API获取数据"""
    try:
        response = requests.get(f"{API_BASE_URL}/data")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"API请求失败: {response.status_code}")
            return get_default_data()
    except requests.exceptions.RequestException as e:
        print(f"连接API服务器失败: {e}")
        return get_default_data()

def get_default_data():
    """获取默认数据（当API不可用时）"""
    try:
        # 尝试从本地文件获取
        with open('config/data.json', 'r') as f:
            return json.load(f)
    except:
        # 返回基本结构
        return {
           "error": "无法获取数据"
        }

def update_data_via_api(path, value):
    """通过API更新数据"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/update",
            json={"path": path, "value": value}
        )
        if response.status_code == 200:
            return True, "更新成功"
        else:
            return False, f"API更新失败: {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"连接API服务器失败: {e}"

# 初始化数据
mover_data = fetch_mover_data()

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

def create_editable_switch(id_prefix, label, value, path):
    """创建可编辑的开关组件"""
    return dbc.Row([
        dbc.Col([
            html.Label(label, className="form-label"),
            dbc.Switch(
                id=f"{id_prefix}-switch",
                value=value,
                label="开启" if value else "关闭",
                className="ms-2"
            )
        ], width=6),
        dbc.Col([
            dbc.Button("更新", id=f"{id_prefix}-update-btn", color="primary", size="sm", className="mt-2"),
            dcc.Store(id=f"{id_prefix}-path", data=path),
            html.Div(id=f"{id_prefix}-status", className="small text-muted mt-1")
        ], width=6)
    ], className="mb-3")

def create_editable_input(id_prefix, label, value, path, unit=""):
    """创建可编辑的输入组件"""
    return dbc.Row([
        dbc.Col([
            html.Label(label, className="form-label"),
            dbc.Input(
                id=f"{id_prefix}-input",
                value=value,
                type="number" if isinstance(value, (int, float)) else "text",
                className="mb-2"
            ),
            html.Small(f"单位: {unit}", className="text-muted") if unit else None
        ], width=6),
        dbc.Col([
            dbc.Button("更新", id=f"{id_prefix}-update-btn", color="primary", size="sm", className="mt-3"),
            dcc.Store(id=f"{id_prefix}-path", data=path),
            html.Div(id=f"{id_prefix}-status", className="small text-muted mt-1")
        ], width=6)
    ], className="mb-3")

# 主布局
layout = dbc.Container([
    # 标题和选择器
    dbc.Row([
        dbc.Col([
            html.H1("Mover状态监控面板", className="text-center my-4"),
            dbc.Alert([
                html.I(className="fas fa-sync-alt me-2"),
                "实时数据 - 通过API获取",
                dbc.Button("刷新数据", id="refresh-btn", color="link", size="sm", className="float-end")
            ], color="info"),
            html.Hr()
        ])
    ]),
    
    # 类别选择器
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    "选择查看类别",
                    dbc.Badge("API连接正常", color="success", className="ms-2", id="api-status-badge")
                ]),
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
                            {"label": "📦 传输", "value": "trans"},
                            {"label": "✏️ 编辑", "value": "edit"}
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
    html.Div(id="category-content"),
    
    # 隐藏的存储组件，用于保存当前数据
    dcc.Store(id='mover-data-store', data=mover_data),
    
    # 定时刷新组件
    dcc.Interval(
        id='refresh-interval',
        interval=5000,  # 5秒刷新一次
        n_intervals=0
    )
], fluid=True)

# 回调函数
@callback(
    Output("category-content", "children"),
    [Input("category-selector", "value"),
     Input("refresh-btn", "n_clicks"),
     Input('refresh-interval', 'n_intervals')]
)
def update_content(selected_category, refresh_clicks, n_intervals):
    # 刷新数据
    global mover_data
    mover_data = fetch_mover_data()
    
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
    elif selected_category == "edit":
        return create_edit_tab()
    return html.Div("选择类别查看详细信息")

# API连接状态检查回调
@callback(
    Output("api-status-badge", "children"),
    Output("api-status-badge", "color"),
    Input('refresh-interval', 'n_intervals')
)
def update_api_status(n_intervals):
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=2)
        if response.status_code == 200:
            return "API连接正常", "success"
        else:
            return "API连接异常", "warning"
    except:
        return "API连接失败", "danger"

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

def create_edit_tab():
    """创建编辑标签页"""
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("编辑数据"),
                dbc.CardBody([
                    html.P("通过API修改数据，修改后将自动保存到文件", className="text-muted"),
                    html.Hr(),
                    
                    # 状态编辑
                    html.H5("系统状态", className="mt-3"),
                    create_editable_switch("initialized", "已初始化", mover_data["initialized"], "initialized"),
                    
                    html.Hr(),
                    
                    # 命令编辑
                    html.H5("命令设置", className="mt-3"),
                    create_editable_switch("forward", "前进", mover_data["command"]["forward"], "command/forward"),
                    create_editable_switch("backward", "后退", mover_data["command"]["backward"], "command/backward"),
                    create_editable_switch("fast", "快速模式", mover_data["command"]["fast"], "command/fast"),
                    create_editable_switch("slow", "慢速模式", mover_data["command"]["slow"], "command/slow"),
                    create_editable_input("speed", "速度", mover_data["command"]["speed"], "command/speed", "units"),
                    create_editable_input("distance", "距离", mover_data["command"]["distance"], "command/distance", "mm"),
                    create_editable_switch("running", "运行中", mover_data["command"]["running"], "command/running"),
                    
                    html.Hr(),
                    
                    # 驱动设置编辑
                    html.H5("驱动设置", className="mt-3"),
                    create_editable_switch("auto", "自动模式", mover_data["drive"]["auto"], "drive/auto"),
                    create_editable_input("fastSpeed", "快速速度", mover_data["drive"]["fastSpeed"], "drive/fastSpeed", "units"),
                    create_editable_input("slowSpeed", "慢速速度", mover_data["drive"]["slowSpeed"], "drive/slowSpeed", "units"),
                    create_editable_input("force", "力", mover_data["drive"]["force"], "drive/force", "N"),
                    create_editable_switch("enableForce", "启用力控制", mover_data["drive"]["enableForce"], "drive/enableForce"),
                    
                    html.Hr(),
                    
                    # 传输设置编辑
                    html.H5("传输设置", className="mt-3"),
                    create_editable_switch("outIdle", "输出空闲", mover_data["trans"]["outIdle"], "trans/outIdle"),
                    create_editable_switch("transmit", "传输中", mover_data["trans"]["transmit"], "trans/transmit"),
                    
                    # 批量操作
                    html.Hr(),
                    html.H5("批量操作", className="mt-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("重置数据", id="reset-btn", color="warning", className="me-2"),
                            dbc.Button("重新加载", id="reload-btn", color="secondary", className="me-2"),
                            dbc.Button("导出数据", id="export-btn", color="info")
                        ])
                    ]),
                    html.Div(id="batch-operation-status", className="mt-2")
                ])
            ])
        ])
    ])

# 创建编辑回调函数
def create_edit_callback(prefix, input_type="switch"):
    """动态创建编辑回调函数"""
    if input_type == "switch":
        @callback(
            Output(f"{prefix}-status", "children"),
            Input(f"{prefix}-update-btn", "n_clicks"),
            Input(f"{prefix}-switch", "value"),
            Input(f"{prefix}-path", "data")
        )
        def update_value(n_clicks, value, path):
            if n_clicks and n_clicks > 0:
                success, message = update_data_via_api(path, value)
                color = "success" if success else "danger"
                return html.Span(message, style={"color": color})
            return ""
    else:  # input
        @callback(
            Output(f"{prefix}-status", "children"),
            Input(f"{prefix}-update-btn", "n_clicks"),
            Input(f"{prefix}-input", "value"),
            Input(f"{prefix}-path", "data")
        )
        def update_value(n_clicks, value, path):
            if n_clicks and n_clicks > 0:
                # 转换类型
                try:
                    if isinstance(value, str) and value.replace('.', '', 1).isdigit():
                        if '.' in value:
                            value = float(value)
                        else:
                            value = int(value)
                except:
                    pass
                
                success, message = update_data_via_api(path, value)
                color = "success" if success else "danger"
                return html.Span(message, style={"color": color})
            return ""

# 创建所有编辑回调
create_edit_callback("initialized")
create_edit_callback("forward")
create_edit_callback("backward")
create_edit_callback("fast")
create_edit_callback("slow")
create_edit_callback("running")
create_edit_callback("auto")
create_edit_callback("enableForce")
create_edit_callback("outIdle")
create_edit_callback("transmit")

# 输入字段的回调
create_edit_callback("speed", "input")
create_edit_callback("distance", "input")
create_edit_callback("fastSpeed", "input")
create_edit_callback("slowSpeed", "input")
create_edit_callback("force", "input")

# 批量操作回调
@callback(
    Output("batch-operation-status", "children"),
    [Input("reset-btn", "n_clicks"),
     Input("reload-btn", "n_clicks"),
     Input("export-btn", "n_clicks")]
)
def batch_operations(reset_clicks, reload_clicks, export_clicks):
    ctx = dash.callback_context
    
    if not ctx.triggered:
        return ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    try:
        if button_id == "reset-btn" and reset_clicks:
            response = requests.post(f"{API_BASE_URL}/reset")
            if response.status_code == 200:
                return dbc.Alert("数据已重置为默认值", color="success")
            else:
                return dbc.Alert(f"重置失败: {response.status_code}", color="danger")
        
        elif button_id == "reload-btn" and reload_clicks:
            response = requests.get(f"{API_BASE_URL}/reload")
            if response.status_code == 200:
                return dbc.Alert("数据重新加载成功", color="success")
            else:
                return dbc.Alert(f"重新加载失败: {response.status_code}", color="danger")
        
        elif button_id == "export-btn" and export_clicks:
            response = requests.get(f"{API_BASE_URL}/export")
            if response.status_code == 200:
                data = response.json()
                # 创建一个JSON文件下载链接
                json_str = json.dumps(data, indent=2, ensure_ascii=False)
                timestamp = data.get('timestamp', 'export')
                return html.Div([
                    dbc.Alert("数据导出成功", color="success"),
                    html.A(
                        f"下载 {timestamp}.json",
                        href=f"data:application/json;charset=utf-8,{json_str}",
                        download=f"{timestamp}.json",
                        className="btn btn-outline-success mt-2"
                    )
                ])
            else:
                return dbc.Alert(f"导出失败: {response.status_code}", color="danger")
    
    except requests.exceptions.RequestException as e:
        return dbc.Alert(f"操作失败: {e}", color="danger")
    
    return ""