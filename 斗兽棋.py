# coding: utf-8
# coding: gbk
import pygame
import sys

# 初始化Pygame
pygame.init()
pygame.mixer.init()  # 初始化音频混合器

# 音乐文件路径配置（请修改为您的音乐文件路径）
# 支持格式：.mp3, .wav, .ogg 等
BACKGROUND_MUSIC = None  # 例如: r"E:\音乐\背景音乐.mp3" 或 r"C:\Users\YourName\Music\bgm.mp3"
MOVE_SOUND = None        # 例如: r"E:\音乐\移动音效.wav"
CAPTURE_SOUND = None     # 例如: r"E:\音乐\吃子音效.wav"
SKILL_SOUND = None       # 例如: r"E:\音乐\技能音效.wav"

# 核心配置常量
CELL_SIZE = 70  # 单个格子尺寸
ROWS = 7  # 棋盘行数（匹配参考布局）
COLS = 9  # 棋盘列数
SCREEN_WIDTH = COLS * CELL_SIZE
SCREEN_HEIGHT = ROWS * CELL_SIZE + 110  # 适配3个技能的技能栏高度
SKILL_BAR_HEIGHT = 70  # 技能栏高度
TEMP_TRAP_DURATION = 5  # 临时陷阱持续回合数
MARCH_DURATION = 3  # 急行军持续回合数
STRENGTHEN_DURATION = 5  # 强化持续回合数
GLOW_WIDTH = 3  # 发光边缘宽度
GLOW_COLOR_RED = (255, 50, 50)  # 红方发光色
GLOW_COLOR_BLUE = (50, 50, 255)  # 蓝方发光色
COOLDOWN_COLOR = (150, 150, 150)  # 冷却颜色

# 颜色定义
COLOR_MAP = {
    'red_piece': (240, 50, 50),    # 红方棋子色
    'blue_piece': (50, 50, 220),   # 蓝方棋子色
    'normal': (40, 160, 40),       # 普通格子色
    'river': (80, 140, 200),       # 河流格子色
    'trap': (240, 180, 80),        # 普通陷阱格子色
    'den': (120, 70, 30),          # 兽穴格子色
    'border': (0, 0, 0),           # 边框色
    'text': (255, 255, 255),       # 棋子文字色
    'select': (255, 255, 0),       # 选中提示色
    'hint': (255, 255, 128, 128),  # 移动提示色(半透明)
    'skill_bar': (255, 255, 255),  # 技能栏背景色
    'skill_border': (100, 100, 100),# 技能框边框色
    'capture_hint': (255, 0, 0),   # 可被吃棋子发光色
    'temp_trap_red': (255, 100, 100),  # 红方临时陷阱色
    'temp_trap_blue': (100, 100, 255),  # 蓝方临时陷阱色
    'skill_red': (255, 80, 80),    # 红方技能背景色
    'skill_blue': (80, 80, 255),   # 蓝方技能背景色
}

# 动物等级顺序（用于强化升级）
RANK_ORDER = ['鼠', '猫', '狗', '狼', '豹', '虎', '狮', '象']
RANK_VALUE = {name: idx+1 for idx, name in enumerate(RANK_ORDER)}  # 等级值（1-8）

# 字体设置(兼容无SimHei字体的环境)
def get_font(size):
    try:
        return pygame.font.Font(pygame.font.match_font('SimHei'), size)
    except:
        return pygame.font.SysFont('Arial Unicode MS', size)

PIECE_FONT = get_font(32)  # 棋子文字
INFO_FONT = get_font(22)   # 信息文字
SKILL_FONT = get_font(16)  # 技能文字
COOLDOWN_FONT = get_font(18)  # 冷却时间字体
TEMP_TRAP_FONT = get_font(14)  # 临时陷阱回合提示字体
DURATION_FONT = get_font(14)  # 技能持续回合提示字体

