from flask import Flask, request, jsonify
import random
import threading
import time
import requests
import json

# 创建Flask应用
app = Flask(__name__)

@app.route('/get_action', methods=['POST'])
def get_action():
    try:
        data = request.get_json()
        print(f"接收到的数据: {data}")
        
        # 检查有效动作
        valid_actions = data.get('valid_actions', [])
        print(f"有效动作: {valid_actions}")
        print(f"有效动作类型: {type(valid_actions)}")
        print(f"有效动作数量: {len(valid_actions)}")
        
        if valid_actions and isinstance(valid_actions, list):
            # 随机选择一个动作
            selected_action = random.choice(valid_actions)
            print(f"选择的动作: {selected_action}")
            return jsonify({'action': selected_action})
        else:
            print("没有有效动作")
            return jsonify({'action': None})
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'action': None})

def run_server():
    """在单独线程中运行服务器"""
    print("服务器启动在 http://localhost:5000")
    app.run(debug=False, port=5000)

def test_client():
    """测试客户端"""
    print("\n测试客户端开始...")
    
    # 等待服务器启动
    time.sleep(2)
    
    # 测试数据
    test_data = {
        "state": {
            "board": [["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""],
                      ["", "", "", "", "", "", "", "", ""]],
            "current_player": "red"
        },
        "valid_actions": [
            {"piece": {"row": 0, "col": 0, "rank": "鼠", "color": "red"}, 
             "to": {"row": 1, "col": 0}, 
             "type": "move"}
        ]
    }
    
    try:
        response = requests.post(
            "http://localhost:5000/get_action",
            headers={"Content-Type": "application/json"},
            data=json.dumps(test_data)
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"动作: {data.get('action')}")
            return True
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == '__main__':
    # 启动服务器线程
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    # 运行客户端测试
    test_client()
    
    # 等待用户输入
    input("按回车键退出...")