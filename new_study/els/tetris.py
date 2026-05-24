"""
俄罗斯方块小游戏 — Python + pygame
"""
from __future__ import annotations

import random
import sys
from typing import Iterable, Sequence

import pygame

# ---------- 常量 ----------
CELL = 28
COLS = 10
ROWS = 20  # 可见行数
HIDDEN_ROWS = 2  # 顶部缓冲区，便于生成方块
TOTAL_ROWS = ROWS + HIDDEN_ROWS

WIDTH = COLS * CELL + 220
HEIGHT = ROWS * CELL

BLACK = (15, 15, 22)
GRID_LINE = (40, 40, 55)
WHITE = (230, 230, 235)
ACCENT = (100, 200, 255)

# I, O, T, S, Z, J, L — (名称, (r,g,b), 各旋转状态下的相对格子坐标)
ROTATIONS = {
    "I": (
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ),
    "O": (
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
    ),
    "T": (
        [(0, 1), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 1)],
        [(0, 1), (1, 0), (1, 1), (2, 1)],
    ),
    "S": (
        [(0, 1), (0, 2), (1, 0), (1, 1)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 1), (1, 2), (2, 0), (2, 1)],
        [(0, 0), (1, 0), (1, 1), (2, 1)],
    ),
    "Z": (
        [(0, 0), (0, 1), (1, 1), (1, 2)],
        [(0, 2), (1, 1), (1, 2), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(0, 1), (1, 0), (1, 1), (2, 0)],
    ),
    "J": (
        [(0, 0), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (0, 2), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 0), (2, 1)],
    ),
    "L": (
        [(0, 2), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (1, 2), (2, 0)],
        [(0, 0), (0, 1), (1, 1), (2, 1)],
    ),
}

COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (180, 0, 255),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (255, 165, 0),
}

PIECE_KEYS = list(ROTATIONS.keys())


def new_board() -> list[list[str | None]]:
    return [[None for _ in range(COLS)] for _ in range(TOTAL_ROWS)]


def piece_cells(
    name: str, rotation: int, anchor_r: int, anchor_c: int
) -> list[tuple[int, int]]:
    cells = []
    for dr, dc in ROTATIONS[name][rotation % 4]:
        cells.append((anchor_r + dr, anchor_c + dc))
    return cells


def valid_position(board: Sequence[Sequence[str | None]], cells: Iterable[tuple[int, int]]) -> bool:
    for r, c in cells:
        if c < 0 or c >= COLS or r >= TOTAL_ROWS:
            return False
        if r >= 0 and board[r][c] is not None:
            return False
    return True


def lock_piece(board: list[list[str | None]], name: str, cells: list[tuple[int, int]]) -> None:
    for r, c in cells:
        if 0 <= r < TOTAL_ROWS and 0 <= c < COLS:
            board[r][c] = name


def clear_lines(board: list[list[str | None]]) -> int:
    """删除满行，返回消除行数"""
    cleared = 0
    new_rows: list[list[str | None]] = []
    for r in range(TOTAL_ROWS):
        if all(board[r][c] is not None for c in range(COLS)):
            cleared += 1
        else:
            new_rows.append(board[r][:])
    # 顶部补足空行
    while len(new_rows) < TOTAL_ROWS:
        new_rows.insert(0, [None for _ in range(COLS)])
    for i in range(TOTAL_ROWS):
        board[i] = new_rows[i]
    return cleared


def ghost_cells(board: Sequence[Sequence[str | None]], name: str, rot: int, ar: int, ac: int) -> list[tuple[int, int]]:
    while True:
        nxt = piece_cells(name, rot, ar + 1, ac)
        if not valid_position(board, nxt):
            break
        ar += 1
    return piece_cells(name, rot, ar, ac)


def draw_cell(
    surface: pygame.Surface,
    cx: int,
    cy: int,
    color: tuple[int, int, int],
    border: tuple[int, int, int],
) -> None:
    pygame.draw.rect(surface, color, (cx + 2, cy + 2, CELL - 4, CELL - 4), border_radius=3)
    pygame.draw.rect(surface, border, (cx + 1, cy + 1, CELL - 2, CELL - 2), width=1, border_radius=3)