class Piece:
    def __init__(self, name, color, x, y):
        self.original_name = name  # 原始名称（强化后恢复用）
        self.name = name  # 当前名称（强化后会变）
        self.color = color
        self.x = x  # 行
        self.y = y  # 列
        self.rank = RANK_VALUE[name]  # 当前等级
        self.original_rank = self.rank  # 原始等级
        self.captured = False
        self.selected = False
        self.is_march_active = False  # 急行军是否激活
        self.march_duration = 0  # 急行军剩余持续回合
        self.is_strengthened = False  # 强化是否激活
        self.strengthen_duration = 0  # 强化剩余持续回合
        self.is_trapped = False  # 是否处于敌方陷阱
        self.trapped_by = None  # 陷阱所属阵营
    
    def can_capture(self, other):
        """捕获规则：等级高吃等级低，鼠吃象，象不能吃鼠"""
        if other.is_trapped and other.trapped_by == self.color:
            return True
        if self.name == '鼠' and other.name == '象':
            return True
        if self.name == '象' and other.name == '鼠':
            return False
        return self.rank > other.rank
    
    def get_draw_color(self):
        return COLOR_MAP['red_piece'] if self.color == 'red' else COLOR_MAP['blue_piece']
    
    def draw(self, surface, capture_hint=False):
        if self.captured:
            return
            
        # 绘制位置
        screen_x = self.y * CELL_SIZE + CELL_SIZE // 2
        screen_y = self.x * CELL_SIZE + CELL_SIZE // 2 + SKILL_BAR_HEIGHT
        radius = CELL_SIZE // 2 - 5
        cell_rect = pygame.Rect(
            self.y * CELL_SIZE,
            self.x * CELL_SIZE + SKILL_BAR_HEIGHT,
            CELL_SIZE,
            CELL_SIZE
        )
        
        # 技能标识框
        if self.is_march_active:
            march_rect = cell_rect.inflate(-6, -6)
            pygame.draw.rect(surface, (0, 200, 255), march_rect, 3)
        if self.is_strengthened:
            strengthen_rect = cell_rect.inflate(-14, -14)
            pygame.draw.rect(surface, (255, 215, 0), strengthen_rect, 3)
        
        # 急行军视觉反馈：青色光环+持续回合数
        if self.is_march_active:
            march_color = (0, 200, 255)  # 青色
            pygame.draw.circle(surface, march_color, (screen_x, screen_y), radius + 6, 3)
            # 显示剩余持续回合
            duration_text = DURATION_FONT.render(f"{self.march_duration}回合", True, (255, 255, 255))
            duration_rect = duration_text.get_rect(bottomright=(screen_x + radius + 5, screen_y + radius + 5))
            surface.blit(duration_text, duration_rect)
        
        # 强化视觉反馈：金色光环
        if self.is_strengthened:
            strengthen_color = (255, 215, 0)  # 金色
            pygame.draw.circle(surface, strengthen_color, (screen_x, screen_y), radius + 6, 3)
            pygame.draw.circle(surface, strengthen_color, (screen_x, screen_y), radius + 10, 2)
            strength_text = DURATION_FONT.render(f"{self.strengthen_duration}回合", True, (255, 255, 255))
            strength_rect = strength_text.get_rect(topleft=(screen_x - radius, screen_y - radius))
            surface.blit(strength_text, strength_rect)
        
        # 绘制棋子主体
        pygame.draw.circle(surface, (0, 0, 0, 30), (screen_x + 2, screen_y + 2), radius)  # 阴影
        pygame.draw.circle(surface, self.get_draw_color(), (screen_x, screen_y), radius)
        pygame.draw.circle(surface, COLOR_MAP['border'], (screen_x, screen_y), radius, 2)
        
        # 选中状态
        if self.selected:
            pygame.draw.circle(surface, COLOR_MAP['select'], (screen_x, screen_y), radius + 3, 3)
        
        # 可被吃提示
        if capture_hint:
            for i in range(3):
                pygame.draw.circle(
                    surface, COLOR_MAP['capture_hint'],
                    (screen_x, screen_y), radius + 5 + i, 2
                )
        
        # 绘制棋子名称（强化后显示新名称）
        text_color = (255, 215, 0) if self.is_strengthened else COLOR_MAP['text']
        text_surface = PIECE_FONT.render(self.name, True, text_color)
        text_rect = text_surface.get_rect(center=(screen_x, screen_y))
        surface.blit(text_surface, text_rect)
    
    def reset_buffs(self):
        """在回合结束时刷新技能持续回合"""
        if self.is_strengthened:
            self.strengthen_duration -= 1
            if self.strengthen_duration <= 0:
                self.rank = RANK_VALUE[self.name]
                self.is_strengthened = False
        
        if self.is_march_active:
            self.march_duration -= 1
            if self.march_duration <= 0:
                self.is_march_active = False

