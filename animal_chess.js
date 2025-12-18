// 斗兽棋游戏核心JavaScript文件

// 核心配置常量
const CELL_SIZE = 70;
const ROWS = 7;
const COLS = 9;
const SCREEN_WIDTH = COLS * CELL_SIZE;
const SCREEN_HEIGHT = ROWS * CELL_SIZE + 70;
const SKILL_BAR_HEIGHT = 70;
const TEMP_TRAP_DURATION = 5;
const MARCH_DURATION = 3;
const STRENGTHEN_DURATION = 5;
const GLOW_WIDTH = 3;
const GLOW_COLOR_RED = {r: 255, g: 50, b: 50};
const GLOW_COLOR_BLUE = {r: 50, g: 50, b: 255};
const COOLDOWN_COLOR = {r: 150, g: 150, b: 150};

// 颜色定义
const COLOR_MAP = {
    'red_piece': {r: 240, g: 50, b: 50},
    'blue_piece': {r: 50, g: 50, b: 220},
    'normal': {r: 40, g: 160, b: 40},
    'river': {r: 80, g: 140, b: 200},
    'trap': {r: 240, g: 180, b: 80},
    'den': {r: 120, g: 70, b: 30},
    'border': {r: 0, g: 0, b: 0},
    'text': {r: 255, g: 255, b: 255},
    'select': {r: 255, g: 255, b: 0},
    'hint': {r: 255, g: 255, b: 128, a: 128},
    'skill_bar': {r: 255, g: 255, b: 255},
    'skill_border': {r: 100, g: 100, b: 100},
    'capture_hint': {r: 255, g: 0, b: 0},
    'temp_trap_red': {r: 255, g: 100, b: 100},
    'temp_trap_blue': {r: 100, g: 100, b: 255},
    'skill_red': {r: 255, g: 80, b: 80},
    'skill_blue': {r: 80, g: 80, b: 255}
};

// 动物等级顺序
const RANK_ORDER = ['鼠', '猫', '狗', '狼', '豹', '虎', '狮', '象'];
const RANK_VALUE = {};
for (let i = 0; i < RANK_ORDER.length; i++) {
    RANK_VALUE[RANK_ORDER[i]] = i + 1;
}


// 棋子类
class Piece {
    constructor(name, color, row, col) {
        this.original_name = name;
        this.name = name;
        this.color = color;
        this.row = row;
        this.col = col;
        this.rank = RANK_VALUE[name];
        this.original_rank = this.rank;
        this.captured = false;
        this.selected = false;
        this.is_march_active = false;
        this.march_duration = 0;
        this.is_strengthened = false;
        this.strengthen_duration = 0;
        this.is_trapped = false;
        this.trapped_by = null;
    }

    canCapture(other) {
        if (other.is_trapped && other.trapped_by === this.color) {
            return true;
        }
        // 鼠能吃象，象不能吃鼠
        if (this.name === '鼠' && other.name === '象') {
            return true;
        }
        if (this.name === '象' && other.name === '鼠') {
            return false;
        }
        return this.rank > other.rank;
    }

    getDrawColor() {
        return this.color === 'red' ? COLOR_MAP.red_piece : COLOR_MAP.blue_piece;
    }

    draw(surface, captureHint = false) {
        if (this.captured) return;

        const screenX = this.col * CELL_SIZE + CELL_SIZE / 2;
        const screenY = this.row * CELL_SIZE + CELL_SIZE / 2 + SKILL_BAR_HEIGHT;
        const radius = CELL_SIZE / 2 - 5;
        const cellRect = {
            x: this.col * CELL_SIZE,
            y: this.row * CELL_SIZE + SKILL_BAR_HEIGHT,
            width: CELL_SIZE,
            height: CELL_SIZE
        };

        // 绘制技能标识框
        if (this.is_march_active) {
            const marchRect = {
                x: cellRect.x + 3,
                y: cellRect.y + 3,
                width: cellRect.width - 6,
                height: cellRect.height - 6
            };
            surface.strokeStyle = 'rgb(0, 200, 255)';
            surface.lineWidth = 3;
            surface.strokeRect(marchRect.x, marchRect.y, marchRect.width, marchRect.height);
        }
        if (this.is_strengthened) {
            const strengthenRect = {
                x: cellRect.x + 7,
                y: cellRect.y + 7,
                width: cellRect.width - 14,
                height: cellRect.height - 14
            };
            surface.strokeStyle = 'rgb(255, 215, 0)';
            surface.lineWidth = 3;
            surface.strokeRect(strengthenRect.x, strengthenRect.y, strengthenRect.width, strengthenRect.height);
        }

        // 急行军视觉反馈
        if (this.is_march_active) {
            surface.strokeStyle = 'rgb(0, 200, 255)';
            surface.lineWidth = 3;
            surface.beginPath();
            surface.arc(screenX, screenY, radius + 6, 0, Math.PI * 2);
            surface.stroke();
        }

        // 强化视觉反馈
        if (this.is_strengthened) {
            surface.strokeStyle = 'rgb(255, 215, 0)';
            surface.lineWidth = 3;
            surface.beginPath();
            surface.arc(screenX, screenY, radius + 6, 0, Math.PI * 2);
            surface.stroke();
            surface.beginPath();
            surface.arc(screenX, screenY, radius + 10, 0, Math.PI * 2);
            surface.lineWidth = 2;
            surface.stroke();
        }

        // 绘制棋子主体
        surface.fillStyle = 'rgba(0, 0, 0, 0.3)';
        surface.beginPath();
        surface.arc(screenX + 2, screenY + 2, radius, 0, Math.PI * 2);
        surface.fill();

        const color = this.getDrawColor();
        surface.fillStyle = `rgb(${color.r}, ${color.g}, ${color.b})`;
        surface.beginPath();
        surface.arc(screenX, screenY, radius, 0, Math.PI * 2);
        surface.fill();

        surface.strokeStyle = 'rgb(0, 0, 0)';
        surface.lineWidth = 2;
        surface.beginPath();
        surface.arc(screenX, screenY, radius, 0, Math.PI * 2);
        surface.stroke();

        // 选中状态
        if (this.selected) {
            surface.strokeStyle = 'rgb(255, 255, 0)';
            surface.lineWidth = 3;
            surface.beginPath();
            surface.arc(screenX, screenY, radius + 3, 0, Math.PI * 2);
            surface.stroke();
        }

        // 可被吃提示
        if (captureHint) {
            surface.strokeStyle = 'rgb(255, 0, 0)';
            for (let i = 0; i < 3; i++) {
                surface.lineWidth = 2;
                surface.beginPath();
                surface.arc(screenX, screenY, radius + 5 + i, 0, Math.PI * 2);
                surface.stroke();
            }
        }

        // 绘制棋子名称
        surface.fillStyle = this.is_strengthened ? 'rgb(255, 215, 0)' : 'rgb(255, 255, 255)';
        surface.font = '32px Arial Unicode MS, SimHei, sans-serif';
        surface.textAlign = 'center';
        surface.textBaseline = 'middle';
        surface.fillText(this.name, screenX, screenY);
    }

