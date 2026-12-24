import random
import pygame
import asyncio

COLS, ROWS = 10, 20
CELL = 30
SIDE_PANEL = 180
WIDTH = COLS * CELL + SIDE_PANEL
HEIGHT = ROWS * CELL
FPS = 60

BG_COLOR = (18,20,28)
GRID_COLOR = (18,40,54)
TEXT_COLOR = (235,240,250)

START_BTN_RECT = pygame.Rect(COLS * CELL + 16, 360, 148, 40)
PAUSE_BTN_RECT = pygame.Rect(COLS * CELL + 16, 412, 148, 40)

SHAPES = {
    "I": ([(0, 1), (1, 1), (2, 1), (3, 1)], (0, 240, 240)),
    "O": ([(1, 0), (2, 0), (1, 1), (2, 1)], (240, 220, 0)),
    "T": ([(1, 0), (0, 1), (1, 1), (2, 1)], (160, 0, 240)),
    "S": ([(1, 0), (2, 0), (0, 1), (1, 1)], (0, 230, 110)),
    "Z": ([(0, 0), (1, 0), (1, 1), (2, 1)], (235, 50, 70)),
    "J": ([(0, 0), (0, 1), (1, 1), (2, 1)], (50, 100, 240)),
    "L": ([(2, 0), (0, 1), (1, 1), (2, 1)], (245, 140, 20)),
}

LINE_SCORES = {0: 0, 1: 100, 2: 300, 3:500, 4:800}

class Piece:
    def __init__(self, kind=None):
        self.kind = kind or random.choice(list(SHAPES.keys()))
        cells, self.color = SHAPES[self.kind]
        self.cells = list(cells)
        self.x = COLS // 2 - 2
        self.y = 0

    def rotated_cells(self):
        return [(3 - y, x) for x, y in self.cells]

def create_grid():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]

def valid_position(grid, cells, offset_x, offset_y):
    for cx, cy in cells:
        x = offset_x + cx
        y = offset_y + cy
        if x < 0 or x >= COLS or y >= ROWS:
            return False
        if y >= 0 and grid[y][x] is not None:
            return False
    return True

def lock_piece(grid, piece):
    for cx, cy in piece.cells:
        x = piece.x + cx
        y = piece.y + cy
        if 0 <= y < ROWS and 0 <= x < COLS:
            grid[y][x] = piece.color

def clear_lines(grid):
    remaining = [row for row in grid if any(cell is None for cell in row)]
    cleared = ROWS - len(remaining)
    for _ in range(cleared):
        remaining.insert(0, [None for _ in range(COLS)])
    return remaining, cleared

def draw_cell(surface, x, y, color):
    rect = pygame.Rect(x * CELL, y * CELL, CELL, CELL)
    pygame.draw.rect(surface, color, rect)
    pygame.draw.rect(surface, BG_COLOR, rect, 1)

def draw_button(surface, font, rect, label, bg_color, active=True):
    color = bg_color if active else (55, 60, 75)
    pygame.draw.rect(surface, color, rect, border_radius=6)
    pygame.draw.rect(surface, (210, 220, 235), rect, width=1, border_radius=6)
    text = font.render(label, True, TEXT_COLOR if active else (150, 158, 175))
    surface.blit(text, text.get_rect(center=rect.center))