class GridCell:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.base_color = COLOR_MAP['normal']
        self.piece = None
        self.is_temp_trap = False
        self.temp_trap_remaining = 0
        self.temp_trap_owner = None
        self.is_permanent_trap = False
        self.trap_owner = None
    
    def set_special_color(self, color_type):
        color_map = {
            'river': COLOR_MAP['river'],
            'trap': COLOR_MAP['trap'],
            'den': COLOR_MAP['den']
        }
        if color_type in color_map:
            self.base_color = color_map[color_type]
    
    def activate_temp_trap(self, owner):
        if self.base_color != COLOR_MAP['river'] and self.base_color != COLOR_MAP['den'] and not self.piece:
            self.is_temp_trap = True
            self.temp_trap_remaining = TEMP_TRAP_DURATION
            self.temp_trap_owner = owner
    
    def clear_temp_trap(self):
        self.is_temp_trap = False
        self.temp_trap_remaining = 0
        self.temp_trap_owner = None
    
    def update_temp_trap(self):
        if self.is_temp_trap:
            self.temp_trap_remaining -= 1
            if self.temp_trap_remaining <= 0:
                self.clear_temp_trap()
    
    def draw(self, surface, is_hint=False, is_selected_for_skill=False, skill_owner=None):
        x = self.col * CELL_SIZE
        y = self.row * CELL_SIZE + SKILL_BAR_HEIGHT
        rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
        
        # 绘制格子背景
        if self.is_temp_trap:
            trap_color = COLOR_MAP['temp_trap_red'] if self.temp_trap_owner == 'red' else COLOR_MAP['temp_trap_blue']
            pygame.draw.rect(surface, trap_color, rect)
        else:
            pygame.draw.rect(surface, self.base_color, rect)
        
        # 技能选择选中效果
        if is_selected_for_skill and skill_owner:
            glow_color = GLOW_COLOR_RED if skill_owner == 'red' else GLOW_COLOR_BLUE
            for i in range(GLOW_WIDTH):
                glow_rect = rect.inflate(i*2, i*2)
                pygame.draw.rect(surface, glow_color, glow_rect, 2)
        else:
            pygame.draw.rect(surface, COLOR_MAP['border'], rect, 1)
        
        # 临时陷阱回合提示
        if self.is_temp_trap:
            text = TEMP_TRAP_FONT.render(f"{self.temp_trap_remaining}回合", True, COLOR_MAP['text'])
            text_rect = text.get_rect(bottomright=(x + CELL_SIZE - 5, y + CELL_SIZE - 5))
            surface.blit(text, text_rect)
        
        # 移动提示
        if is_hint:
            s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            s.fill(COLOR_MAP['hint'])
            surface.blit(s, rect)

class Skill:
    def __init__(self, name, owner, skill_type, cooldown, max_uses=1):
        self.name = name
        self.owner = owner
        self.skill_type = skill_type  # temp_trap/march/strengthen
        self.cooldown = cooldown
        self.current_cooldown = 0
        self.is_selecting_target = False
        self.is_available = True
        self.has_been_used = False
        self.max_uses = max_uses  # 最大使用次数
        self.current_uses = max_uses  # 当前剩余使用次数
    
    def draw(self, surface, x, y, width, height):
        rect = pygame.Rect(x, y, width, height)
        
        # 技能底色（次数用完后也显示为灰色）
        if self.has_been_used or self.current_uses <= 0:
            bg_color = (120, 120, 120)
        elif self.skill_type == 'temp_trap':
            bg_color = COLOR_MAP['temp_trap_red'] if self.owner == 'red' else COLOR_MAP['temp_trap_blue']
        elif self.owner == 'red':
            bg_color = COLOR_MAP['skill_red']
        else:
            bg_color = COLOR_MAP['skill_blue']
        
        # 冷却效果
        if self.current_cooldown > 0:
            cool_surface = pygame.Surface((width, height), pygame.SRCALPHA)
            cool_surface.fill((100, 100, 100, 200))
            surface.blit(cool_surface, (x, y))
            # 冷却时间
            cooldown_text = COOLDOWN_FONT.render(f"{self.current_cooldown}", True, (255, 255, 255))
            cooldown_rect = cooldown_text.get_rect(center=rect.center)
            surface.blit(cooldown_text, cooldown_rect)
        else:
            pygame.draw.rect(surface, bg_color, rect)
        
        # 选中发光
        if self.is_selecting_target and self.current_cooldown == 0 and self.current_uses > 0:
            glow_color = GLOW_COLOR_RED if self.owner == 'red' else GLOW_COLOR_BLUE
            for i in range(GLOW_WIDTH):
                glow_rect = rect.inflate(i*2, i*2)
                pygame.draw.rect(surface, glow_color, glow_rect, 2)
        else:
            pygame.draw.rect(surface, COLOR_MAP['skill_border'], rect, 2)
        
        # 技能名称
        text_surface = SKILL_FONT.render(self.name, True, COLOR_MAP['text'])
        text_rect = text_surface.get_rect(center=(rect.centerx, rect.centery - 8))
        surface.blit(text_surface, text_rect)
        
        # 显示使用次数（如果有多次使用机会，或急行军已用完）
        if self.max_uses > 1 and (self.current_cooldown == 0 or (self.skill_type == 'march' and self.current_uses <= 0)):
            uses_text = COOLDOWN_FONT.render(f"{self.current_uses}/{self.max_uses}", True, (255, 255, 255))
            uses_rect = uses_text.get_rect(center=(rect.centerx, rect.centery + 10))
            # 添加文字阴影
            shadow_uses = COOLDOWN_FONT.render(f"{self.current_uses}/{self.max_uses}", True, (0, 0, 0))
            surface.blit(shadow_uses, (uses_rect.x + 1, uses_rect.y + 1))
            surface.blit(uses_text, uses_rect)
    
    def use_skill(self):
        """使用技能，减少使用次数"""
        if self.current_uses > 0:
            self.current_uses -= 1
            # 如果次数用完了，进入冷却
            if self.current_uses <= 0:
                self.start_cooldown()
    
    def start_cooldown(self):
        self.current_cooldown = self.cooldown
        self.is_available = False
        self.has_been_used = True
    
    def update_cooldown(self):
        if self.current_cooldown > 0:
            self.current_cooldown -= 1
            if self.current_cooldown == 0:
                # 所有技能：如果次数已用完，则不再自动刷新（包括临时陷阱、强化和急行军）
                if self.current_uses <= 0:
                    # 次数耗尽后，即使冷却结束也保持不可用
                    self.is_available = False
                    self.has_been_used = True
                else:
                    # 还有剩余次数的技能，冷却结束后恢复可用状态
                    self.is_available = True
                    self.has_been_used = False