    resetBuffs() {
        if (this.is_strengthened) {
            this.strengthen_duration--;
            if (this.strengthen_duration <= 0) {
                this.rank = RANK_VALUE[this.original_name];
                this.is_strengthened = false;
            }
        }

        if (this.is_march_active) {
            this.march_duration--;
            if (this.march_duration <= 0) {
                this.is_march_active = false;
            }
        }
    }
}

// 网格单元格类
class GridCell {
    constructor(row, col) {
        this.row = row;
        this.col = col;
        this.baseColor = COLOR_MAP.normal;
        this.piece = null;
        this.isTempTrap = false;
        this.tempTrapRemaining = 0;
        this.tempTrapOwner = null;
        this.isPermanentTrap = false;
        this.trapOwner = null;
    }

    setSpecialColor(colorType) {
        const colorMap = {
            'river': COLOR_MAP.river,
            'trap': COLOR_MAP.trap,
            'den': COLOR_MAP.den
        };
        if (colorMap[colorType]) {
            this.baseColor = colorMap[colorType];
        }
    }

    activateTempTrap(owner) {
        this.isTempTrap = true;
        this.tempTrapRemaining = TEMP_TRAP_DURATION;
        this.tempTrapOwner = owner;
    }

    clearTempTrap() {
        this.isTempTrap = false;
        this.tempTrapRemaining = 0;
        this.tempTrapOwner = null;
    }

    updateTempTrap() {
        if (this.isTempTrap) {
            this.tempTrapRemaining--;
            if (this.tempTrapRemaining <= 0) {
                this.clearTempTrap();
            }
        }
    }

    draw(surface, isHint = false, isSelectedForSkill = false, skillOwner = null) {
        const x = this.col * CELL_SIZE;
        const y = this.row * CELL_SIZE + SKILL_BAR_HEIGHT;
        let color = this.baseColor;

        // 临时陷阱覆盖
        if (this.isTempTrap) {
            color = this.tempTrapOwner === 'red' ? COLOR_MAP.temp_trap_red : COLOR_MAP.temp_trap_blue;
        }

        // 绘制单元格
        surface.fillStyle = `rgb(${color.r}, ${color.g}, ${color.b})`;
        surface.fillRect(x, y, CELL_SIZE, CELL_SIZE);

        // 绘制边框
        surface.strokeStyle = 'rgb(0, 0, 0)';
        surface.lineWidth = 1;
        surface.strokeRect(x, y, CELL_SIZE, CELL_SIZE);

        // 移动提示
        if (isHint) {
            surface.fillStyle = 'rgba(255, 255, 128, 0.5)';
            surface.fillRect(x, y, CELL_SIZE, CELL_SIZE);
        }

        // 临时陷阱持续回合数
        if (this.isTempTrap) {
            surface.fillStyle = 'rgb(255, 255, 255)';
            surface.font = '14px Arial';
            surface.textAlign = 'center';
            surface.textBaseline = 'middle';
            surface.fillText(`${this.tempTrapRemaining}回合`, x + CELL_SIZE / 2, y + CELL_SIZE / 2);
        }
    }
}

// 技能类
class Skill {
    constructor(name, owner, skillType, cooldown, maxUses = 1) {
        this.name = name;
        this.owner = owner;
        this.skillType = skillType;
        this.maxCooldown = cooldown;
        this.currentCooldown = 0;
        this.maxUses = maxUses;
        this.currentUses = maxUses;
    }

    draw(surface, x, y, width, height) {
        const color = this.owner === 'red' ? COLOR_MAP.skill_red : COLOR_MAP.skill_blue;
        surface.fillStyle = `rgb(${color.r}, ${color.g}, ${color.b})`;
        surface.fillRect(x, y, width, height);

        // 绘制边框
        surface.strokeStyle = 'rgb(100, 100, 100)';
        surface.lineWidth = 2;
        surface.strokeRect(x, y, width, height);

        // 冷却覆盖或技能次数用完
        if (this.currentCooldown > 0 || this.currentUses <= 0) {
            const cooldownHeight = height;
            surface.fillStyle = 'rgba(150, 150, 150, 0.7)';
            surface.fillRect(x, y, width, cooldownHeight);
        }

        // 绘制技能名称
        surface.fillStyle = 'rgb(255, 255, 255)';
        surface.font = '12px Arial'; // 将字体大小缩小一倍
        surface.textAlign = 'center';
        surface.textBaseline = 'middle';
        surface.fillText(this.name, x + width / 2, y + height / 2);

        // 绘制剩余次数
        if (this.maxUses > 1) {
            surface.fillStyle = 'rgb(255, 255, 255)';
            surface.font = '9px Arial'; // 将字体大小缩小一倍
            surface.textAlign = 'center';
            surface.textBaseline = 'bottom';
            surface.fillText(`×${this.currentUses}`, x + width / 2, y + height - 2);
        }
    }

