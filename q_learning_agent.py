# Q-learning智能体 - 用于斗兽棋游戏
import numpy as np
import pickle
import os
import random

class QLearningAgent:
    """
    Q-learning智能体，使用表格方法存储Q值
    """
    
    def __init__(self, state_size, action_size):
        self.state_size = state_size
        self.action_size = action_size
        
        # 超参数
        self.learning_rate = 0.1      # 学习率
        self.discount_factor = 0.95   # 折扣因子
        self.exploration_rate = 1.0   # 探索率
        self.exploration_min = 0.01   # 最小探索率
        self.exploration_decay = 0.995  # 探索率衰减
        self.batch_size = 32          # 经验回放批次大小
        self.memory_size = 10000      # 经验回放缓冲区大小
        
        # 初始化Q表格
        # 使用字典存储，键为状态，值为动作值数组
        self.q_table = {}
        
        # 经验回放缓冲区
        self.memory = []
        
        # 记录访问次数（用于改进探索策略）
        self.state_visit_counts = {}
        
        # 优先经验回放
        self.priorities = []
        self.priority_epsilon = 1e-6  # 防止优先级为0
        self.priority_alpha = 0.6     # 优先级权重
    
    def discretize_state(self, state):
        """
        将连续状态离散化为有限状态空间
        参数：
            state: 原始状态（7x9x3的numpy数组）
        返回：
            离散化的状态表示（元组）
        """
        # 简单的离散化方法：直接将状态转为元组
        # 在实际应用中，可能需要更复杂的特征提取
        state_flat = state.flatten()
        return tuple(state_flat)
    
    def get_q_values(self, state):
        """
        获取状态对应的Q值
        如果状态不存在于Q表格中，初始化Q值
        """
        discrete_state = self.discretize_state(state)
        
        # 更新访问次数
        if discrete_state not in self.state_visit_counts:
            self.state_visit_counts[discrete_state] = 0
        self.state_visit_counts[discrete_state] += 1
        
        # 初始化新状态的Q值
        if discrete_state not in self.q_table:
            self.q_table[discrete_state] = np.zeros(self.action_size)
        
        return self.q_table[discrete_state]
    
    def choose_action(self, state, valid_actions):
        """
        根据ε-贪婪策略选择动作
        参数：
            state: 当前状态
            valid_actions: 有效的动作列表
        返回：
            选择的动作
        """
        # 如果没有有效动作，返回-1
        if not valid_actions:
            return -1
        
        # 探索与利用的平衡
        if random.uniform(0, 1) < self.exploration_rate:
            # 探索：随机选择有效动作
            return random.choice(valid_actions)
        else:
            # 利用：选择Q值最高的有效动作
            q_values = self.get_q_values(state)
            # 找出有效动作中的最大值
            max_q = -np.inf
            best_actions = []
            
            for action in valid_actions:
                if q_values[action] > max_q:
                    max_q = q_values[action]
                    best_actions = [action]
                elif q_values[action] == max_q:
                    best_actions.append(action)
            
            # 如果有多个最优动作，随机选择一个
            return random.choice(best_actions)
    
    def remember(self, state, action, reward, next_state, done, valid_actions):
        """
        存储经验到回放缓冲区
        """
        # 计算优先级（基于TD误差）
        q_values = self.get_q_values(state)
        next_q_values = self.get_q_values(next_state) if not done else np.zeros(self.action_size)
        
        # 计算TD误差
        if valid_actions:
            td_error = reward + self.discount_factor * np.max(next_q_values) - q_values[action]
        else:
            td_error = reward - q_values[action]
        
        # 存储经验和优先级
        self.memory.append((state, action, reward, next_state, done, valid_actions))
        priority = abs(td_error) + self.priority_epsilon
        self.priorities.append(priority)
        
        # 限制内存大小
        if len(self.memory) > self.memory_size:
            self.memory.pop(0)
            self.priorities.pop(0)
    
    def replay(self):
        """
        从经验回放中学习
        """
        if len(self.memory) < self.batch_size:
            return
        
        # 使用优先级采样
        priorities = np.array(self.priorities)
        probabilities = priorities ** self.priority_alpha
        probabilities /= np.sum(probabilities)
        
        # 采样批次
        indices = np.random.choice(len(self.memory), size=self.batch_size, p=probabilities)
        batch = [self.memory[i] for i in indices]
        
        # 从批次中学习
        for state, action, reward, next_state, done, valid_actions in batch:
            q_values = self.get_q_values(state)
            next_q_values = self.get_q_values(next_state) if not done else np.zeros(self.action_size)
            
            # 更新Q值
            if not done and valid_actions:
                target = reward + self.discount_factor * np.max(next_q_values)
            else:
                target = reward
            
            # 使用学习率更新
            q_values[action] += self.learning_rate * (target - q_values[action])
    
    def update_exploration_rate(self):
        """
        更新探索率
        """
        self.exploration_rate = max(self.exploration_min, self.exploration_rate * self.exploration_decay)
    
    def save_model(self, filepath='q_learning_model.pkl'):
        """
        保存模型到文件
        """
        model_data = {
            'q_table': self.q_table,
            'exploration_rate': self.exploration_rate,
            'state_visit_counts': self.state_visit_counts,
        }
        
        # 确保目录存在
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        
        # 保存为备份文件（防止保存失败）
        backup_filepath = filepath + '.bak'
        with open(backup_filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        # 保存到目标文件
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            print(f"模型已保存到 {filepath}")
        except Exception as e:
            print(f"保存模型失败: {e}")
            # 如果失败，尝试恢复备份
            if os.path.exists(backup_filepath):
                print(f"正在恢复备份文件")
                os.rename(backup_filepath, filepath)
    
    def load_model(self, filepath='q_learning_model.pkl'):
        """
        从文件加载模型
        """
        if not os.path.exists(filepath):
            print(f"模型文件不存在: {filepath}")
            return False
        
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.q_table = model_data.get('q_table', {})
            self.exploration_rate = model_data.get('exploration_rate', 0.1)
            self.state_visit_counts = model_data.get('state_visit_counts', {})
            
            print(f"模型已从 {filepath} 加载")
            return True
        except Exception as e:
            print(f"加载模型失败: {e}")
            return False
    
    def train_episode(self, env, episode_length=100):
        """
        训练一个回合
        """
        state = env.reset()
        total_reward = 0
        steps = 0
        done = False
        
        while not done and steps < episode_length:
            # 获取有效动作
            valid_actions = env.get_valid_actions()
            
            # 选择动作
            action = self.choose_action(state, valid_actions)
            
            # 执行动作
            next_state, reward, done, info = env.step(action)
            
            # 存储经验
            self.remember(state, action, reward, next_state, done, valid_actions)
            
            # 从经验中学习
            self.replay()
            
            # 更新状态和奖励
            state = next_state
            total_reward += reward
            steps += 1
        
        # 更新探索率
        self.update_exploration_rate()
        
        return total_reward, steps
    
    def train(self, env, episodes=1000, episode_length=100, save_interval=100):
        """
        训练智能体
        """
        total_rewards = []
        
        for episode in range(episodes):
            # 训练一个回合
            reward, steps = self.train_episode(env, episode_length)
            total_rewards.append(reward)
            
            # 打印训练进度
            if (episode + 1) % 10 == 0:
                avg_reward = np.mean(total_rewards[-10:]) if total_rewards else 0
                print(f"回合: {episode + 1}/{episodes}, 奖励: {reward:.2f}, 平均奖励: {avg_reward:.2f}, "
                      f"探索率: {self.exploration_rate:.4f}, 步数: {steps}")
            
            # 定期保存模型
            if (episode + 1) % save_interval == 0:
                self.save_model(f'q_learning_model_ep{episode+1}.pkl')
        
        # 训练结束后保存模型
        self.save_model()
        
        return total_rewards

# 简单的随机智能体（用于测试）
class RandomAgent:
    """
    随机选择动作的智能体
    """
    
    def choose_action(self, state, valid_actions):
        """
        随机选择有效动作
        """
        if valid_actions:
            return random.choice(valid_actions)
        return -1

# 测试智能体
if __name__ == "__main__":
    # 导入环境
    from animal_chess_rl_env import AnimalChessEnv
    
    # 创建环境和智能体
    env = AnimalChessEnv()
    agent = QLearningAgent(state_size=(7, 9, 3), action_size=693)
    
    # 训练智能体
    print("开始训练智能体...")
    rewards = agent.train(env, episodes=100, save_interval=20)
    
    print("训练完成!")
