import pygame

# 1. Inicializa os módulos do Pygame


def aaa():
    pygame.init()

    # 2. Cria a janela (largura, altura) e define o título
    ecra = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("O meu jogo")

    relogio = pygame.time.Clock()
    a_correr = True

    # 3. Ciclo principal do jogo (game loop)
    while a_correr:
        turn = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                a_correr = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    a_correr = False

                elif event.key == pygame.K_1:
                    print("pause/continue")

                elif event.key == pygame.K_LEFT:
                    turn -= 1 if turn - 1 > 0 else 0
                    print(turn)

                elif event.key == pygame.K_RIGHT:
                    turn += 1 if turn + 1 > 10 else 10
                    print(turn)
         
        ecra.fill((30, 30, 30))
        pygame.display.flip()
        relogio.tick(60)

    # 4. Encerra os módulos e fecha o programa
    pygame.quit()


aaa()