    useSkill() {
        if (this.currentUses > 0) {
            this.currentUses--;
            this.currentCooldown = this.maxCooldown;
            return true;
        }
        return false;
    }

    updateCooldown() {
        if (this.currentCooldown > 0) {
            this.currentCooldown--;
        }
    }
}

// 棋盘类
class Board {
    constructor() {
        this.gridCells = [];
        this.grid = this.gridCells; // 添加别名以保持兼容性
        this.allPieces = [];
        this.redPieces = [];
        this.bluePieces = [];
        this.redSkills = [];
        this.blueSkills = [];
        this.rivers = [];
        this.redTraps = [];
        this.blueTraps = [];
        this.dens = [];

        // 初始化棋盘
        this.setupGridCells();
        this.setupSpecialCells();
        this.initPieces();
        this.initSkills();
        this.refreshAllTrapStates();
    }

    setupGridCells() {
        for (let row = 0; row < ROWS; row++) {
            this.gridCells[row] = [];
            for (let col = 0; col < COLS; col++) {
                this.gridCells[row][col] = new GridCell(row, col);
            }
        }
    }

    setupSpecialCells() {
        // ===================== 修正：地形坐标（根据用户要求更新） =====================
        // 设置河流 - 上方河流和下方河流
        // 上方河流位置为（1,3）（1,4）（1,5）（2,3）（2,4）（2,5）
        const upperRivers = [{row: 1, col: 3}, {row: 1, col: 4}, {row: 1, col: 5}, {row: 2, col: 3}, {row: 2, col: 4}, {row: 2, col: 5}];
        // 下方河流为（4,3）（4,4）（4,5）（5,3）（5,4）（5,5）
        const lowerRivers = [{row: 4, col: 3}, {row: 4, col: 4}, {row: 4, col: 5}, {row: 5, col: 3}, {row: 5, col: 4}, {row: 5, col: 5}];
        
        for (const {row, col} of [...upperRivers, ...lowerRivers]) {
            this.gridCells[row][col].setSpecialColor('river');
            this.rivers.push({row, col});
        }

        // 设置陷阱 - 左侧陷阱和右侧陷阱
        // 左侧陷阱位置为（2,0）（4,0）（3,1）
        const leftTraps = [{row: 2, col: 0}, {row: 4, col: 0}, {row: 3, col: 1}];
        for (const {row, col} of leftTraps) {
            this.gridCells[row][col].setSpecialColor('trap');
            this.gridCells[row][col].isPermanentTrap = true;
            this.gridCells[row][col].trapOwner = 'red';
            this.redTraps.push({row, col});
        }

        // 右侧陷阱为（2,8）（4,8）（3,7）
        const rightTraps = [{row: 2, col: 8}, {row: 4, col: 8}, {row: 3, col: 7}];
        for (const {row, col} of rightTraps) {
            this.gridCells[row][col].setSpecialColor('trap');
            this.gridCells[row][col].isPermanentTrap = true;
            this.gridCells[row][col].trapOwner = 'blue';
            this.blueTraps.push({row, col});
        }

        // 设置兽穴 - 左侧兽穴和右侧兽穴
        // 左侧兽穴正确位置是（3,0），右侧兽穴位（3,8）
        const leftDen = {row: 3, col: 0};
        this.gridCells[leftDen.row][leftDen.col].setSpecialColor('den');
        this.dens.push(leftDen);

        const rightDen = {row: 3, col: 8};
        this.gridCells[rightDen.row][rightDen.col].setSpecialColor('den');
        this.dens.push(rightDen);
    }

    initPieces() {
        // ===================== 修正：棋子初始位置（严格匹配Python原逻辑） =====================
        // 红方棋子布局（row 0-1，精准坐标）
        const redPiecesLayout = [
            {name: '象', row: 0, col: 2},
            {name: '狮', row: 6, col: 0},
            {name: '狗', row: 5, col: 1},
            {name: '狼', row: 2, col: 2},
            {name: '虎', row: 0, col: 0},
            {name: '鼠', row: 6, col: 2},
            {name: '豹', row: 4, col: 2},
            {name: '猫', row: 1, col: 1}
        ];

        // 蓝方棋子布局（row 5-6，精准坐标）
        const bluePiecesLayout = [
            {name: '象', row: 6, col: 6},
            {name: '狮', row: 0, col: 8},
            {name: '狗', row: 1, col: 7},
            {name: '狼', row: 4, col: 6},
            {name: '虎', row: 6, col: 8},
            {name: '鼠', row: 0 ,col: 6},
            {name: '豹', row: 2, col: 6},
            {name: '猫', row: 5, col: 7}
        ];

        // 创建红方棋子
        for (const pieceInfo of redPiecesLayout) {
            // 跳过红方兽穴位置(3,0)
            if (pieceInfo.row === 3 && pieceInfo.col === 0) {
                continue;
            }
            const piece = new Piece(pieceInfo.name, 'red', pieceInfo.row, pieceInfo.col);
            this.allPieces.push(piece);
            this.redPieces.push(piece);
            this.gridCells[pieceInfo.row][pieceInfo.col].piece = piece;
        }

        // 创建蓝方棋子
        for (const pieceInfo of bluePiecesLayout) {
            // 跳过蓝方兽穴位置(3,8)
            if (pieceInfo.row === 3 && pieceInfo.col === 8) {
                continue;
            }
            const piece = new Piece(pieceInfo.name, 'blue', pieceInfo.row, pieceInfo.col);
            this.allPieces.push(piece);
            this.bluePieces.push(piece);
            this.gridCells[pieceInfo.row][pieceInfo.col].piece = piece;
        }
    }

