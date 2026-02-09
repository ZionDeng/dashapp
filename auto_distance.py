# auto_distance_simple.py - 简单版本
import requests
import time
import json

API_BASE_URL = "http://localhost:8000"

def auto_distance_updater():
    """简单的自动距离累加器"""
    print("启动自动距离累加器")
    print("1. 首先设置手动模式")
    
    # 1. 设置为手动模式（为了能修改数据）
    response = requests.post(f"{API_BASE_URL}/update", 
                            json={"path": "drive/auto", "value": False})
    print(f"  设置auto=false: {response.status_code}")
    time.sleep(0.5)
    
    # 2. 设置初始值
    print("2. 设置初始参数")
    requests.post(f"{API_BASE_URL}/update", 
                 json={"path": "command/speed", "value": 100})
    requests.post(f"{API_BASE_URL}/update", 
                 json={"path": "command/distance", "value": 0})
    requests.post(f"{API_BASE_URL}/update", 
                 json={"path": "command/running", "value": True})
    time.sleep(0.5)
    
    
    # 4. 模拟距离累加
    print("4. 开始模拟距离累加（按Ctrl+C停止）")
    
    last_distance = 0
    start_time = time.time()
    
    try:
        while True:
            # 获取当前速度
            speed_response = requests.get(f"{API_BASE_URL}/data/command/speed")
            speed = speed_response.json() if speed_response.status_code == 200 else 100
            
            # 获取当前距离
            distance_response = requests.get(f"{API_BASE_URL}/data/command/distance")
            current_distance = distance_response.json() if distance_response.status_code == 200 else 0
            
            # 计算时间差和距离增量
            current_time = time.time()
            time_delta = current_time - start_time
            distance_increment = speed * time_delta * 0.1  # 缩放因子
            
            # 更新距离（只在手动模式下才能成功）
            new_distance = int(current_distance + distance_increment)
            
            # 尝试在自动模式下更新距离（应该失败）
            update_response = requests.post(f"{API_BASE_URL}/update", 
                                          json={"path": "command/distance", 
                                                "value": new_distance})
            
            if update_response.status_code == 403:
                print(f"  [自动模式] 速度: {speed}, 距离: {current_distance} "
                      f"(无法更新到 {new_distance})")
            elif update_response.status_code == 200:
                print(f"  [手动模式] 速度: {speed}, 距离更新: {new_distance}")
            
            last_distance = new_distance
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n停止距离累加器")
        
        # 5. 恢复手动模式
        print("5. 恢复手动模式")
        requests.post(f"{API_BASE_URL}/update", 
                     json={"path": "drive/auto", "value": False})

if __name__ == "__main__":
    auto_distance_updater()