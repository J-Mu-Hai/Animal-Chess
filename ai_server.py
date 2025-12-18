# 斗兽棋AI服务器
# 使用Flask提供API接口

from flask import Flask, request, jsonify
from flask_cors import CORS  # 导入CORS支持
import random

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 添加CORS支持，允许所有跨域请求

# 初始化智能体
def init_agent():
    """简化智能体初始化"""
    print("AI智能体初始化成功")

# API接口：获取AI动作
@app.route('/get_action', methods=['POST'])
def get_action():
    try:
        # 获取请求数据
        data = request.get_json()
        print(f"接收到的数据: {data}")
        
        # 检查有效动作
        valid_actions = data.get('valid_actions', [])
        print(f"有效动作: {valid_actions}")
        print(f"有效动作类型: {type(valid_actions)}")
        print(f"有效动作数量: {len(valid_actions) if isinstance(valid_actions, list) else 0}")
        
        # 确保valid_actions是列表
        if not isinstance(valid_actions, list):
            valid_actions = []
            print("有效动作不是列表，已转换为空列表")
        
        # 如果有有效动作，随机选择一个
        if valid_actions:
            selected_action = random.choice(valid_actions)
            print(f"选择的动作: {selected_action}")
            return jsonify({'action': selected_action})
        else:
            print("没有有效动作")
            return jsonify({'action': None})
              
    except Exception as e:
        print(f"获取动作时出错: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'action': None})

# 加载等级值
RANK_VALUE = {
    '鼠': 1,
    '猫': 2,
    '狗': 3,
    '狼': 4,
    '豹': 5,
    '虎': 6,
    '狮': 7,
    '象': 8
}

if __name__ == '__main__':
    print("正在初始化AI智能体...")
    init_agent()
    print("AI服务器已启动，等待请求...")
    # 启动服务器，允许跨域请求，关闭调试模式以避免自动重启
    app.run(host='0.0.0.0', port=5000, debug=False)