    initSkills() {
        // 红方技能
        this.redSkills = [
            new Skill('强化', 'red', 'strengthen', 3),
            new Skill('急行军', 'red', 'march', 4),
            new Skill('临时陷阱', 'red', 'temp_trap', 5)
        ];

        // 蓝方技能
        this.blueSkills = [
            new Skill('强化', 'blue', 'strengthen', 3),
            new Skill('急行军', 'blue', 'march', 4),
            new Skill('临时陷阱', 'blue', 'temp_trap', 5)
        ];
    }

    clearPieceTrapState(piece) {
        piece.is_trapped = false;
        piece.trapped_by = null;
    }

    applyTrapStateForPiece(piece) {
        const cell = this.gridCells[piece.row][piece.col];
        if ((cell.isPermanentTrap && cell.trapOwner !== piece.color) ||
            (cell.isTempTrap && cell.tempTrapOwner !== piece.color)) {
            piece.is_trapped = true;
            piece.trapped_by = cell.isPermanentTrap ? cell.trapOwner : cell.tempTrapOwner;
        } else {
            this.clearPieceTrapState(piece);
        }
    }

    refreshAllTrapStates() {
        for (const piece of this.allPieces) {
            if (!piece.captured) {
                this.applyTrapStateForPiece(piece);
            }
        }
    }

    isValidPos(row, col) {
        return row >= 0 && row < ROWS && col >= 0 && col < COLS;
    }

    getPieceAt(row, col) {
        if (!this.isValidPos(row, col)) return null;
        return this.gridCells[row][col].piece;
    }

    getValidMoves(piece) {
        const moves = [];
        const directions = [
            {row: -1, col: 0}, // 上
            {row: 1, col: 0},  // 下
            {row: 0, col: -1}, // 左
            {row: 0, col: 1}   // 右
        ];

        // 辅助函数：检查位置是否在河流中
        const isPositionInRiver = (row, col) => {
            return this.rivers.some(pos => pos.row === row && pos.col === col);
        };

        // 检查是否在河流中
        const isInRiver = isPositionInRiver(piece.row, piece.col);
        
        // 老鼠可以进入河流
        if (piece.name !== '鼠' && isInRiver) {
            return moves;
        }

        for (const dir of directions) {
            let newRow = piece.row + dir.row;
            let newCol = piece.col + dir.col;

            // 检查基本边界
            if (!this.isValidPos(newRow, newCol)) continue;

            // 检查目标位置是否是河流（非老鼠不能进入）
            const isTargetRiver = isPositionInRiver(newRow, newCol);
            if (piece.name !== '鼠' && isTargetRiver) {
                // 虎狮跳河逻辑
                if ((piece.name === '虎' || piece.name === '狮') && dir.col === 0) {
                    // 计算跳过河流后的位置
                    let jumpRow = newRow + dir.row;
                    // 检查边界
                    if (!this.isValidPos(jumpRow, newCol)) continue;
                    // 检查跳过的位置是否也是河流
                    if (isPositionInRiver(jumpRow, newCol)) {
                        // 继续跳
                        jumpRow += dir.row;
                        if (!this.isValidPos(jumpRow, newCol)) continue;
                    }
                    // 检查最终目标位置
                    const jumpTargetCell = this.gridCells[jumpRow][newCol];
                    const jumpTargetPiece = jumpTargetCell.piece;
                    // 检查是否可以移动到跳河后的位置
                    if (!jumpTargetPiece) {
                        moves.push({row: jumpRow, col: newCol});
                    } else if (jumpTargetPiece.color !== piece.color) {
                        if (piece.canCapture(jumpTargetPiece)) {
                            moves.push({row: jumpRow, col: newCol});
                        }
                    }
                }
                continue;
            }

            // 检查是否是兽穴
            const isDen = this.dens.some(pos => pos.row === newRow && pos.col === newCol);
            if (isDen) {
                // 不能进入自己的兽穴
                    if ((piece.color === 'red' && newRow === 3 && newCol === 0) || 
                        (piece.color === 'blue' && newRow === 3 && newCol === 8)) {
                        continue;
                    }
            }

            const targetCell = this.gridCells[newRow][newCol];
            const targetPiece = targetCell.piece;

            // 空地
            if (!targetPiece) {
                moves.push({row: newRow, col: newCol});
            } 
            // 敌方棋子
            else if (targetPiece.color !== piece.color) {
                if (piece.canCapture(targetPiece)) {
                    moves.push({row: newRow, col: newCol});
                }
            }
        }

        return moves;
    }

    movePiece(piece, toRow, toCol) {
        const fromRow = piece.row;
        const fromCol = piece.col;

        // 检查移动是否有效
        const validMoves = this.getValidMoves(piece);
        const isMoveValid = validMoves.some(pos => pos.row === toRow && pos.col === toCol);
        if (!isMoveValid) return false;

        // 获取目标位置的棋子
        const targetPiece = this.getPieceAt(toRow, toCol);

        // 执行移动
        this.gridCells[fromRow][fromCol].piece = null;
        this.gridCells[toRow][toCol].piece = piece;
        piece.row = toRow;
        piece.col = toCol;

        // 处理捕获
        if (targetPiece) {
            targetPiece.captured = true;
            this.gridCells[toRow][toCol].piece = piece;
        }

        // 刷新陷阱状态
        this.refreshAllTrapStates();

        return true;
    }

    activateSkillStrengthen(piece) {
        if (piece.name === '象') return false;
        
        // 提升一级
        const currentIndex = RANK_ORDER.indexOf(piece.original_name);
        if (currentIndex < RANK_ORDER.length - 1) {
            piece.name = RANK_ORDER[currentIndex + 1];
            piece.rank = RANK_VALUE[piece.name];
            piece.is_strengthened = true;
            piece.strengthen_duration = STRENGTHEN_DURATION;
            return true;
        }
        return false;
    }

