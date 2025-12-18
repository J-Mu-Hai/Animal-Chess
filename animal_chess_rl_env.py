# 斗兽棋强化学习环境 - 封装原始游戏
import numpy as np
import gym
from gym import spaces
import sys
import copy
import random

# 导入原始游戏
from 斗兽棋 import AnimalChessGame, Board, Piece

class AnimalChessEnv(gym.Env):
    """
    斗兽棋强化学习环境
    封装原始游戏，提供符合OpenAI Gym接口的环境
    """
    metadata = {'render.modes': ['human', 'rgb_array']}
    
    def __init__(self):
        super(AnimalChessEnv, self).__init__()
        
        # 初始化游戏
        self.game = None
        self.reset()
        
        # 定义动作空间和观测空间
        # 动作空间：移动棋子 + 使用技能
        # 移动：8个棋子 × 63个可能位置 = 504个动作
        # 技能：3个技能 × 63个可能位置 = 189个动作
        # 总计：504 + 189 = 693个动作
        self.action_space = spaces.Discrete(693)
        
        # 观测空间：7×9的棋盘，每个位置有3个通道
        # 通道1：棋子类型和颜色（0-16，其中0表示空，1-8表示红方棋子，9-16表示蓝方棋子）
        # 通道2：地形信息（0=普通，1=河流，2=陷阱，3=兽穴，4=临时陷阱）
        # 通道3：技能状态（0=普通，1=急行军，2=强化，3=陷阱中）
        self.observation_space = spaces.Box(
            low=0, high=16, shape=(7, 9, 3), dtype=np.uint8
        )
        
        # 记录上一步的状态，用于撤销移动（如果需要）
        self.last_state = None
        
        # 奖励权重
        self.rewards = {
            'win': 100.0,
            'lose': -100.0,
            'capture': 10.0,
            'move': 0.1,
            'skill_use': 5.0,
            'enter_trap': -5.0,
            'capture_higher': 15.0,
            'capture_lower': 5.0,
            'enter_den': 200.0,
            'piece_captured': -10.0,
            'trap_capture': 15.0,
        }
        
        # 游戏统计
        self.moves_made = 0
        self.max_moves = 500  # 防止无限循环
    
    def reset(self):
        """
        重置环境到初始状态
        返回：初始观测
        """
        self.game = AnimalChessGame()
        self.moves_made = 0
        self.last_state = self._get_state()
        return self._get_observation()
    
    def step(self, action):
        """
        执行动作
        参数：
            action: 整数，表示要执行的动作
        返回：
            observation: 执行动作后的观测
            reward: 获得的奖励
            done: 游戏是否结束
            info: 额外信息
        """
        # 保存当前状态用于计算奖励
        current_state = self._get_state()
        
        # 执行动作
        success = self._execute_action(action)
        
        # 计算奖励
        reward = self._calculate_reward(current_state, success)
        
        # 检查游戏是否结束
        done = self.game.game_over or self.moves_made >= self.max_moves
        
        # 获取新的观测
        observation = self._get_observation()
        
        # 额外信息
        info = {
            'action_success': success,
            'current_player': self.game.current_player,
            'moves_made': self.moves_made,
        }
        
        # 更新状态
        self.last_state = self._get_state()
        
        return observation, reward, done, info
    
    def render(self, mode='human'):
        """
        渲染游戏画面
        """
        # 原始游戏已经有渲染功能，这里可以直接使用
        if mode == 'human':
            # 游戏的run方法中已经包含了渲染
            pass
        elif mode == 'rgb_array':
            # 可以返回屏幕的像素数组
            return pygame.surfarray.array3d(self.game.screen)
    
    def close(self):
        """
        关闭环境
        """
        pygame.quit()
    
    def _get_state(self):
        """
        获取当前游戏状态的快照
        """
        # 创建状态快照
        state = {
            'board': copy.deepcopy(self.game.board),
            'current_player': self.game.current_player,
            'selected_piece': self.game.selected_piece,
            'active_skill': self.game.active_skill,
            'winner': self.game.winner,
            'game_over': self.game.game_over,
        }
        return state
    
    def _get_observation(self):
        """
        获取当前游戏的观测表示
        返回：7x9x3的numpy数组
        """
        observation = np.zeros((7, 9, 3), dtype=np.uint8)
        board = self.game.board
        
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
    
    def _execute_action(self, action):
        """
        执行指定的动作
        """
        # 确保游戏未结束
        if self.game.game_over:
            return False
        
        board = self.game.board
        current_player = self.game.current_player
        
        # 获取当前玩家的棋子
        player_pieces = [p for p in board.all_pieces if p.color == current_player and not p.captured]
        
        # 判断动作类型
        if action < 504:  # 移动动作
            # 计算棋子索引和目标位置索引
            piece_idx = action // 63
            pos_idx = action % 63
            
            # 确保棋子索引有效
            if piece_idx >= len(player_pieces):
                return False
            
            piece = player_pieces[piece_idx]
            # 计算目标位置
            to_row = pos_idx // 9
            to_col = pos_idx % 9
            
            # 检查移动是否有效
            valid_moves = board.get_valid_moves(piece)
            if (to_row, to_col) not in valid_moves:
                return False
            
            # 执行移动
            success = board.move_piece(piece, to_row, to_col)
            if success:
                # 检查游戏结束
                if self.game.check_game_over():
                    self.game.game_over = True
                else:
                    # 移动成功后结束回合
                    self.game.turn_ended = True
                    # 直接切换玩家（不需要等待计时器）
                    self.game.switch_player()
                    self.moves_made += 1
                return True
        else:  # 技能动作
            # 计算技能索引和目标位置索引
            action -= 504  # 调整为0-188的范围
            skill_idx = action // 63
            pos_idx = action % 63
            
            # 计算目标位置
            to_row = pos_idx // 9
            to_col = pos_idx % 9
            
            # 获取技能列表
            skills = board.red_skills if current_player == 'red' else board.blue_skills
            
            # 确保技能索引有效
            if skill_idx >= len(skills):
                return False
            
            skill = skills[skill_idx]
            
            # 检查技能是否可用
            if skill.owner != current_player or skill.current_cooldown > 0 or skill.current_uses <= 0:
                return False
            
            # 获取目标单元格
            cell = board.grid_cells[to_row][to_col]
            
            # 执行技能
            success = False
            if skill.skill_type == 'temp_trap':
                # 临时陷阱：选空格（非河流/兽穴）
                if cell.base_color != COLOR_MAP['river'] and cell.base_color != COLOR_MAP['den'] and not cell.piece:
                    cell.activate_temp_trap(skill.owner)
                    skill.use_skill()
                    success = True
            elif skill.skill_type == 'march':
                # 急行军：选己方棋子
                if cell.piece and cell.piece.color == current_player:
                    board.activate_skill_march(cell.piece)
                    skill.use_skill()
                    success = True
            elif skill.skill_type == 'strengthen':
                # 强化：选己方非大象棋子
                if cell.piece and cell.piece.color == current_player and cell.piece.name != '象':
                    success = board.activate_skill_strengthen(cell.piece)
                    if success:
                        skill.use_skill()
            
            if success:
                # 技能使用成功后结束回合
                self.game.turn_ended = True
                self.game.switch_player()
                self.moves_made += 1
            
            return success
        
        return False
    
    def _calculate_reward(self, previous_state, action_success):
        """
        计算奖励
        """
        reward = 0
        
        # 动作失败惩罚
        if not action_success:
            reward -= 1.0
            return reward
        
        # 基本移动奖励
        reward += self.rewards['move']
        
        # 检查是否获胜
        if self.game.winner == 'red':
            reward += self.rewards['win']
        elif self.game.winner == 'blue':
            reward += self.rewards['lose']
        
        # 检查是否有棋子被捕获
        previous_pieces = set(p for p in previous_state['board'].all_pieces if not p.captured)
        current_pieces = set(p for p in self.game.board.all_pieces if not p.captured)
        
        # 找出被捕获的棋子
        captured_pieces = previous_pieces - current_pieces
        for piece in captured_pieces:
            if piece.color == 'red':
                # 红方棋子被捕获
                reward += self.rewards['piece_captured']
            else:
                # 蓝方棋子被捕获（奖励）
                reward += self.rewards['capture']
                
                # 检查捕获的位置（是否在陷阱中）
                if piece.is_trapped:
                    reward += self.rewards['trap_capture']
        
        # 检查是否进入对方兽穴
        if self.game.board.get_piece_at(3, 8) and self.game.board.get_piece_at(3, 8).color == 'red':
            reward += self.rewards['enter_den']
        
        # 检查是否进入陷阱
        for piece in current_pieces:
            if piece.color == 'red' and piece.is_trapped:
                reward += self.rewards['enter_trap']
        
        return reward
    
    def get_valid_actions(self):
        """
        获取当前状态下的所有有效动作
        返回：有效动作的列表
        """
        valid_actions = []
        board = self.game.board
        current_player = self.game.current_player
        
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
    
    def clone(self):
        """
        创建环境的深拷贝，用于蒙特卡洛树搜索等算法
        """
        env = AnimalChessEnv()
        env.game = copy.deepcopy(self.game)
        env.moves_made = self.moves_made
        env.last_state = copy.deepcopy(self.last_state)
        return env
    
    def _is_strategic_position(self, row, col):
        """
        判断位置是否具有战略意义
        """
        board = self.game.board
        
        # 敌方陷阱、兽穴附近的位置具有战略意义
        enemy_traps = board.blue_traps if self.game.current_player == 'red' else board.red_traps
        enemy_den = (3, 8) if self.game.current_player == 'red' else (3, 0)
        
        # 检查是否靠近敌方陷阱
        for trap_row, trap_col in enemy_traps:
            if abs(row - trap_row) <= 1 and abs(col - trap_col) <= 1:
                return True
        
        # 检查是否靠近敌方兽穴
        if abs(row - enemy_den[0]) <= 2 and abs(col - enemy_den[1]) <= 2:
            return True
        
        return False

# 从原始游戏导入必要的常量
from 斗兽棋 import RANK_VALUE, COLOR_MAP

# 测试环境
if __name__ == "__main__":
    env = AnimalChessEnv()
    observation = env.reset()
    print(f"初始观测形状: {observation.shape}")
    
    # 随机执行一些动作
    done = False
    steps = 0
    while not done and steps < 100:
        valid_actions = env.get_valid_actions()
        if valid_actions:
            action = random.choice(valid_actions)
            observation, reward, done, info = env.step(action)
            print(f"步骤: {steps}, 动作: {action}, 奖励: {reward}, 有效: {info['action_success']}")
        else:
            print("没有有效动作")
            done = True
        steps += 1
    
    print(f"游戏结束，步数: {steps}")
