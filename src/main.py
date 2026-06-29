"""
main.py
RPG Battle Simulator - Roguelike Run Orchestration.
Entry point utama yang mendelegasikan loop permainan ke RunController.
"""

import sys
import pygame
from controllers.run_controller import RunController

SCREEN_WIDTH, SCREEN_HEIGHT = 1024, 576


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("RPG Battle Simulator - Roguelike Run")

    controller = RunController(screen)
    controller.run()

    sys.exit()


if __name__ == "__main__":
    main()