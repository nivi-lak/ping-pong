import pygame
from .paddle import Paddle
from .ball import Ball

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.sound_paddle = pygame.mixer.Sound("assets/paddle_hit.wav")
        self.sound_wall = pygame.mixer.Sound("assets/wall_bounce.wav")
        self.sound_score = pygame.mixer.Sound("assets/score.wav")

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(
            width // 2,
            height // 2,
            7,
            7,
            width,
            height,
            sounds={
                "paddle": self.sound_paddle,
                "wall": self.sound_wall,
                "score": self.sound_score
            }
        )

        self.player_score = 0
        self.ai_score = 0
        self.winning_score = 5
        self.game_over = False
        self.font = pygame.font.SysFont("Arial", 50)
        self.option_font = pygame.font.SysFont("Arial", 30)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return

        self.ball.move()
        self.ball.check_collision(self.player, self.ai)

        # Score check
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.ball.reset()

        # AI paddle follows ball
        self.ai.auto_track(self.ball, self.height)

        # Check for game over
        if self.player_score >= self.winning_score or self.ai_score >= self.winning_score:
            self.game_over = True

    def render(self, screen):
        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw score
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))

    def show_game_over(self, screen):
        screen.fill((0, 0, 0))

        # Winner text
        if self.player_score >= self.winning_score:
            winner_text = self.font.render("Player Wins!", True, (0, 255, 0))
        elif self.ai_score >= self.winning_score:
            winner_text = self.font.render("AI Wins!", True, (255, 0, 0))
        else:
            return  # No winner yet

        winner_rect = winner_text.get_rect(center=(self.width // 2, self.height // 2 - 60))
        screen.blit(winner_text, winner_rect)

        # Final Score text
        score_text = self.font.render(f"{self.player_score} : {self.ai_score}", True, (255, 255, 0))
        score_rect = score_text.get_rect(center=(self.width // 2, self.height // 2))
        screen.blit(score_text, score_rect)

        # Replay options
        options_text = self.option_font.render(
            "Press 3 / 5 / 7 for Best-of-N, or ESC to Exit", True, (255, 255, 255)
        )
        options_rect = options_text.get_rect(center=(self.width // 2, self.height // 2 + 60))
        screen.blit(options_text, options_rect)


    def reset_game(self, winning_score=None):
        """Reset scores, ball, and optionally update winning score."""
        self.player_score = 0
        self.ai_score = 0
        self.ball.reset()
        if winning_score:
            self.winning_score = winning_score
        self.game_over = False

