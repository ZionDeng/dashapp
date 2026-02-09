import dash
from dash import dcc, html, Input, Output, State, callback, dash_table, ctx
import dash_bootstrap_components as dbc
import json
import os
from datetime import datetime
import requests

# API服务器地址
API_BASE_URL = "http://localhost:8000"

# 初始化应用

# 加载数据
def load_data():
    try:
        response = requests.get(f"{API_BASE_URL}/data")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"API请求失败: {e}")
        return {}

def save_data(data):
    """通过API保存数据"""
    try:
        # 遍历所有需要修改的字段
        saved_paths = []
        for field_id, value in data.items():
            # 构造路径和值
            if "/" in field_id:
                path = field_id
            else:
                # 处理嵌套路径
                parts = field_id.replace("[", "/").replace("]", "").replace("-", "/").split("/")
                path = "/".join(parts)
            
            # 通过API更新
            update_response = requests.post(
                f"{API_BASE_URL}/update",
                json={"path": path, "value": value}
            )
            
            if update_response.status_code == 200:
                saved_paths.append(path)
            else:
                print(f"更新 {path} 失败: {update_response.status_code} - {update_response.text}")
        
        return True if saved_paths else False
    except Exception as e:
        print(f"保存数据时发生错误: {e}")
        return False

def update_via_api(path, value):
    """通过API更新单个值"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/update",
            json={"path": path, "value": value}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        error_msg = f"更新失败: "
        if e.response.status_code == 403:
            error_msg += "自动模式下禁止修改数据，请先将auto设置为false"
        else:
            error_msg += str(e)
        return {"error": error_msg}
    except requests.exceptions.RequestException as e:
        return {"error": f"API请求失败: {str(e)}"}

def reload_via_api():
    """通过API重新加载数据"""
    try:
        response = requests.get(f"{API_BASE_URL}/reload")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"重新加载失败: {e}")
        return {}

# 初始数据
mover_data = load_data()

# 布局组件
def create_editable_field(key, value, parent_key=None, depth=0):
    """创建可编辑字段"""
    field_id = f"{parent_key}-{key}" if parent_key else key
    
    if isinstance(value, bool):
        return dbc.Row([
            dbc.Col(html.Label(key, className="fw-bold"), width=4),
            dbc.Col(
                dbc.Select(
                    id={"type": "input-field", "index": field_id},
                    options=[
                        {"label": "True", "value": "true"},
                        {"label": "False", "value": "false"}
                    ],
                    value="true" if value else "false",
                    className="form-select-sm"
                ),
                width=8
            )
        ], className="mb-2")
    
    elif isinstance(value, (int, float)):
        return dbc.Row([
            dbc.Col(html.Label(key, className="fw-bold"), width=4),
            dbc.Col(
                dbc.Input(
                    id={"type": "input-field", "index": field_id},
                    type="number",
                    value=value,
                    className="form-control-sm"
                ),
                width=8
            )
        ], className="mb-2")
    
    elif isinstance(value, str):
        return dbc.Row([
            dbc.Col(html.Label(key, className="fw-bold"), width=4),
            dbc.Col(
                dbc.Input(
                    id={"type": "input-field", "index": field_id},
                    type="text",
                    value=value,
                    className="form-control-sm"
                ),
                width=8
            )
        ], className="mb-2")
    
    elif isinstance(value, list):
        children = []
        for i, item in enumerate(value):
            if isinstance(item, dict):
                children.append(html.H6(f"信号 {i+1}", className="mt-3"))
                for sub_key, sub_value in item.items():
                    children.append(
                        create_editable_field(sub_key, sub_value, f"{field_id}[{i}]", depth+1)
                    )
            else:
                children.append(
                    create_editable_field(f"{key}[{i}]", item, parent_key, depth+1)
                )
        return html.Div(children)
    
    elif isinstance(value, dict):
        children = []
        for sub_key, sub_value in value.items():
            if depth < 2:  # 限制嵌套深度显示
                children.append(
                    create_editable_field(sub_key, sub_value, key, depth+1)
                )
            else:
                # 对于深度嵌套，显示为JSON文本
                children.append(
                    dbc.Row([
                        dbc.Col(html.Label(sub_key, className="fw-bold"), width=4),
                        dbc.Col(
                            dcc.Textarea(
                                id={"type": "input-field", "index": f"{field_id}-{sub_key}"},
                                value=json.dumps(sub_value, indent=2),
                                style={'width': '100%', 'height': '100px', 'fontFamily': 'monospace'},
                                className="form-control"
                            ),
                            width=8
                        )
                    ], className="mb-2")
                )
        return html.Div(children)
    
    return html.Div(f"Unsupported type: {type(value)}")

# 创建修改表单
def create_edit_form(data, category):
    if category == "sensors":
        return create_sensors_edit_form(data["sensors"])
    elif category == "state":
        return create_state_edit_form(data["state"])
    elif category == "status":
        return create_status_edit_form(data["status"])
    elif category == "trans":
        return create_trans_edit_form(data["trans"])
    elif category == "command":
        return create_command_edit_form(data["command"])
    elif category == "drive":
        return create_drive_edit_form(data["drive"])
    else:
        return create_general_edit_form(data, category)

def create_general_edit_form(data, category):
    return html.Div([
        html.H4(f"编辑 {category}", className="mb-3"),
        create_editable_field(category, data.get(category, {}))
    ])

def create_sensors_edit_form(sensors_data):
    children = []
    
    # 基本传感器
    basic_sensors = ["lower", "upper", "infeed", "outfeed", "nextInfeed"]
    for sensor in basic_sensors:
        children.append(
            create_editable_field(sensor, sensors_data.get(sensor, False), "sensors")
        )
    
    # 信号列表
    children.append(html.H5("信号列表", className="mt-4"))
    signals = sensors_data.get("signals", [])
    for i, signal in enumerate(signals):
        children.append(html.H6(f"信号 {i+1}", className="mt-3"))
        for key in ["slowDown", "inPosition", "overTravel"]:
            children.append(
                create_editable_field(key, signal.get(key, False), f"signals[{i}]")
            )
    
    return html.Div([
        html.H4("编辑传感器", className="mb-3"),
        html.Div(children)
    ])

def create_state_edit_form(state_data):
    return html.Div([
        html.H4("编辑状态", className="mb-3"),
        create_editable_field("state", state_data)
    ])

def create_status_edit_form(status_data):
    return html.Div([
        html.H4("编辑运行状态", className="mb-3"),
        create_editable_field("status", status_data)
    ])

def create_trans_edit_form(trans_data):
    children = []
    
    # 基本传输状态
    basic_states = ["outIdle", "outlet", "transmit", "unload", "handover", 
                    "inIdle", "readyIn", "load"]
    for state in basic_states:
        children.append(
            create_editable_field(state, trans_data.get(state, False), "trans")
        )
    
    # 物体信息
    children.append(html.H5("输入物体信息", className="mt-4"))
    thing_in = trans_data.get("thingIn", {})
    for key, value in thing_in.items():
        children.append(
            create_editable_field(key, value, "trans-thingIn")
        )
    
    children.append(html.H5("输出物体信息", className="mt-4"))
    thing_out = trans_data.get("thingOut", {})
    for key, value in thing_out.items():
        children.append(
            create_editable_field(key, value, "trans-thingOut")
        )
    
    return html.Div([
        html.H4("编辑传输状态", className="mb-3"),
        html.Div(children)
    ])

def create_command_edit_form(command_data):
    return html.Div([
        html.H4("编辑命令", className="mb-3"),
        create_editable_field("command", command_data)
    ])

def create_drive_edit_form(drive_data):
    return html.Div([
        html.H4("编辑驱动设置", className="mb-3"),
        create_editable_field("drive", drive_data)
    ])

# 主布局
layout = dbc.Container([
    dcc.Store(id='data-store', data=mover_data),
    dcc.Store(id='modified-data', data={}),
    dcc.Interval(id='auto-save-interval', interval=30000, n_intervals=0),  # 30秒自动保存
    dcc.Store(id='api-status', data={'last_error': None}),
    
    # 标题
    dbc.Row([
        dbc.Col([
            html.H1("Mover手动操作", className="text-center my-4"),
            html.H5("编辑Mover数据（通过API）", className="text-center text-muted mb-4"),
            html.Hr()
        ])
    ]),
    
    # 控制按钮
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("💾 保存修改", id="save-btn", color="primary", className="me-2"),
                            dbc.Button("↩️ 撤销修改", id="reset-btn", color="secondary", className="me-2"),
                            dbc.Button("🔄 重新加载", id="reload-btn", color="warning", className="me-2"),
                            dbc.Button("📋 显示JSON", id="show-json-btn", color="info"),
                        ], width=8),
                        dbc.Col([
                            html.Div(id="save-status", className="text-end")
                        ], width=4)
                    ])
                ])
            ], className="mb-4")
        ])
    ]),
    
    # API状态显示
    dbc.Row([
        dbc.Col([
            html.Div(id="api-error-alert", className="mb-3")
        ])
    ]),
    
    # 类别选择器
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("选择编辑类别"),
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
    
    # 内容区域 - 标签页
    dbc.Tabs([
        dbc.Tab(label="📝 编辑模式", tab_id="edit-tab"),
        dbc.Tab(label="👁️ 查看模式", tab_id="view-tab"),
        dbc.Tab(label="📄 JSON源码", tab_id="json-tab"),
    ], id="mode-tabs", active_tab="edit-tab", className="mb-3"),
    
    # 内容显示区域
    html.Div(id="content-area"),
    
    # 模态框 - JSON显示
    dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle("完整JSON数据")),
        dbc.ModalBody([
            dcc.Textarea(
                id="json-display",
                style={'width': '100%', 'height': '400px', 'fontFamily': 'monospace'},
                readOnly=True
            )
        ]),
        dbc.ModalFooter([
            dbc.Button("复制", id="copy-json-btn", className="me-2"),
            dbc.Button("关闭", id="close-json-modal", color="secondary")
        ])
    ], id="json-modal", size="lg", is_open=False),
    
    # 隐藏的复制输入框
    dcc.Textarea(id="copy-target", style={'display': 'none'})
], fluid=True, className="p-4")

# 查看模式内容（使用您原有的显示函数）
def create_view_content(selected_category, data):
    if selected_category == "overview":
        return create_overview_tab(data)
    elif selected_category == "state":
        return create_state_tab(data)
    elif selected_category == "status":
        return create_status_tab(data)
    elif selected_category == "sensors":
        return create_sensors_tab(data)
    elif selected_category == "command":
        return create_command_tab(data)
    elif selected_category == "drive":
        return create_drive_tab(data)
    elif selected_category == "trans":
        return create_trans_tab(data)
    return html.Div("选择类别查看详细信息")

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

def create_overview_tab(data):
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("系统概览"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(data.get("initialized", False), "已初始化"),
                        create_status_indicator(data.get("state", {}).get("thingExist", False), "物体存在"),
                    ]),
                    html.Hr(),
                    dbc.Row([
                        create_numeric_display(data.get("command", {}).get("speed", 0), "当前速度", "units"),
                        create_numeric_display(data.get("command", {}).get("distance", 0), "距离", "mm"),
                        create_numeric_display(data.get("drive", {}).get("force", 0), "力", "N"),
                        create_numeric_display(data.get("state", {}).get("error", 0), "错误码", "")
                    ])
                ])
            ])
        ])
    ])

def create_state_tab(data):
    state_data = data.get("state", {})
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

def create_status_tab(data):
    status_data = data.get("status", {})
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("运行状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(status_data.get("stop", False), "停止"),
                        create_status_indicator(status_data.get("start", False), "启动"),
                        create_status_indicator(status_data.get("fast", False), "快速"),
                        create_status_indicator(status_data.get("wait", False), "等待")
                    ]),
                    dbc.Row([
                        create_status_indicator(status_data.get("slow", False), "慢速"),
                        create_status_indicator(status_data.get("opareaOperate", False), "操作区域运行"),
                        create_status_indicator(status_data.get("opareaMoved", False), "操作区域移动"),
                        create_status_indicator(status_data.get("allowUnlift", False), "允许解除")
                    ])
                ])
            ])
        ])
    ])

def create_sensors_tab(data):
    sensors_data = data.get("sensors", {})
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("传感器状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(sensors_data.get("lower", False), "下限传感器"),
                        create_status_indicator(sensors_data.get("upper", False), "上限传感器"),
                        create_status_indicator(sensors_data.get("infeed", False), "进料传感器"),
                        create_status_indicator(sensors_data.get("outfeed", False), "出料传感器")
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
                                        "slowDown": "✅" if sig.get("slowDown", False) else "❌",
                                        "inPosition": "✅" if sig.get("inPosition", False) else "❌",
                                        "overTravel": "✅" if sig.get("overTravel", False) else "❌"
                                    }
                                    for i, sig in enumerate(sensors_data.get("signals", []))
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

def create_command_tab(data):
    command_data = data.get("command", {})
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("命令信息"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(command_data.get("forward", False), "前进"),
                        create_status_indicator(command_data.get("backward", False), "后退"),
                        create_status_indicator(command_data.get("fast", False), "快速"),
                        create_status_indicator(command_data.get("slow", False), "慢速")
                    ]),
                    html.Hr(),
                    dbc.Row([
                        create_numeric_display(command_data.get("speed", 0), "速度", "units"),
                        create_numeric_display(command_data.get("distance", 0), "距离", "mm"),
                        create_status_indicator(command_data.get("running", False), "运行中")
                    ])
                ])
            ])
        ])
    ])

def create_drive_tab(data):
    drive_data = data.get("drive", {})
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("驱动设置"),
                dbc.CardBody([
                    dash_table.DataTable(
                        columns=[{"name": "参数", "id": "param"}, {"name": "值", "id": "value"}, {"name": "单位", "id": "unit"}],
                        data=[
                            {"param": "自动模式", "value": str(drive_data.get("auto", False)), "unit": ""},
                            {"param": "快速速度", "value": drive_data.get("fastSpeed", 0), "unit": "units"},
                            {"param": "慢速速度", "value": drive_data.get("slowSpeed", 0), "unit": "units"},
                            {"param": "最大距离", "value": drive_data.get("maxDistance", 0), "unit": "mm"},
                            {"param": "最大延迟", "value": drive_data.get("maxDelay", 0), "unit": "ms"},
                            {"param": "超时延迟", "value": drive_data.get("overDelay", 0), "unit": "ms"},
                            {"param": "延迟时间", "value": drive_data.get("delayTime", 0), "unit": "ms"},
                            {"param": "力", "value": drive_data.get("force", 0), "unit": "N"},
                            {"param": "启用力控制", "value": str(drive_data.get("enableForce", False)), "unit": ""},
                            {"param": "联锁", "value": str(drive_data.get("interlocked", False)), "unit": ""}
                        ],
                        style_cell={'textAlign': 'left'},
                        style_header={'fontWeight': 'bold'}
                    )
                ])
            ])
        ])
    ])

def create_trans_tab(data):
    trans_data = data.get("trans", {})
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("传输状态"),
                dbc.CardBody([
                    dbc.Row([
                        create_status_indicator(trans_data.get("outIdle", False), "输出空闲"),
                        create_status_indicator(trans_data.get("outlet", False), "输出口"),
                        create_status_indicator(trans_data.get("transmit", False), "传输中"),
                        create_status_indicator(trans_data.get("unload", False), "卸载")
                    ]),
                    dbc.Row([
                        create_status_indicator(trans_data.get("handover", False), "交接"),
                        create_status_indicator(trans_data.get("inIdle", False), "输入空闲"),
                        create_status_indicator(trans_data.get("readyIn", False), "准备输入"),
                        create_status_indicator(trans_data.get("load", False), "加载")
                    ]),
                    html.Hr(),
                    dbc.Row([
                        dbc.Col([
                            html.H5("输入物体信息"),
                            dash_table.DataTable(
                                columns=[{"name": "属性", "id": "prop"}, {"name": "值", "id": "value"}],
                                data=[{"prop": k, "value": v} for k, v in trans_data.get("thingIn", {}).items()],
                                style_cell={'textAlign': 'left'}
                            )
                        ], width=6),
                        dbc.Col([
                            html.H5("输出物体信息"),
                            dash_table.DataTable(
                                columns=[{"name": "属性", "id": "prop"}, {"name": "值", "id": "value"}],
                                data=[{"prop": k, "value": v} for k, v in trans_data.get("thingOut", {}).items()],
                                style_cell={'textAlign': 'left'}
                            )
                        ], width=6)
                    ])
                ])
            ])
        ])
    ])

# 回调函数
@callback(
    [Output("content-area", "children"),
     Output("json-display", "value"),
     Output("data-store", "data"),
     Output("api-error-alert", "children")],
    [Input("category-selector", "value"),
     Input("mode-tabs", "active_tab"),
     Input("save-btn", "n_clicks"),
     Input("reset-btn", "n_clicks"),
     Input("reload-btn", "n_clicks"),
     Input("auto-save-interval", "n_intervals")],
    [State({"type": "input-field", "index": dash.ALL}, "value"),
     State({"type": "input-field", "index": dash.ALL}, "id"),
     State("data-store", "data")]
)
def update_content(selected_category, active_tab, save_clicks, reset_clicks, 
                   reload_clicks, auto_save, input_values, input_ids, stored_data):
    ctx_callback = ctx.triggered_id
    error_alert = None
    
    # 重新加载数据
    if ctx_callback == "reload-btn" and reload_clicks:
        stored_data = load_data()
    
    # 重置修改 - 这里可以调用API的reset端点，但目前我们只是重新加载
    elif ctx_callback == "reset-btn" and reset_clicks:
        stored_data = load_data()
    
    # 保存数据
    elif (ctx_callback == "save-btn" and save_clicks) or ctx_callback == "auto-save-interval":
        # 收集所有修改的字段
        modified_data = {}
        for value, input_id in zip(input_values, input_ids):
            if value is not None:
                # 解析字段路径
                field_path = input_id["index"]
                # 转换为API路径格式
                api_path = convert_to_api_path(field_path)
                modified_data[api_path] = value
        
        # 通过API逐个更新
        for api_path, value in modified_data.items():
            result = update_via_api(api_path, parse_value(value))
            if "error" in result:
                error_alert = dbc.Alert(
                    result["error"],
                    color="danger",
                    dismissable=True,
                    duration=5000
                )
                break
        
        # 重新加载数据以获取最新状态
        if not error_alert:
            stored_data = load_data()
    
    # 根据标签页显示内容
    if active_tab == "edit-tab":
        content = create_edit_form(stored_data, selected_category)
    elif active_tab == "view-tab":
        content = create_view_content(selected_category, stored_data)
    else:  # json-tab
        content = html.Div([
            html.H4("JSON数据", className="mb-3"),
            dcc.Textarea(
                value=json.dumps(stored_data, indent=2, ensure_ascii=False),
                style={'width': '100%', 'height': '500px', 'fontFamily': 'monospace'},
                readOnly=True
            )
        ])
    
    json_display = json.dumps(stored_data, indent=2, ensure_ascii=False)
    
    return content, json_display, stored_data, error_alert

@callback(
    Output("save-status", "children"),
    [Input("save-btn", "n_clicks"),
     Input("reset-btn", "n_clicks"),
     Input("reload-btn", "n_clicks"),
     Input("auto-save-interval", "n_intervals")]
)
def update_save_status(save_clicks, reset_clicks, reload_clicks, auto_save):
    ctx_callback = ctx.triggered_id
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if ctx_callback == "save-btn" and save_clicks:
        return dbc.Alert(f"✅ 已保存 {timestamp}", color="success", className="py-1")
    elif ctx_callback == "reset-btn" and reset_clicks:
        return dbc.Alert(f"↩️ 已重置 {timestamp}", color="warning", className="py-1")
    elif ctx_callback == "reload-btn" and reload_clicks:
        return dbc.Alert(f"🔄 已重新加载 {timestamp}", color="info", className="py-1")
    elif ctx_callback == "auto-save-interval":
        return dbc.Alert(f"⏱️ 自动保存 {timestamp}", color="secondary", className="py-1")
    
    return dbc.Alert("就绪", color="light", className="py-1")

@callback(
    [Output("json-modal", "is_open"),
     Output("copy-target", "value")],
    [Input("show-json-btn", "n_clicks"),
     Input("close-json-modal", "n_clicks"),
     Input("copy-json-btn", "n_clicks")],
    [State("json-modal", "is_open"),
     State("json-display", "value")]
)
def toggle_json_modal(show_clicks, close_clicks, copy_clicks, is_open, json_text):
    ctx_callback = ctx.triggered_id
    
    if ctx_callback == "show-json-btn" and show_clicks:
        return True, json_text
    elif ctx_callback == "close-json-modal" and close_clicks:
        return False, json_text
    elif ctx_callback == "copy-json-btn" and copy_clicks:
        # 返回文本用于复制
        return True, json_text
    
    return is_open, json_text

def convert_to_api_path(field_id):
    """将字段ID转换为API路径"""
    # 替换分隔符
    path = field_id.replace("-", "/")
    
    # 处理数组索引
    if "[" in path and "]" in path:
        parts = []
        current = ""
        for char in path:
            if char == "[":
                if current:
                    parts.append(current)
                current = ""
            elif char == "]":
                if current:
                    parts.append(current)
                current = ""
            else:
                current += char
        
        if current:
            parts.append(current)
        
        # 移除空字符串
        parts = [p for p in parts if p]
        
        # 如果是数字，保持原样，否则添加到路径
        api_parts = []
        for i, part in enumerate(parts):
            if part.isdigit():
                api_parts.append(part)
            else:
                # 处理嵌套路径
                sub_parts = part.split("/")
                api_parts.extend(sub_parts)
        
        path = "/".join(api_parts)
    
    return path

def parse_value(value):
    """将字符串值转换为适当类型"""
    if value is None:
        return None
    elif isinstance(value, str):
        if value.lower() == "true":
            return True
        elif value.lower() == "false":
            return False
        elif value.isdigit():
            return int(value)
        elif value.replace('.', '', 1).isdigit():
            return float(value)
        else:
            # 尝试解析JSON字符串
            try:
                return json.loads(value)
            except:
                return value
    return value