    activateSkillMarch(piece) {
        piece.is_march_active = true;
        piece.march_duration = MARCH_DURATION;
        return true;
    }

    resetSkillEffects() {
        for (const piece of this.allPieces) {
            piece.resetBuffs();
        }

        // 更新临时陷阱
        for (let row = 0; row < ROWS; row++) {
            for (let col = 0; col < COLS; col++) {
                this.gridCells[row][col].updateTempTrap();
            }
        }

        // 更新技能冷却
        for (const skill of [...this.redSkills, ...this.blueSkills]) {
            skill.updateCooldown();
        }
    }

    draw(surface, hintMoves = null, selectedTargetCell = null, activeSkill = null, selectedPiece = null) {
        // 绘制所有单元格
        for (let row = 0; row < ROWS; row++) {
            for (let col = 0; col < COLS; col++) {
                const cell = this.gridCells[row][col];
                const isHint = hintMoves ? hintMoves.some(pos => pos.row === row && pos.col === col) : false;
                cell.draw(surface, isHint);
            }
        }

        // 绘制所有棋子
        for (const piece of this.allPieces) {
            if (!piece.captured) {
                const canCapture = selectedPiece && selectedPiece.color !== piece.color && selectedPiece.canCapture(piece);
                piece.draw(surface, canCapture);
            }
        }

        // 绘制技能栏
        this.drawSkillBar(surface);
    }

    drawSkillBar(surface) {
        // 绘制技能栏背景（使用渐变色增强视觉效果）
        const gradient = surface.createLinearGradient(0, 0, 0, SKILL_BAR_HEIGHT);
        gradient.addColorStop(0, 'rgb(220, 220, 220)');
        gradient.addColorStop(1, 'rgb(200, 200, 200)');
        surface.fillStyle = gradient;
        surface.fillRect(0, 0, SCREEN_WIDTH, SKILL_BAR_HEIGHT);
        
        // 绘制技能栏边框
        surface.strokeStyle = 'rgb(150, 150, 150)';
        surface.lineWidth = 1;
        surface.strokeRect(0, 0, SCREEN_WIDTH, SKILL_BAR_HEIGHT);

        // 优化的技能按钮参数
        const buttonSize = 60; // 减小按钮尺寸
        const buttonMargin = 5; // 增加按钮间距
        const verticalCenter = (SKILL_BAR_HEIGHT - buttonSize) / 2; // 垂直居中

        // 绘制红方技能（从左侧开始）
        for (let i = 0; i < this.redSkills.length; i++) {
            const skill = this.redSkills[i];
            const x = i * (buttonSize + buttonMargin) + buttonMargin;
            const y = verticalCenter;
            skill.draw(surface, x, y, buttonSize, buttonSize);
        }

        // 绘制蓝方技能（从右侧开始）
        for (let i = 0; i < this.blueSkills.length; i++) {
            const skill = this.blueSkills[i];
            const x = SCREEN_WIDTH - (i + 1) * (buttonSize + buttonMargin) + buttonMargin;
            const y = verticalCenter;
            skill.draw(surface, x, y, buttonSize, buttonSize);
        }
    }
}

// 游戏主类
class AnimalChessGame {
    constructor() {
        this.board = new Board();
        this.currentPlayer = 'red';
        this.selectedPiece = null;
        this.selectedTargetCell = null;
        this.activeSkill = null;
        this.gameOver = false;
        this.winner = null;
        this.turnEnded = false;
        this.gameMode = 'two-player'; // 'two-player', 'human-ai', 'ai-vs-ai'
        this.aiSpeed = 1000;
        this.aiThinking = false;
    }

    switchPlayer() {
        this.currentPlayer = this.currentPlayer === 'red' ? 'blue' : 'red';
        this.selectedPiece = null;
        this.selectedTargetCell = null;
        this.activeSkill = null;
        this.board.resetSkillEffects();
    }

    getPlayerName(color) {
        return color === 'red' ? '红方' : '蓝方';
    }

    checkGameOver() {
        // 检查是否有棋子进入对方兽穴
        // 检查蓝方棋子是否进入红方兽穴 (3, 0)
        const redDenPiece = this.board.getPieceAt(3, 0);
        if (redDenPiece && redDenPiece.color === 'blue') {
            this.gameOver = true;
            this.winner = 'blue';
            return true;
        }
        
        // 检查红方棋子是否进入蓝方兽穴 (3, 8)
        const blueDenPiece = this.board.getPieceAt(3, 8);
        if (blueDenPiece && blueDenPiece.color === 'red') {
            this.gameOver = true;
            this.winner = 'red';
            return true;
        }

        // 检查是否有一方没有可移动的棋子
        let redCanMove = false;
        let blueCanMove = false;

        for (const piece of this.board.allPieces) {
            if (piece.captured) continue;
            
            const validMoves = this.board.getValidMoves(piece);
            if (validMoves.length > 0) {
                if (piece.color === 'red') {
                    redCanMove = true;
                } else {
                    blueCanMove = true;
                }
            }
        }

        if (!redCanMove) {
            this.gameOver = true;
            this.winner = 'blue';
            return true;
        }

        if (!blueCanMove) {
            this.gameOver = true;
            this.winner = 'red';
            return true;
        }

        return false;
    }

    cancelActiveSkill() {
        this.activeSkill = null;
        this.selectedTargetCell = null;
    }

    handleSkillClick(skill) {
        // 检查技能是否属于当前玩家且可用
        if (skill.owner !== this.currentPlayer) return;
        if (skill.currentCooldown > 0) return;
        if (skill.currentUses <= 0) return;

        this.activeSkill = skill;
    }

    handleSkillTargetSelect(cell) {
        if (!this.activeSkill) return;

        const success = this.executeSkill(this.activeSkill, cell);
        if (success) {
            this.activeSkill = null;
            
            // 检查游戏是否结束
            if (this.checkGameOver()) {
                return;
            }
        }
    }

