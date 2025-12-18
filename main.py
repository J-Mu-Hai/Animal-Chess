# 斗兽棋强化学习主程序
import pygame
import sys
import time                                   
import random
import numpy as np
from pygame.locals import *

# 导入环境和智能体
from animal_chess_rl_env import AnimalChessEnv
from q_learning_agent import QLearningAgent, RandomAgent

# 导入原始游戏
from 斗兽棋 import AnimalChessGame, Board, Piece, RANK_VALUE, COLOR_MAP

def train_agent():
    """
    训练智能体
    """
    print("=== 训练智能体 ===")
    
    # 创建环境和智能体
    env = AnimalChessEnv()
    agent = QLearningAgent(state_size=(7, 9, 3), action_size=693)
    
    # 尝试加载已有模型
    agent.load_model()
    
    # 设置训练参数
    episodes = 1000
    save_interval = 100
    
    # 开始训练
    print(f"开始训练 {episodes} 个回合...")
    rewards = agent.train(env, episodes=episodes, save_interval=save_interval)
    
    print("训练完成!")

def play_game(player_side='human'):
    """
    人机对战
    参数：
        player_side: 'human' 表示人类玩家，'ai' 表示AI玩家
    """
    print(f"=== 人机对战 - 人类玩家: {'红方' if player_side == 'human' else '蓝方'} ===")
    
    # 创建游戏实例
    game = AnimalChessGame()
    
    # 初始化时钟
    clock = pygame.time.Clock()
    
    # 创建AI智能体
    agent = QLearningAgent(state_size=(7, 9, 3), action_size=693)
    
    # 加载模型
    if not agent.load_model():
        print("警告: 未找到模型文件，AI将使用随机策略")
        agent = RandomAgent()
    
    # 设置AI的颜色
    ai_color = 'blue' if player_side == 'human' else 'red'
    human_color = 'red' if player_side == 'human' else 'blue'
    
    # 游戏主循环
    running = True
    ai_thinking = False
    ai_think_time = 0
    ai_think_duration = 0.5  # AI思考时间（秒）
    
    while running:
        # 处理事件
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            
            # 人类玩家的回合
            if game.current_player == human_color:
                if event.type == MOUSEBUTTONDOWN:
                    game.handle_mouse_click(event.pos)
            
            # 处理回合结束事件
            if event.type == pygame.USEREVENT:
                # 切换玩家
                game.switch_player()
                pygame.time.set_timer(pygame.USEREVENT, 0)
        
        # AI玩家的回合
        if game.current_player == ai_color and not game.game_over:
            if not ai_thinking:
                ai_thinking = True
                ai_think_time = time.time()
            
            # AI思考完成
            if time.time() - ai_think_time >= ai_think_duration:
                # 获取当前游戏状态作为环境观测
                observation = get_game_observation(game)
                
                # 获取有效动作
                valid_actions = get_valid_actions(game)
                
                # 过滤出移动动作，优先执行移动（技能使用不算一步）
                move_actions = [action for action in valid_actions if action < 504]
                
                # 如果有移动动作，优先选择移动
                if move_actions:
                    action = agent.choose_action(observation, move_actions)
                    if action >= 0:
                        execute_ai_action(game, action, ai_color)
                    ai_thinking = False
                # 如果没有移动动作但有技能动作，则使用技能
                elif valid_actions:
                    action = agent.choose_action(observation, valid_actions)
                    if action >= 0:
                        execute_ai_action(game, action, ai_color)
                    ai_thinking = False
                else:
                    # 如果没有任何有效动作，结束回合
                    game.turn_ended = True
                    game.switch_player()
                    ai_thinking = False
        
        # 渲染游戏
        game.screen.fill(COLOR_MAP['normal'])
        hint_moves = game.board.get_valid_moves(game.selected_piece) if game.selected_piece else None
        game.board.draw(
            game.screen,
            hint_moves,
            game.selected_target_cell,
            game.active_skill,
            game.selected_piece
        )
        game.draw_info_bar()
        pygame.display.flip()
        
        # 检查游戏是否结束
        if game.game_over:
            # 显示游戏结束信息
            print(f"游戏结束！{game.get_player_name(game.winner)}获胜！")
            # 等待玩家点击重新开始或退出
            for event in pygame.event.get():
                if event.type == QUIT or event.type == MOUSEBUTTONDOWN:
                    running = False
            
        # 控制帧率
        clock.tick(30)  # 与原始游戏保持一致的帧率

