###########################################
# Simon Says Game with GUI
# BME 210
# Andres Romero 2026
###########################################

import random
import time
import RPi.GPIO as GPIO
import pygame
import sys

###########################################
# CONSTANTS
###########################################

# Button Pins (BCM)
RED_BUTTON = 23
GREEN_BUTTON = 19
YELLOW_BUTTON = 20
BLUE_BUTTON = 22

# LED Pins (BCM)
RED_LED = 24
GREEN_LED = 17
YELLOW_LED = 16
BLUE_LED = 22

PUSHED = True
NOT_PUSHED = False
ON = GPIO.HIGH
OFF = GPIO.LOW

DEBOUNCE_TIME = 0.05     # 50 ms manual debounce
POLL_DELAY = 0.001       # prevents 100% CPU usage

###########################################
# GLOBAL VARIABLES
###########################################

sequence = []
score = 0

###########################################
# BUTTON MAPPING (SCALABLE DESIGN)
###########################################

buttons = {
    RED_BUTTON: 0,
    GREEN_BUTTON: 1,
    YELLOW_BUTTON: 2,
    BLUE_BUTTON: 3
}

leds = {
    0: RED_LED,
    1: GREEN_LED,
    2: YELLOW_LED,
    3: BLUE_LED
}

###########################################
# PYGAME SETUP
###########################################

pygame.init()
screen = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Simon Says")

title_font = pygame.font.SysFont("Arial", 45)
text_font = pygame.font.SysFont("Arial", 30)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

###########################################
# GUI FUNCTION
###########################################

def draw_screen(message, score):
    screen.fill(WHITE)

    title = title_font.render("SIMON SAYS", True, BLACK)
    screen.blit(title, (170, 40))

    score_text = text_font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (250, 140))

    message_text = text_font.render(message, True, BLACK)
    screen.blit(message_text, (200, 250))

    pygame.display.update()

###########################################
# GPIO INITIALIZATION
###########################################

def startup():
    GPIO.setmode(GPIO.BCM)

    # Setup LEDs
    for led in leds.values():
        GPIO.setup(led, GPIO.OUT)
        GPIO.output(led, OFF)

    # Setup Buttons
    for button in buttons.keys():
        GPIO.setup(button, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    random.seed()

###########################################
# MANUAL DEBOUNCE BUTTON READER
###########################################

def wait_for_button_press():
    """
    Waits for any button press using manual software debounce.
    Returns button index (0–3).
    """

    while True:

        for button_pin, button_value in buttons.items():

            if GPIO.input(button_pin) == PUSHED:

                # Debounce delay
                time.sleep(DEBOUNCE_TIME)

                # Confirm still pressed
                if GPIO.input(button_pin) == PUSHED:

                    # Wait for release
                    while GPIO.input(button_pin) == PUSHED:
                        time.sleep(POLL_DELAY)

                    return button_value

        time.sleep(POLL_DELAY)

###########################################
# GAME FUNCTIONS
###########################################

def append_sequence():
    sequence.append(random.randrange(0, 4))

def display_sequence():
    draw_screen("Watch the sequence!", score)
    time.sleep(1)

    for element in sequence:

        GPIO.output(leds[element], ON)
        time.sleep(0.6)
        GPIO.output(leds[element], OFF)
        time.sleep(0.3)

def user_input():
    global score

    draw_screen("Your Turn!", score)

    for expected in sequence:

        pressed = wait_for_button_press()

        if pressed != expected:
            return False

    score += 1
    return True

###########################################
# MAIN GAME LOOP
###########################################

def main():
    global sequence, score

    startup()

    running = True

    while running:

        sequence = []
        score = 0

        draw_screen("Press Any Button to Start", score)

        # Wait for initial press
        wait_for_button_press()

        game_over = False

        while not game_over:

            append_sequence()
            display_sequence()

            if not user_input():
                draw_screen("GAME OVER!", score)
                time.sleep(2)
                game_over = True

        # Allow closing window
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

    GPIO.cleanup()
    pygame.quit()
    sys.exit()

###########################################

if __name__ == "__main__":
    main()
