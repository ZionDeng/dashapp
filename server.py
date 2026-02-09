from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os
from typing import Any, Optional, Dict
import uuid
from datetime import datetime

app = FastAPI(title="JSON Data API Server", version="1.0.0")

# 数据文件路径
DATA_FILE = "data.json"

def load_data() -> Dict[str, Any]:
    """从文件加载JSON数据"""
    if not os.path.exists(DATA_FILE):
        # 如果文件不存在，使用默认结构
        return {
            "error": "数据文件不存在"
        }
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"无法读取数据文件: {str(e)}")

def save_data(data: Dict[str, Any]) -> None:
    """保存数据到文件"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"无法保存数据文件: {str(e)}")

# Pydantic模型用于更新操作
class UpdateRequest(BaseModel):
    path: str
    value: Any

@app.get("/")
async def root():
    """根端点，显示API信息"""
    return {
        "message": "JSON Data API Server",
        "version": "1.0.0",
        "endpoints": {
            "GET /data": "获取所有数据",
            "GET /data/{path}": "根据路径获取特定数据",
            "POST /update": "更新数据",
            "GET /reload": "从文件重新加载数据"
        }
    }

@app.get("/data")
async def get_all_data():
    """获取所有数据"""
    return load_data()

@app.get("/data/{path:path}")
async def get_data_by_path(path: str):
    """
    根据路径获取特定数据
    示例路径: 
      - sensors/upper
      - sensors/signals/0/slowDown
      - state/eid
      - trans/thingIn/serial
    """
    data = load_data()
    keys = path.split('/')
    
    try:
        current = data
        for key in keys:
            # 处理数组索引
            if key.isdigit():
                key = int(key)
            current = current[key]
        return current
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=404, detail=f"路径 '{path}' 不存在")

# 在 update_data 函数中添加检查逻辑
@app.post("/update")
async def update_data(request: UpdateRequest):
    """
    更新数据
    示例请求体:
    {
        "path": "sensors/upper",
        "value": false
    }
    或
    {
        "path": "sensors/signals/0/slowDown",
        "value": true
    }
    
    当 drive.auto 为 true 时，禁止修改数据
    """
    data = load_data()
    
    # 检查 drive/auto 是否为 true
    try:
        # 获取当前的 drive.auto 值
        drive_auto = data["drive"]["auto"]
        if drive_auto is True:
            # 检查是否在尝试修改 drive.auto 本身（允许修改 drive.auto）
            if request.path != "drive/auto":
                raise HTTPException(
                    status_code=403, 
                    detail="当 auto=true 时，禁止修改数据。请先将 auto 设置为 false"
                )
    except (KeyError, IndexError, TypeError):
        # 如果路径不存在，忽略这个检查
        pass
    
    keys = request.path.split('/')
    
    try:
        # 导航到父级路径
        current = data
        for i, key in enumerate(keys[:-1]):
            if key.isdigit():
                key = int(key)
            current = current[key]
        
        # 设置新值
        last_key = keys[-1]
        if last_key.isdigit():
            last_key = int(last_key)
        
        # 检查类型是否匹配（基本类型检查）
        if isinstance(current, list):
            if not isinstance(last_key, int):
                raise HTTPException(status_code=400, detail="数组索引必须是整数")
            if last_key >= len(current):
                raise HTTPException(status_code=400, detail="数组索引超出范围")
            # 对于数组元素，检查类型是否兼容
            if current and type(current[0]) != type(request.value) and not isinstance(current[0], dict):
                # 如果原元素不是字典，且类型不匹配，则抛出错误
                raise HTTPException(status_code=400, detail=f"类型不匹配。期望: {type(current[0])}, 收到: {type(request.value)}")
        
        current[last_key] = request.value
        
        # 保存到文件
        save_data(data)
        
        return {
            "message": "数据更新成功",
            "path": request.path,
            "value": request.value
        }
    except (KeyError, IndexError, TypeError) as e:
        raise HTTPException(status_code=400, detail=f"无效路径: {request.path} - {str(e)}")

@app.get("/reload")
async def reload_data():
    """从文件重新加载数据（忽略内存中的修改）"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return {
                "message": "数据重新加载成功",
                "data": data
            }
        else:
            raise HTTPException(status_code=404, detail="数据文件不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重新加载失败: {str(e)}")

@app.get("/export")
async def export_data():
    """导出当前数据为JSON格式"""
    data = load_data()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return {
        "timestamp": timestamp,
        "data": data
    }

@app.post("/reset")
async def reset_data():
    """重置数据到默认状态（基于默认结构）"""
    default_data = {
        "initialized": False,
        "sensors": {
            "lower": False,
            "upper": True,
            "infeed": True,
            "outfeed": False,
            "nextInfeed": True,
            "signals": [
                {"slowDown": False, "inPosition": True, "overTravel": False},
                {"slowDown": True, "inPosition": False, "overTravel": False},
                {"slowDown": False, "inPosition": True, "overTravel": True},
                {"slowDown": True, "inPosition": True, "overTravel": False}
            ]
        },
        "state": {
            "error": 0,
            "eid": 12345,
            "sid": 67890,
            "thingExist": True,
            "anyNextSlowDown": True,
            "allSlowDown": False,
            "anyNextInPosition": True,
            "allInPosition": False,
            "anyNextOverTravel": False,
            "allOverTravel": False,
            "allStopperReady": True,
            "allStopperMatch": True,
            "allLiftedMatch": False,
            "anyLiftedMatch": True,
            "unliftForwardable": True
        },
        "status": {
            "stop": False,
            "start": True,
            "fast": False,
            "wait": True,
            "slow": False,
            "opareaOperate": True,
            "opareaMoved": False,
            "allowUnlift": True
        },
        "trans": {
            "outIdle": True,
            "outlet": False,
            "transmit": True,
            "unload": False,
            "handover": True,
            "inIdle": False,
            "readyIn": True,
            "load": False,
            "thingIn": {
                "serial": "SN123456789",
                "part": "P-987654",
                "optioncode": "OPT-A1B2",
                "nc": "NC-5678"
            },
            "thingOut": {
                "serial": "SN987654321",
                "part": "P-123456",
                "optioncode": "OPT-C3D4",
                "nc": "NC-8765"
            }
        },
        "command": {
            "forward": True,
            "backward": False,
            "fast": False,
            "slow": True,
            "speed": 75,
            "distance": 2500,
            "running": True
        },
        "drive": {
            "auto": True,
            "fastSpeed": 100,
            "slowSpeed": 25,
            "maxDistance": 5000,
            "maxDelay": 300,
            "overDelay": 15,
            "delayTime": 45,
            "force": 1234,
            "enableForce": True,
            "interlocked": False
        }
    }
    
    save_data(default_data)
    return {"message": "数据已重置为默认值", "data": default_data}

if __name__ == "__main__":
    import uvicorn
    print("启动JSON Data API服务器...")
    print("访问 http://localhost:8000 查看API文档")
    print("访问 http://localhost:8000/data 查看所有数据")
    uvicorn.run(app, host="0.0.0.0", port=8000)