def get_game_observation(game):
    """
    将游戏状态转换为环境观测格式
    """
    observation = np.zeros((7, 9, 3), dtype=np.uint8)
    board = game.board
    
    for row in range(7):
        for col in range(9):
            cell = board.grid_cells[row][col]
            piece = cell.piece
            
            # 通道1：棋子类型和颜色
            if piece:
                # 红方棋子：1-8，蓝方棋子：9-16
                piece_index = RANK_VALUE[piece.name]
                if piece.color == 'red':
                    observation[row, col, 0] = piece_index
                else:
                    observation[row, col, 0] = piece_index + 8
            
            # 通道2：地形信息
            if (row, col) in board.rivers:
                observation[row, col, 1] = 1  # 河流
            elif (row, col) in board.red_traps or (row, col) in board.blue_traps:
                observation[row, col, 1] = 2  # 陷阱
            elif (row, col) in board.dens:
                observation[row, col, 1] = 3  # 兽穴
            elif cell.is_temp_trap:
                observation[row, col, 1] = 4  # 临时陷阱
            
            # 通道3：技能状态
            if piece:
                if piece.is_march_active:
                    observation[row, col, 2] = 1  # 急行军
                elif piece.is_strengthened:
                    observation[row, col, 2] = 2  # 强化
                elif piece.is_trapped:
                    observation[row, col, 2] = 3  # 陷阱中
    
    return observation

def get_valid_actions(game):
    """
    获取当前玩家的有效动作列表
    """
    valid_actions = []
    board = game.board
    current_player = game.current_player
    
    # 获取当前玩家的棋子
    player_pieces = [p for p in board.all_pieces if p.color == current_player and not p.captured]
    
    # 检查所有可能的移动动作
    for piece_idx, piece in enumerate(player_pieces):
        valid_moves = board.get_valid_moves(piece)
        for (to_row, to_col) in valid_moves:
            pos_idx = to_row * 9 + to_col
            action = piece_idx * 63 + pos_idx
            valid_actions.append(action)
    
    # 检查所有可能的技能动作
    skills = board.red_skills if current_player == 'red' else board.blue_skills
    for skill_idx, skill in enumerate(skills):
        if skill.owner == current_player and skill.current_cooldown == 0 and skill.current_uses > 0:
            if skill.skill_type == 'temp_trap':
                # 找出所有可放置临时陷阱的位置
                for row in range(7):
                    for col in range(9):
                        cell = board.grid_cells[row][col]
                        if cell.base_color != COLOR_MAP['river'] and cell.base_color != COLOR_MAP['den'] and not cell.piece:
                            pos_idx = row * 9 + col
                            action = 504 + skill_idx * 63 + pos_idx
                            valid_actions.append(action)
            elif skill.skill_type in ['march', 'strengthen']:
                # 找出所有可使用技能的己方棋子
                for row in range(7):
                    for col in range(9):
                        piece = board.get_piece_at(row, col)
                        if piece and piece.color == current_player:
                            # 强化技能不能用于大象
                            if skill.skill_type == 'strengthen' and piece.name == '象':
                                continue
                            pos_idx = row * 9 + col
                            action = 504 + skill_idx * 63 + pos_idx
                            valid_actions.append(action)
    
    return valid_actions