def draw_board(
    surface: pygame.Surface,
    board: list[list[str | None]],
    preview_x: int,
) -> None:
    ox, oy = 10, 10
    for r in range(HIDDEN_ROWS, TOTAL_ROWS):  # 只画可见区
        for c in range(COLS):
            cx = ox + c * CELL
            cy = oy + (r - HIDDEN_ROWS) * CELL
            pygame.draw.rect(surface, BLACK, (cx, cy, CELL, CELL))
            pygame.draw.rect(surface, GRID_LINE, (cx, cy, CELL, CELL), 1)
            name = board[r][c]
            if name:
                col = COLORS[name]
                light = tuple(min(255, x + 40) for x in col)
                draw_cell(surface, cx, cy, col, light)

    # 侧栏背景
    pygame.draw.rect(surface, (25, 25, 35), (preview_x, 0, WIDTH - preview_x, HEIGHT))

    font = pygame.font.SysFont("consolas", 20)
    y = 20
    title = font.render("俄罗斯方块", True, ACCENT)
    surface.blit(title, (preview_x + 12, y))
    y += 40


def draw_side_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    preview_x: int,
    score: int,
    lines: int,
    level: int,
    next_name: str,
) -> None:
    x = preview_x + 12
    y = 70
    for text in (
        f"分数: {score}",
        f"行数: {lines}",
        f"等级: {level}",
        "",
        "下一块:",
    ):
        if text:
            surface.blit(font.render(text, True, WHITE), (x, y))
        y += 26

    # 预览 4x4
    ox = x
    oy = y + 8
    cells = ROTATIONS[next_name][0]
    min_r = min(r for r, _ in cells)
    min_c = min(c for _, c in cells)
    for dr, dc in cells:
        cr, cc = dr - min_r, dc - min_c
        cx = ox + cc * (CELL // 2)
        cy = oy + cr * (CELL // 2)
        col = COLORS[next_name]
        light = tuple(min(255, v + 40) for v in col)
        pygame.draw.rect(surface, col, (cx, cy, CELL // 2 - 2, CELL // 2 - 2), border_radius=2)
        pygame.draw.rect(surface, light, (cx, cy, CELL // 2 - 2, CELL // 2 - 2), width=1, border_radius=2)

    y = oy + 3 * CELL // 2 + 30
    help_lines = [
        "← → 移动",
        "↓ 软降",
        "↑ 旋转",
        "空格 硬降",
        "P 暂停",
        "ESC 退出",
    ]
    surface.blit(font.render("操作:", True, ACCENT), (x, y))
    y += 28
    small = pygame.font.SysFont("consolas", 16)
    for line in help_lines:
        surface.blit(small.render(line, True, (180, 180, 190)), (x, y))
        y += 22


def draw_overlay(surface: pygame.Surface, text: str, sub: str | None = None) -> None:
    overlay = pygame.Surface((COLS * CELL + 20, ROWS * CELL + 20), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surface.blit(overlay, (5, 5))
    big = pygame.font.SysFont("consolas", 36, bold=True)
    small = pygame.font.SysFont("consolas", 22)
    tw = big.render(text, True, WHITE).get_width()
    surface.blit(big.render(text, True, WHITE), ((COLS * CELL + 20 - tw) // 2, HEIGHT // 2 - 40))
    if sub:
        sw = small.render(sub, True, ACCENT).get_width()
        surface.blit(small.render(sub, True, ACCENT), ((COLS * CELL + 20 - sw) // 2, HEIGHT // 2 + 10))


def main() -> None:
    pygame.init()
    pygame.display.set_caption("俄罗斯方块 Tetris")
    preview_x = COLS * CELL + 20
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 20)

    board = new_board()
    nxt = random.choice(PIECE_KEYS)
    current: str = ""  # 由 spawn() 赋值（满足 nonlocal 绑定）
    rot = 0
    ar, ac = 0, COLS // 2 - 2
    fall_ms = 500
    fall_acc = 0
    score = 0
    lines_total = 0
    level = 1
    paused = False
    game_over = False

    def spawn() -> bool:
        nonlocal current, nxt, rot, ar, ac, game_over
        current = nxt
        nxt = random.choice(PIECE_KEYS)
        rot = 0
        ar, ac = 0, COLS // 2 - 2
        if not valid_position(board, piece_cells(current, rot, ar, ac)):
            game_over = True
            return False
        return True

    spawn()

    while True:
        dt = clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if game_over and event.key == pygame.K_r:
                    board = new_board()
                    score = lines_total = 0
                    level = 1
                    fall_ms = 500
                    game_over = False
                    spawn()
                if game_over:
                    continue
                if event.key == pygame.K_p:
                    paused = not paused
                if paused:
                    continue
                cells_now = piece_cells(current, rot, ar, ac)
                if event.key == pygame.K_LEFT:
                    cand = [(r, c - 1) for r, c in cells_now]
                    if valid_position(board, cand):
                        ac -= 1
                elif event.key == pygame.K_RIGHT:
                    cand = [(r, c + 1) for r, c in cells_now]
                    if valid_position(board, cand):
                        ac += 1
                elif event.key == pygame.K_DOWN:
                    cand = [(r + 1, c) for r, c in cells_now]
                    if valid_position(board, cand):
                        ar += 1
                        score += 1
                    else:
                        lock_piece(board, current, cells_now)
                        n = clear_lines(board)
                        if n:
                            lines_total += n
                            # 单行 100×等级，双线 300×… ，简单计分
                            base = [0, 100, 300, 500, 800][min(n, 4)]
                            score += base * level
                            level = 1 + lines_total // 10
                            fall_ms = max(120, 500 - (level - 1) * 35)
                        if not spawn():
                            pass
                elif event.key == pygame.K_UP:
                    new_rot = (rot + 1) % 4
                    cand = piece_cells(current, new_rot, ar, ac)
                    if valid_position(board, cand):
                        rot = new_rot
                elif event.key == pygame.K_SPACE:
                    while True:
                        cand = piece_cells(current, rot, ar + 1, ac)
                        if not valid_position(board, cand):
                            break
                        ar += 1
                        score += 2
                    lock_piece(board, current, piece_cells(current, rot, ar, ac))
                    n = clear_lines(board)
                    if n:
                        lines_total += n
                        base = [0, 100, 300, 500, 800][min(n, 4)]
                        score += base * level
                        level = 1 + lines_total // 10
                        fall_ms = max(120, 500 - (level - 1) * 35)
                    spawn()

        screen.fill(BLACK)
        draw_board(screen, board, preview_x)

        if not paused and not game_over:
            fall_acc += dt
            if fall_acc >= fall_ms:
                fall_acc %= fall_ms
                cells_now = piece_cells(current, rot, ar, ac)
                cand = [(r + 1, c) for r, c in cells_now]
                if valid_position(board, cand):
                    ar += 1
                else:
                    lock_piece(board, current, cells_now)
                    n = clear_lines(board)
                    if n:
                        lines_total += n
                        base = [0, 100, 300, 500, 800][min(n, 4)]
                        score += base * level
                        level = 1 + lines_total // 10
                        fall_ms = max(120, 500 - (level - 1) * 35)
                    spawn()

        # 幽灵块 + 当前块
        if not game_over:
            ox, oy = 10, 10
            ghosts = ghost_cells(board, current, rot, ar, ac)
            for gr, gc in ghosts:
                if gr < HIDDEN_ROWS:
                    continue
                cx = ox + gc * CELL
                cy = oy + (gr - HIDDEN_ROWS) * CELL
                pygame.draw.rect(
                    surface=screen,
                    color=(*COLORS[current],),
                    rect=(cx + 6, cy + 6, CELL - 12, CELL - 12),
                    width=1,
                    border_radius=2,
                )
            for r, c in piece_cells(current, rot, ar, ac):
                if r < HIDDEN_ROWS:
                    continue
                cx = ox + c * CELL
                cy = oy + (r - HIDDEN_ROWS) * CELL
                col = COLORS[current]
                light = tuple(min(255, x + 40) for x in col)
                draw_cell(screen, cx, cy, col, light)

        draw_side_text(screen, font, preview_x, score, lines_total, level, nxt)

        if paused:
            draw_overlay(screen, "暂停", "按 P 继续")
        if game_over:
            draw_overlay(screen, "游戏结束", "按 R 重新开始")

        pygame.display.flip()


if __name__ == "__main__":
    main()