    executeSkill(skill, cell) {
        // 检查技能是否已经用完
        if (skill.currentUses <= 0) {
            return false;
        }

        if (skill.skillType === 'temp_trap') {
            // 临时陷阱：选空格
            if (!cell.piece && !this.board.rivers.some(pos => pos.row === cell.row && pos.col === cell.col)) {
                const isDen = this.board.dens.some(pos => pos.row === cell.row && pos.col === cell.col);
                if (!isDen) {
                    cell.activateTempTrap(skill.owner);
                    // 立即减少使用次数
                    skill.useSkill();
                    // 临时陷阱技能使用后切换玩家
                    this.switchPlayer();
                    return true;
                }
            }
        } else if (skill.skillType === 'march') {
            // 急行军：选己方棋子
            if (cell.piece && cell.piece.color === skill.owner) {
                const success = this.board.activateSkillMarch(cell.piece);
                if (success) {
                    // 立即减少使用次数
                    skill.useSkill();
                }
                return success;
            }
        } else if (skill.skillType === 'strengthen') {
            // 强化：选己方非大象棋子
            if (cell.piece && cell.piece.color === skill.owner && cell.piece.name !== '象') {
                const success = this.board.activateSkillStrengthen(cell.piece);
                if (success) {
                    // 立即减少使用次数
                    skill.useSkill();
                }
                return success;
            }
        }

        return false;
    }

    handleMouseClick(pos) {
        if (this.gameOver) return;

        const x = pos.x;
        const y = pos.y;

        // 检查是否点击了技能栏
        if (y < SKILL_BAR_HEIGHT) {
            this.handleSkillBarClick(x, y);
            return;
        }

        // 处理棋盘点击
        const col = Math.floor(x / CELL_SIZE);
        const row = Math.floor((y - SKILL_BAR_HEIGHT) / CELL_SIZE);

        // 检查是否点击在棋盘范围内
        if (row < 0 || row >= ROWS || col < 0 || col >= COLS) return;

        if (this.activeSkill) {
            // 技能选择模式
            const cell = this.board.gridCells[row][col];
            this.handleSkillTargetSelect(cell);
        } else {
            // 普通棋子选择和移动模式
            const clickedPiece = this.board.getPieceAt(row, col);

            if (this.selectedPiece) {
                // 已经选中了棋子，尝试移动
                if (clickedPiece && clickedPiece.color === this.currentPlayer) {
                    // 选择了己方另一个棋子
                    this.selectedPiece.selected = false;
                    this.selectedPiece = clickedPiece;
                    this.selectedPiece.selected = true;
                } else {
                    // 尝试移动到目标位置
                    const success = this.board.movePiece(this.selectedPiece, row, col);
                    if (success) {
                        this.selectedPiece.selected = false;
                        this.selectedPiece = null;
                        
                        // 检查游戏是否结束
                        if (this.checkGameOver()) {
                            return;
                        }
                        
                        // 结束回合
                        this.switchPlayer();
                    }
                }
            } else {
                // 未选中棋子，尝试选择
                if (clickedPiece && clickedPiece.color === this.currentPlayer) {
                    this.selectedPiece = clickedPiece;
                    this.selectedPiece.selected = true;
                }
            }
        }
    }

    handleSkillBarClick(x, y) {
        // 使用与drawSkillBar相同的按钮参数
        const buttonSize = 60;
        const buttonMargin = 5;
        const verticalCenter = (SKILL_BAR_HEIGHT - buttonSize) / 2;

        // 检查红方技能
        for (let i = 0; i < this.board.redSkills.length; i++) {
            const skill = this.board.redSkills[i];
            const skillX = i * (buttonSize + buttonMargin) + buttonMargin;
            const skillY = verticalCenter;
            const skillWidth = buttonSize;
            const skillHeight = buttonSize;

            if (x >= skillX && x <= skillX + skillWidth && y >= skillY && y <= skillY + skillHeight) {
                this.handleSkillClick(skill);
                return;
            }
        }

        // 检查蓝方技能
        for (let i = 0; i < this.board.blueSkills.length; i++) {
            const skill = this.board.blueSkills[i];
            const skillX = SCREEN_WIDTH - (i + 1) * (buttonSize + buttonMargin) + buttonMargin;
            const skillY = verticalCenter;
            const skillWidth = buttonSize;
            const skillHeight = buttonSize;

            if (x >= skillX && x <= skillX + skillWidth && y >= skillY && y <= skillY + skillHeight) {
                this.handleSkillClick(skill);
                return;
            }
        }
    }

    drawInfoBar(surface) {
        // 游戏信息显示在控制台或HTML元素中
        // 在JavaScript版本中，我们使用HTML的#game-info元素
    }

    // AI相关方法
    getValidActions() {
        const validActions = [];
        const playerPieces = this.board.allPieces.filter(p => p.color === this.currentPlayer && !p.captured);

        // 移动动作
        for (let i = 0; i < playerPieces.length; i++) {
            const piece = playerPieces[i];
            const validMoves = this.board.getValidMoves(piece);
            for (const move of validMoves) {
                validActions.push({
                    type: 'move',
                    pieceIndex: i,
                    piece: piece,
                    toRow: move.row,
                    toCol: move.col
                });
            }
        }

        // 技能动作
        const playerSkills = this.currentPlayer === 'red' ? this.board.redSkills : this.board.blueSkills;
        for (const skill of playerSkills) {
            if (skill.currentCooldown === 0 && skill.currentUses > 0) {
                if (skill.skillType === 'temp_trap') {
                    // 临时陷阱：空格
                    for (let row = 0; row < ROWS; row++) {
                        for (let col = 0; col < COLS; col++) {
                            const cell = this.board.gridCells[row][col];
                            if (!cell.piece && !this.board.rivers.some(pos => pos.row === row && pos.col === col)) {
                                const isDen = this.board.dens.some(pos => pos.row === row && pos.col === col);
                                if (!isDen) {
                                    validActions.push({
                                        type: 'skill',
                                        skill: skill,
                                        target: {row, col}
                                    });
                                }
                            }
                        }
                    }
                } else if (skill.skillType === 'march') {
                    // 急行军：己方棋子
                    for (const piece of playerPieces) {
                        validActions.push({
                            type: 'skill',
                            skill: skill,
                            target: piece
                        });
                    }
                } else if (skill.skillType === 'strengthen') {
                    // 强化：己方非大象棋子
                    for (const piece of playerPieces) {
                        if (piece.name !== '象') {
                            validActions.push({
                                type: 'skill',
                                skill: skill,
                                target: piece
                            });
                        }
                    }
                }
            }
        }

        return validActions;
    }