def execute_ai_action(game, action, ai_color):
    """
    执行AI选择的动作
    """
    board = game.board
    
    if action < 504:  # 移动动作
        # 计算棋子索引和目标位置索引
        piece_idx = action // 63
        pos_idx = action % 63
        
        # 获取当前玩家的棋子
        player_pieces = [p for p in board.all_pieces if p.color == ai_color and not p.captured]
        
        # 确保棋子索引有效
        if piece_idx >= len(player_pieces):
            return
        
        piece = player_pieces[piece_idx]
        # 计算目标位置
        to_row = pos_idx // 9
        to_col = pos_idx % 9
        
        # 检查移动是否有效
        valid_moves = board.get_valid_moves(piece)
        if (to_row, to_col) in valid_moves:
            # 执行移动
            success = board.move_piece(piece, to_row, to_col)
            if success:
                # 检查游戏结束
                if game.check_game_over():
                    game.game_over = True
                else:
                    # 结束回合
                    game.turn_ended = True
                    game.switch_player()
    else:  # 技能动作
        # 计算技能索引和目标位置索引
        action -= 504  # 调整为0-188的范围
        skill_idx = action // 63
        pos_idx = action % 63
        
        # 计算目标位置
        to_row = pos_idx // 9
        to_col = pos_idx % 9
        
        # 获取技能列表
        skills = board.red_skills if ai_color == 'red' else board.blue_skills
        
        # 确保技能索引有效
        if skill_idx >= len(skills):
            return
        
        skill = skills[skill_idx]
        
        # 检查技能是否可用
        if skill.owner != ai_color or skill.current_cooldown > 0 or skill.current_uses <= 0:
            return
        
        # 执行技能
        if skill.skill_type == 'temp_trap':
            # 临时陷阱：选空格
            cell = board.grid_cells[to_row][to_col]
            if cell.base_color != COLOR_MAP['river'] and cell.base_color != COLOR_MAP['den'] and not cell.piece:
                cell.activate_temp_trap(ai_color)
                skill.use_skill()
                # 技能使用不算一步，不结束回合
                # 注意：不设置game.turn_ended和game.switch_player
        elif skill.skill_type == 'march':
            # 急行军：选己方棋子
            cell = board.grid_cells[to_row][to_col]
            if cell.piece and cell.piece.color == ai_color:
                board.activate_skill_march(cell.piece)
                skill.use_skill()
                # 技能使用不算一步，不结束回合
        elif skill.skill_type == 'strengthen':
            # 强化：选己方非大象棋子
            cell = board.grid_cells[to_row][to_col]
            if cell.piece and cell.piece.color == ai_color and cell.piece.name != '象':
                success = board.activate_skill_strengthen(cell.piece)
                if success:
                    skill.use_skill()
                    # 技能使用不算一步，不结束回合

def show_menu():
    """
    显示游戏菜单
    """
    print("=== 斗兽棋强化学习系统 ===")
    print("1. 训练智能体")
    print("2. 人机对战 - 人类玩家(红方) vs AI(蓝方)")
    print("3. 人机对战 - AI(红方) vs 人类玩家(蓝方)")
    print("4. 人和人对战 - 红方 vs 蓝方")
    print("5. 退出")
    
    choice = input("请选择功能 (1-5): ")
    return choice

def play_human_vs_human():
    """
    人和人对战
    """
    print("=== 人和人对战 - 红方 vs 蓝方 ===")
    
    # 创建游戏实例
    game = AnimalChessGame()
    
    # 初始化时钟
    clock = pygame.time.Clock()
    
    # 游戏主循环
    running = True
    
    while running:
        # 处理事件
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            
            # 处理鼠标点击
            if event.type == MOUSEBUTTONDOWN:
                game.handle_mouse_click(event.pos)
            
            # 处理回合结束事件
            if event.type == pygame.USEREVENT:
                # 切换玩家
                game.switch_player()
                pygame.time.set_timer(pygame.USEREVENT, 0)
        
        # 渲染游戏
        game.screen.fill(COLOR_MAP['normal'])
        hint_moves = game.board.get_valid_moves(game.selected_piece) if game.selected_piece else None
        game.board.draw(
            game.screen,
            hint_moves,
            game.selected_target_cell,
            game.active_skill,
            game.selected_piece
        )
        game.draw_info_bar()
        pygame.display.flip()
        
        # 检查游戏是否结束
        if game.game_over:
            # 显示游戏结束信息
            print(f"游戏结束！{game.get_player_name(game.winner)}获胜！")
            # 等待玩家点击重新开始或退出
            for event in pygame.event.get():
                if event.type == QUIT or event.type == MOUSEBUTTONDOWN:
                    running = False
            
        # 控制帧率
        clock.tick(30)  # 与原始游戏保持一致的帧率

def main():
    """
    主函数
    """
    while True:
        choice = show_menu()
        
        if choice == '1':
            train_agent()
        elif choice == '2':
            play_game(player_side='human')
        elif choice == '3':
            play_game(player_side='ai')
        elif choice == '4':
            play_human_vs_human()
        elif choice == '5':
            print("谢谢使用，再见！")
            break
        else:
            print("无效的选择，请重新输入")

if __name__ == "__main__":
    main()
