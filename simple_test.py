import requests
import json

# 测试AI服务器是否能正确处理请求
def simple_test():
    print("简单测试AI服务器...")
    
    # 非常简单的测试数据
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

if __name__ == "__main__":
    simple_test()