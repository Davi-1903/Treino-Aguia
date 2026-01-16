from Lib.classes import *


class Game:
    def __init__(self):
        pygame.init()
        self.screen_config()
        self.loop()
    
    def screen_config(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Boss Training')
        self.clock = pygame.time.Clock()

    def loop(self):
        training = Training(self.screen, 8, 200)
        while training.distance_record is None or training.distance_record > 100:
            self.screen.fill('black')
            self.clock.tick(FPS)
            self.events()
            training.run()
            pygame.display.flip()
        
    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()


if __name__ == "__main__":
    Game()