    // 获取游戏状态的JSON表示，用于与AI服务器通信
    getGameStateForAI() {
        const state = {
            board: [],
            currentPlayer: this.currentPlayer
        };

        // 构建棋盘状态
        for (let row = 0; row < ROWS; row++) {
            state.board[row] = [];
            for (let col = 0; col < COLS; col++) {
                const cell = this.board.gridCells[row][col];
                const cellState = {
                    row: row,
                    col: col,
                    isRiver: this.board.rivers.some(pos => pos.row === row && pos.col === col),
                    isTrap: this.board.redTraps.some(pos => pos.row === row && pos.col === col) || 
                           this.board.blueTraps.some(pos => pos.row === row && pos.col === col),
                    isDen: this.board.dens.some(pos => pos.row === row && pos.col === col),
                    isTempTrap: cell.isTempTrap,
                    tempTrapOwner: cell.tempTrapOwner,
                    tempTrapRemaining: cell.tempTrapRemaining,
                    piece: null
                };

                // 添加棋子信息
                if (cell.piece) {
                    cellState.piece = {
                        name: cell.piece.name,
                        color: cell.piece.color,
                        rank: cell.piece.rank,
                        isMarchActive: cell.piece.is_march_active,
                        isStrengthened: cell.piece.is_strengthened,
                        isTrapped: cell.piece.is_trapped,
                        trappedBy: cell.piece.trapped_by
                    };
                }

                state.board[row][col] = cellState;
            }
        }

        return state;
    }

    // 调用AI服务器获取动作
    async getAIActionFromServer() {
        try {
            console.log('正在向AI服务器请求动作...');
            const gameState = this.getGameStateForAI();
            const validActions = this.getValidActions();
            console.log('发送的游戏状态:', gameState);
            console.log('发送的有效动作:', validActions);

            // 发送请求到AI服务器
            const response = await fetch('http://localhost:5000/get_action', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    state: gameState,
                    valid_actions: validActions
                })
            });

            console.log('AI服务器响应状态:', response.status);
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error('AI服务器响应错误: ' + response.status + ' - ' + errorText);
            }

            const data = await response.json();
            console.log('AI服务器返回的动作:', data.action);
            return data.action;
        } catch (error) {
            console.error('获取AI动作失败，使用随机动作:', error);
            // 如果AI服务器不可用，使用随机AI
            return this.chooseRandomAction();
        }
    }

    // 简单的随机AI（作为备用）
    chooseRandomAction() {
        const validActions = this.getValidActions();
        if (validActions.length === 0) return null;

        // 优先选择移动动作
        const moveActions = validActions.filter(action => action.type === 'move');
        if (moveActions.length > 0) {
            return moveActions[Math.floor(Math.random() * moveActions.length)];
        }

        // 否则选择技能动作
        return validActions[Math.floor(Math.random() * validActions.length)];
    }

    // AI动作选择（优先使用服务器AI）
    async chooseAIAction() {
        // 尝试从服务器获取动作
        const serverAction = await this.getAIActionFromServer();
        if (serverAction) {
            return serverAction;
        }

        // 如果服务器不可用，使用随机AI
        return this.chooseRandomAction();
    }

    executeAIAction(action) {
        if (!action) return;

        if (action.type === 'move') {
            this.board.movePiece(action.piece, action.toRow, action.toCol);
        } else if (action.type === 'skill') {
            if (action.skill.skillType === 'temp_trap') {
                const cell = this.board.gridCells[action.target.row][action.target.col];
                this.executeSkill(action.skill, cell);
            } else {
                const cell = this.board.gridCells[action.target.row][action.target.col];
                this.executeSkill(action.skill, cell);
            }
            action.skill.useSkill();
        }
    }

    // AI回合
    async aiTurn() {
        if (this.gameOver) return;

        this.aiThinking = true;
        
        // 模拟AI思考时间
        await new Promise(resolve => setTimeout(resolve, this.aiSpeed));

        const action = await this.chooseAIAction();
        if (action) {
            this.executeAIAction(action);
        }

        this.aiThinking = false;

        // 检查游戏是否结束
        if (this.checkGameOver()) {
            return;
        }

        // 切换玩家
        this.switchPlayer();
    }
}

// 游戏控制器
class GameController {
    constructor() {
        this.canvas = document.getElementById('game-canvas');
        this.ctx = this.canvas.getContext('2d');
        this.game = new AnimalChessGame();
        this.gameInfo = document.getElementById('game-info');
        this.modeButtons = {
            twoPlayer: document.getElementById('two-player'),
            humanAI: document.getElementById('human-ai'),
            aiVsAi: document.getElementById('ai-vs-ai')
        };
        this.newGameButton = document.getElementById('new-game');
        this.aiSpeedSlider = document.getElementById('speed-slider');
        this.aiSpeedValue = document.getElementById('speed-value');
        this.aiSpeedContainer = document.getElementById('ai-speed');
        
        // 保存当前选择的游戏模式和AI速度
        this.currentGameMode = this.game.gameMode; // 默认双人对战
        this.currentAISpeed = this.game.aiSpeed;   // 默认1000ms

        this.setupEventListeners();
        this.updateGameInfo();
        this.draw();
    }

