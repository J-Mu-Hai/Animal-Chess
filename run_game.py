# 斗兽棋强化学习系统启动脚本
import os
import sys
import subprocess
import time

def check_environment():
    """
    检查运行环境
    """
    print("=== 检查运行环境 ===")
    
    # 检查Python版本
    python_version = sys.version_info
    print(f"Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 检查是否已安装必要的库
    try:
        import numpy
        import pygame
        import gym
        print("必要的库都已安装")
        return True
    except ImportError as e:
        print(f"缺少必要的库: {e}")
        print("请运行以下命令安装依赖：")
        print("pip install numpy pygame gym")
        return False

def install_dependencies():
    """
    安装必要的依赖
    """
    print("=== 安装必要的依赖 ===")
    
    dependencies = ['numpy', 'pygame', 'gym']
    
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep])
            print(f"成功安装 {dep}")
        except subprocess.CalledProcessError:
            print(f"安装 {dep} 失败")
            return False
    
    return True

def start_main_program():
    """
    启动主程序
    """
    print("=== 启动斗兽棋强化学习系统 ===")
    
    try:
        # 直接运行main.py
        subprocess.run([sys.executable, 'main.py'])
    except Exception as e:
        print(f"运行程序时出错: {e}")

def create_sample_model():
    """
    创建一个示例模型（如果不存在）
    这样即使用户还没有训练过，也可以体验AI对战
    """
    import pickle
    import numpy as np
    
    model_path = 'q_learning_model.pkl'
    
    if not os.path.exists(model_path):
        print("=== 创建示例模型 ===")
        
        # 创建一个简单的模型
        sample_model = {
            'q_table': {},  # 空的Q表格，将使用随机策略
            'exploration_rate': 0.5,  # 较高的探索率
            'state_visit_counts': {}
        }
        
        try:
            with open(model_path, 'wb') as f:
                pickle.dump(sample_model, f)
            print(f"示例模型已创建: {model_path}")
        except Exception as e:
            print(f"创建示例模型失败: {e}")

def main():
    """
    启动脚本主函数
    """
    print("欢迎使用斗兽棋强化学习系统！")
    
    # 检查环境
    if not check_environment():
        # 尝试安装依赖
        print("\n尝试自动安装依赖...")
        if not install_dependencies():
            print("\n无法安装所有依赖，请手动安装后重试。")
            return
    
    # 创建示例模型
    create_sample_model()
    
    # 启动主程序
    print("\n系统准备就绪，即将启动主程序...")
    time.sleep(2)
    start_main_program()

if __name__ == "__main__":
    main()