def draw_game(surface, font, btn_font, grid, current, next_piece, score, best_score, lines, started, paused, game_over):
    surface.fill(BG_COLOR)

    for y in range(ROWS):
        for x in range(COLS):
            pygame.draw.rect(surface, GRID_COLOR, (x * CELL, y * CELL, CELL, CELL), 1)
            if grid[y][x] is not None:
                draw_cell(surface, x, y, grid[y][x])

    if started:
        for cx, cy in current.cells:
            px, py = current.x + cx, current.y + cy
            if py >= 0:
                draw_cell(surface, px, py, current.color)

    panel_x = COLS * CELL + 16
    surface.blit(font.render(f"Puntos: {score}", True, TEXT_COLOR), (panel_x, 24))
    surface.blit(font.render(f"Mejor: {best_score}", True, (255, 215, 90)), (panel_x, 56))
    surface.blit(font.render(f"Lineas: {lines}", True, TEXT_COLOR), (panel_x, 88))
    surface.blit(font.render(f"Siguiente:", True, TEXT_COLOR), (panel_x, 138))

    for cx, cy in next_piece.cells:
        rect = pygame.Rect(panel_x + cx * 22, 176 + cy * 22, 22, 22)
        pygame.draw.rect(surface, next_piece.color, rect)
        pygame.draw.rect(surface, BG_COLOR, rect, 1)

    start_label = "START" if not started else "REINICIAR"
    draw_button(surface, btn_font, START_BTN_RECT, start_label, (35, 130, 80), active=True)

    pause_label = "REANUDAR" if paused else "PAUSE"
    can_pause = started and not game_over
    draw_button(surface, btn_font, PAUSE_BTN_RECT, pause_label, (180, 115, 25), active=can_pause)

    if not started:
        msg = font.render("Pulsa START", True, (180, 255, 255))
        surface.blit(msg, (panel_x, HEIGHT - 60))
    elif game_over:
        overlay = font.render("GAME OVER - R", True, (255, 90, 90))
        surface.blit(overlay, (panel_x - 6, HEIGHT - 60))
    elif paused:
        overlay = font.render("PAUSADO (P)", True, (255, 215, 90))
        surface.blit(overlay, (panel_x, HEIGHT - 60))

    pygame.display.flip()

async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris - Python")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 26)
    btn_font = pygame.font.Font(None, 24)

    best_score = 0

    def reset_game():
        return create_grid(), Piece(), Piece(), 0, 0, False, False, 0.0

    grid, current, next_piece, score, lines, game_over, paused, fall_timer = reset_game()
    started = False
    running = True

    def start_or_restart():
        nonlocal grid, current, next_piece, score, lines, game_over, paused, fall_timer, started
        grid, current, next_piece, score, lines, game_over, paused, fall_timer = reset_game()
        started = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        fall_speed = max(0.12, 0.65 - (lines // 10) * 0.06)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if START_BTN_RECT.collidepoint(pos):
                    start_or_restart()
                elif PAUSE_BTN_RECT.collidepoint(pos) and started and not game_over:
                    paused = not paused
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p and started and not game_over:
                    paused = not paused
                elif game_over and event.key == pygame.K_r:
                    start_or_restart()
                elif started and not paused and not game_over:
                    if event.key == pygame.K_LEFT and valid_position(grid, current.cells, current.x - 1, current.y):
                        current.x -= 1
                    elif event.key == pygame.K_RIGHT and valid_position(grid, current.cells, current.x + 1, current.y):
                        current.x += 1
                    elif event.key == pygame.K_DOWN and valid_position(grid, current.cells, current.x, current.y + 1):
                        current.y += 1
                        score += 1
                        best_score = max(best_score, score)
                    elif event.key == pygame.K_UP:
                        rot = current.rotated_cells()
                        for kick in (0, -1, 1, -2, 2):
                            if valid_position(grid, rot, current.x + kick, current.y):
                                current.cells = rot
                                current.x += kick
                                break
                    elif event.key == pygame.K_SPACE:
                        while valid_position(grid, current.cells, current.x, current.y + 1):
                            current.y += 1
                            score += 2
                        best_score = max(best_score, score)
                        fall_timer = fall_speed

        if started and not paused and not game_over:
            fall_timer += dt
            if fall_timer >= fall_speed:
                fall_timer = 0.0
                if valid_position(grid, current.cells, current.x, current.y + 1):
                    current.y += 1
                else:
                    lock_piece(grid, current)
                    grid, cleared = clear_lines(grid)
                    lines += cleared
                    score += LINE_SCORES[cleared]
                    best_score = max(best_score, score)
                    current = next_piece
                    next_piece = Piece()
                    if not valid_position(grid, current.cells, current.x, current.y):
                        game_over = True

        draw_game(screen,font, btn_font, grid, current, next_piece, score, best_score, lines, started, paused, game_over)
        await asyncio.sleep(0)
    
    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())