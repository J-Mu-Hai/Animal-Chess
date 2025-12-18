import requests
import json

# 测试AI服务器是否正常工作
def test_ai_server():
    print("测试AI服务器连接...")
    
    # 更真实的游戏状态测试数据
    test_state = {
        "board": [["red_鼠", "red_猫", "", "", "", "", "", "blue_猫", "blue_鼠"],
                  ["", "", "", "", "", "", "", "", ""],
                  ["", "", "", "", "", "", "", "", ""],
                  ["", "", "", "", "", "", "", "", ""],
                  ["", "", "", "", "", "", "", "", ""],
                  ["", "", "", "", "", "", "", "", ""],
                  ["blue_鼠", "blue_猫", "", "", "", "", "", "red_猫", "red_鼠"]],
        "current_player": "red"
    }
    
    test_valid_actions = [
        {"piece": {"row": 0, "col": 0, "rank": "鼠", "color": "red"}, "to": {"row": 1, "col": 0}, "type": "move"},
        {"piece": {"row": 0, "col": 0, "rank": "鼠", "color": "red"}, "to": {"row": 0, "col": 1}, "type": "move"},
        {"piece": {"row": 0, "col": 1, "rank": "猫", "color": "red"}, "to": {"row": 1, "col": 1}, "type": "move"},
        {"piece": {"row": 0, "col": 1, "rank": "猫", "color": "red"}, "to": {"row": 0, "col": 0}, "type": "move"}
    ]
    
    try:
        # 发送POST请求到AI服务器
        response = requests.post(
            "http://localhost:5000/get_action",
            headers={"Content-Type": "application/json"},
            data=json.dumps({
                "state": test_state,
                "valid_actions": test_valid_actions
            })
        )
        
        print(f"服务器响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if "action" in data:
                print("✓ AI服务器正常工作!")
                print(f"返回的动作: {data['action']}")
                return True
            else:
                print("✗ 响应中没有action字段")
                return False
        else:
            print(f"✗ 服务器返回错误状态码: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到AI服务器。请确保服务器正在运行。")
        return False
    except Exception as e:
        print(f"✗ 测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    test_ai_server()