    setupEventListeners() {
        // 模式选择
        this.modeButtons.twoPlayer.addEventListener('click', () => this.setMode('two-player'));
        this.modeButtons.humanAI.addEventListener('click', () => this.setMode('human-ai'));
        this.modeButtons.aiVsAi.addEventListener('click', () => this.setMode('ai-vs-ai'));

        // 新游戏
        this.newGameButton.addEventListener('click', () => this.newGame());

        // AI速度调整
        this.aiSpeedSlider.addEventListener('input', (e) => {
            this.game.aiSpeed = parseInt(e.target.value);
            this.currentAISpeed = this.game.aiSpeed; // 保存当前AI速度
            this.aiSpeedValue.textContent = `${this.game.aiSpeed}ms`;
        });

        // 鼠标点击
        this.canvas.addEventListener('click', (e) => {
            const rect = this.canvas.getBoundingClientRect();
            const pos = {
                x: e.clientX - rect.left,
                y: e.clientY - rect.top
            };
            this.game.handleMouseClick(pos);
            this.updateGameInfo();
            this.draw();

            // 检查是否需要AI回合
            if ((this.game.gameMode === 'human-ai' && this.game.currentPlayer === 'blue') || 
                (this.game.gameMode === 'ai-vs-ai' && !this.game.aiThinking)) {
                this.runAITurn();
            }
        });
    }

    setMode(mode) {
        // 更新按钮状态
        for (const [key, button] of Object.entries(this.modeButtons)) {
            button.classList.remove('active');
        }
        
        if (mode === 'two-player') {
            this.modeButtons.twoPlayer.classList.add('active');
        } else if (mode === 'human-ai') {
            this.modeButtons.humanAI.classList.add('active');
        } else if (mode === 'ai-vs-ai') {
            this.modeButtons.aiVsAi.classList.add('active');
        }

        this.game.gameMode = mode;
        this.currentGameMode = mode; // 保存当前游戏模式
        this.updateGameInfo();
        
        // 显示/隐藏AI速度调整
        if (mode === 'human-ai' || mode === 'ai-vs-ai') {
            this.aiSpeedContainer.style.display = 'block';
        } else {
            this.aiSpeedContainer.style.display = 'none';
        }

        this.newGame();
    }

    newGame() {
        this.game = new AnimalChessGame();
        this.game.gameMode = this.currentGameMode; // 使用保存的游戏模式
        this.game.aiSpeed = this.currentAISpeed;   // 使用保存的AI速度
        this.updateGameInfo();
        this.draw();

        // 如果是AI vs AI模式，自动开始游戏
        if (this.game.gameMode === 'ai-vs-ai') {
            setTimeout(() => this.runAITurn(), 1000);
        }
    }

    updateGameInfo() {
        let infoText = '';
        
        if (this.game.gameOver) {
            infoText = `游戏结束！${this.game.getPlayerName(this.game.winner)}获胜！`;
        } else {
            const modeText = {
                'two-player': '双人对战',
                'human-ai': '人机对战（人类红方）',
                'ai-vs-ai': 'AI博弈'
            };
            
            infoText = `当前模式：${modeText[this.game.gameMode]} | 当前玩家：${this.game.getPlayerName(this.game.currentPlayer)}`;
        }
        
        this.gameInfo.textContent = infoText;
    }

    draw() {
        // 清除画布
        this.ctx.clearRect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT);

        // 绘制棋盘
        const selectedPiece = this.game.selectedPiece;
        let hintMoves = [];
        if (this.game.activeSkill) {
            // 生成技能的有效目标提示
            hintMoves = this.getSkillHintMoves();
        } else if (selectedPiece) {
            hintMoves = this.game.board.getValidMoves(selectedPiece);
        }

        this.game.board.draw(this.ctx, hintMoves, this.game.selectedTargetCell, this.game.activeSkill, selectedPiece);

        // 绘制信息栏
        this.game.drawInfoBar(this.ctx);
    }

    getSkillHintMoves() {
        const skill = this.game.activeSkill;
        const hintMoves = [];

        if (!skill) return hintMoves;

        const board = this.game.board;
        const currentPlayer = this.game.currentPlayer;

        if (skill.skillType === 'temp_trap') {
            // 临时陷阱：空格，非河流，非兽穴
            for (let row = 0; row < ROWS; row++) {
                for (let col = 0; col < COLS; col++) {
                    const cell = board.grid[row][col];
                    if (!cell.piece && 
                        !board.rivers.some(pos => pos.row === row && pos.col === col) &&
                        !board.dens.some(pos => pos.row === row && pos.col === col)) {
                        hintMoves.push({row, col});
                    }
                }
            }
        } else if (skill.skillType === 'march' || skill.skillType === 'strengthen') {
            // 急行军和强化：己方棋子
            for (const piece of board.allPieces) {
                if (!piece.captured && piece.color === currentPlayer) {
                    if (skill.skillType === 'strengthen' && piece.name === '象') {
                        // 强化不能用于象
                        continue;
                    }
                    hintMoves.push({row: piece.row, col: piece.col});
                }
            }
        }

        return hintMoves;
    }

    async runAITurn() {
        if (this.game.gameOver) return;
        if (this.game.aiThinking) return;

        await this.game.aiTurn();
        this.updateGameInfo();
        this.draw();

        // AI vs AI模式下，继续下一回合
        if (this.game.gameMode === 'ai-vs-ai' && !this.game.gameOver) {
            setTimeout(() => this.runAITurn(), 1000);
        }
    }
}

// 初始化游戏
document.addEventListener('DOMContentLoaded', () => {
    new GameController();
});
