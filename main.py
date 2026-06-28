import pygame
import sys
from config import *
from variants import *

# RENDERER
# ════════════════════════════════════════════════════════════════════

def build_variant(idx):
    variants = [ClassicAnt, MultiColorAnt, MultipleAnts, Turmite, RelativeTurnAnt]
    return variants[idx]()

def draw_scene(screen, sim, step_count, spf, font, paused):
    # grid background
    screen.fill((255, 255, 255), (0, 0, WIN_W, ROWS * CELL))

    # cells
    for (cx, cy), v in sim.grid.items():
        col = sim.cell_color(v)
        if col:
            pygame.draw.rect(screen, col, (cx*CELL, cy*CELL, CELL, CELL))

    # ants
    ant_cols = sim.ant_color()
    if isinstance(sim, MultipleAnts):
        for i, ant in enumerate(sim.ants):
            c = ant_cols[i % len(ant_cols)]
            pygame.draw.rect(screen, c, (ant[0]*CELL, ant[1]*CELL, CELL, CELL))
    else:
        c = ant_cols[0]
        pygame.draw.rect(screen, c, (sim.x*CELL, sim.y*CELL, CELL, CELL))

    # HUD
    hud_y = ROWS * CELL
    pygame.draw.rect(screen, (241, 239, 232), (0, hud_y, WIN_W, 50))
    line1 = font.render(
        f"{sim.name}   steps: {step_count:,}   cells: {len(sim.grid):,}   "
        f"spf: {spf}   {'[PAUSED]' if paused else 'running'}",
        True, (44,44,42)
    )
    line2 = font.render(
        f"{sim.info}   |  keys: SPACE=pause  R=reset  1-5=variant  +/-=speed  Q=quit",
        True, (100,100,95)
    )
    screen.blit(line1, (8, hud_y + 6))
    screen.blit(line2, (8, hud_y + 26))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Extended Langton's Ant")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("monospace", 13)

    variant_idx = 0
    sim = build_variant(variant_idx)
    step_count = 0
    spf = 50          # steps per frame
    paused = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    sim = build_variant(variant_idx)
                    step_count = 0
                elif event.key in (pygame.K_1, pygame.K_KP1):
                    variant_idx = 0; sim = build_variant(0); step_count = 0
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    variant_idx = 1; sim = build_variant(1); step_count = 0
                elif event.key in (pygame.K_3, pygame.K_KP3):
                    variant_idx = 2; sim = build_variant(2); step_count = 0
                elif event.key in (pygame.K_4, pygame.K_KP4):
                    variant_idx = 3; sim = build_variant(3); step_count = 0
                elif event.key in (pygame.K_5, pygame.K_KP5):
                    variant_idx = 4; sim = build_variant(4); step_count = 0
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    spf = min(spf * 2, 20000)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    spf = max(spf // 2, 1)

        if not paused:
            for _ in range(spf):
                sim.step()
                step_count += 1

        draw_scene(screen, sim, step_count, spf, font, paused)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()