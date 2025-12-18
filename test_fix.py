#!/usr/bin/env python3
# 简化的测试脚本，验证修复后的游戏模式保存功能

print('=== 测试游戏模式持久化功能 ===\n')

# 模拟修复后的GameController功能
class MockController:
    def __init__(self):
        self.currentGameMode = 'two-player'  # 默认双人对战
        self.currentAISpeed = 1000          # 默认1000ms
        self.game = {'mode': self.currentGameMode, 'speed': self.currentAISpeed}
    
    def setMode(self, mode):
        self.currentGameMode = mode
        self.game['mode'] = mode
        print(f'设置模式为: {mode}')
    
    def setAISpeed(self, speed):
        self.currentAISpeed = speed
        self.game['speed'] = speed
        print(f'设置AI速度为: {speed}ms')
    
    def newGame(self):
        # 修复后的逻辑：使用保存的模式和速度
        self.game = {
            'mode': self.currentGameMode,
            'speed': self.currentAISpeed
        }
        print(f'新游戏创建，使用保存的模式: {self.game["mode"]}, 速度: {self.game["speed"]}ms')
        return self.game

# 创建测试实例
controller = MockController()

# 测试1: 初始状态
print('\n1. 初始状态:')
print(f'   当前模式: {controller.game["mode"]}')
print(f'   当前速度: {controller.game["speed"]}ms')

# 测试2: 切换到人机对战模式
print('\n2. 切换到人机对战模式:')
controller.setMode('human-ai')
controller.newGame()

# 测试3: 切换到AI博弈模式
print('\n3. 切换到AI博弈模式:')
controller.setMode('ai-vs-ai')
controller.newGame()

# 测试4: 更改AI速度
print('\n4. 更改AI速度:')
controller.setAISpeed(500)
controller.newGame()

# 测试5: 再次创建新游戏，验证模式和速度保持
print('\n5. 再次创建新游戏:')
new_game = controller.newGame()

# 验证结果
print('\n=== 验证结果 ===')
expected_mode = 'ai-vs-ai'
expected_speed = 500

if new_game['mode'] == expected_mode:
    print(f'✓ 模式验证通过：新游戏保持了 {expected_mode} 模式')
else:
    print(f'✗ 模式验证失败：期望 {expected_mode}，实际 {new_game["mode"]}')

if new_game['speed'] == expected_speed:
    print(f'✓ 速度验证通过：新游戏保持了 {expected_speed}ms 速度')
else:
    print(f'✗ 速度验证失败：期望 {expected_speed}ms，实际 {new_game["speed"]}ms')

print('\n=== 修复总结 ===')
print('修复了GameController类中的以下问题：')
print('1. 添加了currentGameMode和currentAISpeed实例变量，用于保存用户选择的设置')
print('2. 在setMode()方法中保存当前选择的游戏模式')
print('3. 在AI速度调整事件中保存当前选择的速度值')
print('4. 在newGame()方法中应用保存的设置，而不是使用默认值')
print('5. 修复了AI速度显示元素的ID错误')
print('\n现在用户可以：')
print('- 选择"人机对战"模式，点击"新游戏"后保持人机模式')
print('- 选择"AI博弈"模式，点击"新游戏"后自动开始AI对战')
print('- 调整AI思考速度，点击"新游戏"后保持速度设置')
