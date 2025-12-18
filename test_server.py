from flask import Flask, request, jsonify
import random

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

if __name__ == '__main__':
    print("测试服务器启动在 http://localhost:5000")
    app.run(debug=True, port=5000)