class Board:
    def __init__(self):
        self.rows = ROWS
        self.cols = COLS
        self.grid_cells = [[GridCell(row, col) for col in range(COLS)] for row in range(ROWS)]
        self.all_pieces = []
        
        # 特殊位置定义
        self.red_traps = [(2, 0), (3, 1), (4, 0)]
        self.blue_traps = [(2, 8), (3, 7), (4, 8)]
        self.dens = [(3, 0), (3, 8)]  # 红方兽穴(3,0)，蓝方兽穴(3,8)
        self.rivers = set([
            (2, 3), (2, 4), (2, 5),
            (1, 3), (1, 4), (1, 5),
            (4, 3), (4, 4), (4, 5),
            (5, 3), (5, 4), (5, 5)
        ])
        
        self.setup_special_cells()
        self.init_pieces()
        self.init_skills()
        self.refresh_all_trap_states()
    
    def setup_special_cells(self):
        # 设置河流、陷阱、兽穴
        for row, col in self.rivers:
            self.grid_cells[row][col].set_special_color('river')
        for row, col in self.red_traps:
            cell = self.grid_cells[row][col]
            cell.set_special_color('trap')
            cell.is_permanent_trap = True
            cell.trap_owner = 'red'
        for row, col in self.blue_traps:
            cell = self.grid_cells[row][col]
            cell.set_special_color('trap')
            cell.is_permanent_trap = True
            cell.trap_owner = 'blue'
        for row, col in self.dens:
            self.grid_cells[row][col].set_special_color('den')
    
    def init_pieces(self):
        # 红方棋子位置（名称, 行, 列）
        red_pos = [('虎',0,0), ('象',0,2), ('鼠',6,2), ('狮',6,0), ('猫',1,1), ('狗',5,1), ('狼',2,2), ('豹',4,2)]
        # 蓝方棋子位置（名称, 行, 列）
        blue_pos = [('象',6,6), ('虎',6,8), ('狮',0,8), ('鼠',0,6), ('豹',2,6), ('狼',4,6), ('狗',1,7), ('猫',5,7)]
        
        # 创建红方棋子
        for name, row, col in red_pos:
            piece = Piece(name, 'red', row, col)
            self.all_pieces.append(piece)
            self.grid_cells[row][col].piece = piece
        # 创建蓝方棋子
        for name, row, col in blue_pos:
            piece = Piece(name, 'blue', row, col)
            self.all_pieces.append(piece)
            self.grid_cells[row][col].piece = piece
    
    def init_skills(self):
        """初始化双方技能（各3个：临时陷阱+急行军+强化）"""
        # 红方技能
        self.red_skills = [
            Skill("临时陷阱", "red", "temp_trap", 2),  # 冷却2回合
            Skill("急行军", "red", "march", 3, max_uses=2),  # 冷却3回合，可使用2次
            Skill("强化", "red", "strengthen", 2)      # 冷却2回合
        ]
        # 蓝方技能（与红方完全一致）
        self.blue_skills = [
            Skill("临时陷阱", "blue", "temp_trap", 2), # 冷却2回合
            Skill("急行军", "blue", "march", 3, max_uses=2),  # 冷却3回合，可使用2次
            Skill("强化", "blue", "strengthen", 2)     # 冷却2回合
        ]
    
    def clear_piece_trap_state(self, piece):
        piece.is_trapped = False
        piece.trapped_by = None
    
    def apply_trap_state_for_piece(self, piece):
        if piece.captured:
            return
        self.clear_piece_trap_state(piece)
        cell = self.grid_cells[piece.x][piece.y]
        if cell.is_permanent_trap and cell.trap_owner and cell.trap_owner != piece.color:
            piece.is_trapped = True
            piece.trapped_by = cell.trap_owner
        elif cell.is_temp_trap and cell.temp_trap_owner and cell.temp_trap_owner != piece.color:
            piece.is_trapped = True
            piece.trapped_by = cell.temp_trap_owner
    
    def refresh_all_trap_states(self):
        for piece in self.all_pieces:
            if not piece.captured:
                self.apply_trap_state_for_piece(piece)
    
    def is_valid_pos(self, row, col):
        """判断位置是否在棋盘内"""
        return 0 <= row < self.rows and 0 <= col < self.cols
    
    def get_piece_at(self, row, col):
        """获取指定位置的棋子"""
        if self.is_valid_pos(row, col):
            return self.grid_cells[row][col].piece
        return None
    
    def get_valid_moves(self, piece):
        """获取棋子的有效移动（核心：实现急行军2格移动，猫狗斜向移动）"""
        if piece.captured:
            return []
        
        valid_moves = []
        curr_row, curr_col = piece.x, piece.y
        # 移动步数：急行军2格，普通1格
        steps = 2 if piece.is_march_active else 1
        
        # 判断是否为猫或狗（可以斜向移动）
        is_cat_or_dog = piece.name in ['猫', '狗']
        
        # 四个方向（上下左右）
        directions = [(-1,0), (1,0), (0,-1), (0,1)]
        
        # 如果是猫或狗，添加四个斜向方向（左上、右上、左下、右下）
        if is_cat_or_dog:
            diagonal_directions = [(-1,-1), (-1,1), (1,-1), (1,1)]
            directions = directions + diagonal_directions
        
        for dx, dy in directions:
            # 按步数遍历（1格或2格）
            for step in range(1, steps+1):
                new_row = curr_row + dx * step
                new_col = curr_col + dy * step
                
                if not self.is_valid_pos(new_row, new_col):
                    break  # 超出棋盘，停止该方向
                
                # 检查路径中的格子（急行军2格时，中间格子必须为空）
                if step == 2:
                    mid_row = curr_row + dx * 1
                    mid_col = curr_col + dy * 1
                    mid_piece = self.get_piece_at(mid_row, mid_col)
                    if mid_piece:
                        break  # 中间有棋子，无法穿过
                
                # 河流规则检查
                target_is_river = (new_row, new_col) in self.rivers
                mid_is_river = (step == 2) and ((curr_row + dx*1, curr_col + dy*1) in self.rivers)
                
                # 非急行军/急行军的河流限制（仅虎/狮/鼠可过河）
                if (target_is_river or mid_is_river) and piece.name not in ['鼠', '虎', '狮']:
                    break  # 不能过河，停止该方向
                
                # 目标位置棋子检查
                target_piece = self.get_piece_at(new_row, new_col)
                if not target_piece:
                    valid_moves.append((new_row, new_col))
                elif target_piece.color != piece.color and piece.can_capture(target_piece):
                    valid_moves.append((new_row, new_col))
                    break  # 可捕获敌方棋子，该方向后续步数无效
                else:
                    break  # 目标有己方棋子或无法捕获的敌方棋子，停止该方向
        
        # 虎狮跳河（保留原规则，与急行军不冲突）
        if piece.name in ['虎', '狮'] and not piece.is_march_active:
            # 只使用四个基本方向进行跳河
            basic_directions = [(-1,0), (1,0), (0,-1), (0,1)]
            for dx, dy in basic_directions:
                new_row = curr_row + dx
                new_col = curr_col + dy
                if (new_row, new_col) in self.rivers:
                    jump_row = curr_row + dx*2
                    jump_col = curr_col + dy*2
                    if self.is_valid_pos(jump_row, jump_col):
                        jump_piece = self.get_piece_at(jump_row, jump_col)
                        if not jump_piece or (jump_piece.color != piece.color and piece.can_capture(jump_piece)):
                            valid_moves.append((jump_row, jump_col))
        
        return list(set(valid_moves))
    
    def move_piece(self, piece, to_row, to_col):
        """移动棋子"""
        if piece.captured or not self.is_valid_pos(to_row, to_col):
            return False
        
        old_row, old_col = piece.x, piece.y
        self.clear_piece_trap_state(piece)
        target_piece = self.get_piece_at(to_row, to_col)
        target_cell = self.grid_cells[to_row][to_col]
        
        if target_piece:
            if not piece.can_capture(target_piece):
                return False  # 无法捕获，移动失败
            target_piece.captured = True
            self.clear_piece_trap_state(target_piece)
        
        # 更新棋子位置
        self.grid_cells[old_row][old_col].piece = None
        piece.x = to_row
        piece.y = to_col
        self.grid_cells[to_row][to_col].piece = piece
        piece.selected = False
        self.apply_trap_state_for_piece(piece)
        
        return True  # 移动成功
    
    def activate_skill_strengthen(self, piece):
        """激活强化技能：等级+1（大象不可用）"""
        if piece.name == '象':
            print(f"无法强化：{piece.color}方大象已是最高等级！")
            return False
        
        base_rank = RANK_VALUE[piece.name]
        boosted_rank = min(base_rank + 1, len(RANK_ORDER))
        piece.rank = boosted_rank
        piece.is_strengthened = True
        piece.strengthen_duration = STRENGTHEN_DURATION
        
        print(f"强化成功：{piece.color}方{piece.name}等级+1，持续{STRENGTHEN_DURATION}回合（当前等级{boosted_rank}）")
        return True
    
    def activate_skill_march(self, piece):
        """激活急行军技能：2格移动，持续固定回合"""
        piece.is_march_active = True
        piece.march_duration = MARCH_DURATION  # 持续若干回合（包括当前回合）
        print(f"急行军激活：{piece.color}方{piece.name}可移动2格，持续{MARCH_DURATION}回合！")
        return True
    
    def reset_skill_effects(self):
        """重置技能效果（每回合结束调用）"""
        # 重置所有棋子的buff
        for piece in self.all_pieces:
            piece.reset_buffs()
        
        # 更新技能冷却
        for skill in self.red_skills + self.blue_skills:
            skill.update_cooldown()
        
        # 更新临时陷阱
        for row in range(self.rows):
            for col in range(self.cols):
                self.grid_cells[row][col].update_temp_trap()
        
        self.refresh_all_trap_states()
    
    def draw(self, surface, hint_moves=None, selected_target_cell=None, active_skill=None, selected_piece=None):
        """绘制棋盘、棋子、技能栏"""
        # 1. 绘制所有格子
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.grid_cells[row][col]
                is_hint = hint_moves and (row, col) in hint_moves
                is_selected = selected_target_cell and (row, col) == (selected_target_cell.row, selected_target_cell.col)
                cell.draw(surface, is_hint, is_selected, active_skill.owner if active_skill else None)
        
        # 2. 绘制可被吃的棋子提示
        if hint_moves and selected_piece:
            for (row, col) in hint_moves:
                piece = self.get_piece_at(row, col)
                if piece and piece.color != selected_piece.color:
                    piece.draw(surface, capture_hint=True)
        
        # 3. 绘制所有棋子
        for piece in self.all_pieces:
            if not piece.captured:
                piece.draw(surface)
        
        # 4. 绘制坐标提示
        for row in range(self.rows):
            text = INFO_FONT.render(str(row), True, COLOR_MAP['border'])
            surface.blit(text, (5, row * CELL_SIZE + SKILL_BAR_HEIGHT + 5))
        for col in range(self.cols):
            text = INFO_FONT.render(str(col), True, COLOR_MAP['border'])
            surface.blit(text, (col * CELL_SIZE + 5, SKILL_BAR_HEIGHT - 20))
        
        # 5. 绘制技能栏
        self.draw_skill_bar(surface)
    
    def draw_skill_bar(self, surface):
        """绘制双方技能栏"""
        skill_bar_rect = pygame.Rect(0, 0, SCREEN_WIDTH, SKILL_BAR_HEIGHT)
        pygame.draw.rect(surface, COLOR_MAP['skill_bar'], skill_bar_rect)
        pygame.draw.rect(surface, COLOR_MAP['border'], skill_bar_rect, 2)
        
        # 技能布局：均匀分布
        total_skill_width = SCREEN_WIDTH - 40
        skill_width = total_skill_width // 6
        spacing = (total_skill_width - 6 * skill_width) // 5
        
        # 红方技能（左侧3个）
        for i in range(3):
            x = 20 + i * (skill_width + spacing)
            self.red_skills[i].draw(surface, x, 10, skill_width, SKILL_BAR_HEIGHT - 20)
        
        # 蓝方技能（右侧3个）
        for i in range(3):
            x = SCREEN_WIDTH - 20 - (3 - i) * (skill_width + spacing) + spacing
            self.blue_skills[i].draw(surface, x, 10, skill_width, SKILL_BAR_HEIGHT - 20)

class AnimalChessGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("斗兽棋（技能完整版）")
        self.clock = pygame.time.Clock()
        self.board = Board()
        self.current_player = 'red'  # 红方先手
        self.selected_piece = None
        self.winner = None
        self.game_over = False
        self.active_skill = None
        self.selected_target_cell = None
        self.turn_ended = False
        
        # 加载并播放背景音乐
        self.load_and_play_music()
    
    def load_and_play_music(self):
        """加载并播放背景音乐"""
        if BACKGROUND_MUSIC:
            try:
                pygame.mixer.music.load(BACKGROUND_MUSIC)
                pygame.mixer.music.set_volume(0.5)  # 设置音量（0.0-1.0）
                pygame.mixer.music.play(-1)  # -1表示循环播放
                print(f"背景音乐已加载：{BACKGROUND_MUSIC}")
            except Exception as e:
                print(f"无法加载背景音乐：{e}")
    
    def play_sound(self, sound_file):
        """播放音效"""
        if sound_file:
            try:
                sound = pygame.mixer.Sound(sound_file)
                sound.set_volume(0.3)  # 设置音量（0.0-1.0）
                sound.play()
            except Exception as e:
                print(f"无法播放音效 {sound_file}：{e}")
    
    def switch_player(self):
        """切换玩家，重置回合状态"""
        self.current_player = 'blue' if self.current_player == 'red' else 'red'
        self.selected_piece = None
        self.active_skill = None
        self.selected_target_cell = None
        self.turn_ended = False
        # 重置技能效果（强化恢复、急行军持续回合减少）
        self.board.reset_skill_effects()
    
    def get_player_name(self, color):
        return "红方" if color == 'red' else "蓝方"
    
    def check_game_over(self):
        """检查游戏是否结束"""
        # 检查是否有一方所有棋子被吃
        red_pieces = [p for p in self.board.all_pieces if p.color == 'red' and not p.captured]
        blue_pieces = [p for p in self.board.all_pieces if p.color == 'blue' and not p.captured]
        
        if not red_pieces:
            self.winner = 'blue'
            return True
        if not blue_pieces:
            self.winner = 'red'
            return True
        
        # 检查是否进入对方兽穴
        if self.board.get_piece_at(3, 8) and self.board.get_piece_at(3, 8).color == 'red':
            self.winner = 'red'
            return True
        if self.board.get_piece_at(3, 0) and self.board.get_piece_at(3, 0).color == 'blue':
            self.winner = 'blue'
            return True
        
        return False
    
    def cancel_active_skill(self):
        """取消当前激活的技能"""
        if self.active_skill:
            self.active_skill.is_selecting_target = False
        self.active_skill = None
        self.selected_target_cell = None
    
    def handle_skill_click(self, skill):
        """处理技能栏点击"""
        if skill.owner != self.current_player or skill.current_cooldown > 0 or skill.current_uses <= 0:
            return
        
        # 取消已激活的技能
        if self.active_skill == skill and skill.is_selecting_target:
            self.cancel_active_skill()
            return
        
        # 激活新技能
        self.cancel_active_skill()
        self.active_skill = skill
        self.active_skill.is_selecting_target = True
        # 取消棋子选择
        if self.selected_piece:
            self.selected_piece.selected = False
            self.selected_piece = None
    
    def handle_skill_target_select(self, cell):
        """处理技能目标选择"""
        skill = self.active_skill
        piece = cell.piece
        
        if skill.skill_type == 'temp_trap':
            # 临时陷阱：选空格（非河流/兽穴）
            if cell.base_color != COLOR_MAP['river'] and cell.base_color != COLOR_MAP['den'] and not piece:
                cell.activate_temp_trap(skill.owner)
                skill.use_skill()  # 使用技能（减少次数，次数用完后进入冷却）
                self.play_sound(SKILL_SOUND)  # 播放技能音效
                self.cancel_active_skill()
            else:
                self.selected_target_cell = cell
        
        elif skill.skill_type == 'march':
            # 急行军：选己方棋子
            if piece and piece.color == self.current_player:
                self.board.activate_skill_march(piece)
                self.selected_piece = piece
                self.selected_piece.selected = True
                skill.use_skill()  # 使用技能（减少次数，次数用完后进入冷却）
                self.play_sound(SKILL_SOUND)  # 播放技能音效
                self.cancel_active_skill()
            else:
                self.selected_target_cell = cell
        
        elif skill.skill_type == 'strengthen':
            # 强化：选己方非大象棋子
            if piece and piece.color == self.current_player and piece.name != '象':
                if self.board.activate_skill_strengthen(piece):
                    self.selected_piece = piece
                    self.selected_piece.selected = True
                    skill.use_skill()  # 使用技能（减少次数，次数用完后进入冷却）
                    self.play_sound(SKILL_SOUND)  # 播放技能音效
                    self.cancel_active_skill()
            else:
                self.selected_target_cell = cell  # 选中无效目标（如大象），仅提示
    
    def handle_mouse_click(self, pos):
        """处理鼠标点击"""
        if self.game_over:
            # 游戏结束，点击重新开始
            pygame.mixer.music.stop()  # 停止当前音乐
            self.__init__()
            return
        
        mouse_x, mouse_y = pos
        
        # 1. 技能栏点击
        if mouse_y <= SKILL_BAR_HEIGHT:
            self.handle_skill_bar_click(mouse_x, mouse_y)
            return
        
        # 2. 技能选择模式（棋盘点击）
        if self.active_skill:
            click_row = (mouse_y - SKILL_BAR_HEIGHT) // CELL_SIZE
            click_col = mouse_x // CELL_SIZE
            if self.board.is_valid_pos(click_row, click_col):
                target_cell = self.board.grid_cells[click_row][click_col]
                self.handle_skill_target_select(target_cell)
            else:
                self.cancel_active_skill()
            return
        
        # 3. 正常棋子操作（选中/移动）
        if self.turn_ended:
            return
        
        click_row = (mouse_y - SKILL_BAR_HEIGHT) // CELL_SIZE
        click_col = mouse_x // CELL_SIZE
        if not self.board.is_valid_pos(click_row, click_col):
            return
        
        clicked_piece = self.board.get_piece_at(click_row, click_col)
        
        # 选中己方棋子
        if clicked_piece and clicked_piece.color == self.current_player:
            if self.selected_piece == clicked_piece:
                # 取消选中
                self.selected_piece.selected = False
                self.selected_piece = None
            else:
                # 选中新棋子
                if self.selected_piece:
                    self.selected_piece.selected = False
                self.selected_piece = clicked_piece
                self.selected_piece.selected = True
        
        # 移动选中的棋子
        elif self.selected_piece:
            valid_moves = self.board.get_valid_moves(self.selected_piece)
            if (click_row, click_col) in valid_moves:
                # 执行移动
                move_success = self.board.move_piece(self.selected_piece, click_row, click_col)
                if move_success:
                    # 播放移动音效
                    target_piece = self.board.get_piece_at(click_row, click_col)
                    if target_piece and target_piece.captured:
                        self.play_sound(CAPTURE_SOUND)  # 播放吃子音效
                    else:
                        self.play_sound(MOVE_SOUND)  # 播放移动音效
                    
                    # 检查游戏结束
                    if self.check_game_over():
                        self.game_over = True
                        return
                    # 移动成功后结束回合
                    self.turn_ended = True
                    pygame.time.set_timer(pygame.USEREVENT, 800)  # 0.8秒后切换玩家
    
    def handle_skill_bar_click(self, x, y):
        """处理技能栏点击（均匀分布）"""
        total_skill_width = SCREEN_WIDTH - 40
        skill_width = total_skill_width // 6
        spacing = (total_skill_width - 6 * skill_width) // 5
        
        # 红方技能（左侧3个）
        for i in range(3):
            skill_x = 20 + i * (skill_width + spacing)
            if skill_x <= x < skill_x + skill_width:
                self.handle_skill_click(self.board.red_skills[i])
                break
        
        # 蓝方技能（右侧3个）
        for i in range(3):
            skill_x = SCREEN_WIDTH - 20 - (3 - i) * (skill_width + spacing) + spacing
            if skill_x <= x < skill_x + skill_width:
                self.handle_skill_click(self.board.blue_skills[i])
                break
    
    def draw_info_bar(self):
        """绘制底部信息栏"""
        info_bar_rect = pygame.Rect(0, SCREEN_HEIGHT - 35, SCREEN_WIDTH, 35)
        pygame.draw.rect(self.screen, (240, 240, 240), info_bar_rect)
        pygame.draw.rect(self.screen, COLOR_MAP['border'], info_bar_rect, 1)
        
        if self.game_over:
            text = INFO_FONT.render(f"游戏结束！{self.get_player_name(self.winner)}获胜！点击任意位置重新开始", True, COLOR_MAP['border'])
        elif self.active_skill:
            # 技能提示（明确你的规则）
            skill_hints = {
                'temp_trap': f"选择空格设置临时陷阱（{TEMP_TRAP_DURATION}回合，敌方进入后被视为陷阱，可被己方任意动物击败）",
                'march': f"选择己方棋子→2格移动，持续{MARCH_DURATION}回合（仅虎/狮/鼠可过河）",
                'strengthen': f"选择己方非大象棋子→本方等级+1，持续{STRENGTHEN_DURATION}回合"
            }
            hint = skill_hints.get(self.active_skill.skill_type, "选择目标释放技能")
            camp_color = GLOW_COLOR_RED if self.active_skill.owner == 'red' else GLOW_COLOR_BLUE
            text = INFO_FONT.render(f"{self.get_player_name(self.active_skill.owner)}技能：{hint}（再次点击取消）", True, camp_color)
        elif self.selected_piece and self.selected_piece.is_march_active:
            text = INFO_FONT.render(f"急行军生效：可移动2格（剩余{self.selected_piece.march_duration}回合）", True, (0, 200, 255))
        elif self.selected_piece and self.selected_piece.is_strengthened:
            text = INFO_FONT.render(f"强化生效：{self.selected_piece.name}等级+1（剩余{self.selected_piece.strengthen_duration}回合）", True, (255, 215, 0))
        else:
            text = INFO_FONT.render(f"当前回合：{self.get_player_name(self.current_player)} | 技能冷却中显示剩余回合", True, COLOR_MAP['border'])
        
        text_rect = text.get_rect(center=info_bar_rect.center)
        self.screen.blit(text, text_rect)
    
    def run(self):
        """游戏主循环"""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mouse_click(event.pos)
                if event.type == pygame.USEREVENT:
                    # 切换玩家
                    self.switch_player()
                    pygame.time.set_timer(pygame.USEREVENT, 0)
            
            # 绘制游戏界面
            self.screen.fill(COLOR_MAP['normal'])
            hint_moves = self.board.get_valid_moves(self.selected_piece) if self.selected_piece else None
            self.board.draw(
                self.screen,
                hint_moves,
                self.selected_target_cell,
                self.active_skill,
                self.selected_piece
            )
            self.draw_info_bar()
            
            pygame.display.flip()
            self.clock.tick(30)

if __name__ == "__main__":
    game = AnimalChessGame()
    game.run()
