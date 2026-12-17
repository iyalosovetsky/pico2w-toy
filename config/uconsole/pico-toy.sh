#!/bin/sh
# The toy box full screen on a desktop (the uConsole: labwc, 1280x720): the menu as wide as the screen,
# the apps a 720x720 square in the middle (the aquarium wide too). Started by pico-toy.desktop.
cd "$(dirname "$0")/../../app" || exit 1
export LCD_DISPLAY=full LCD_SIZE=1280x720 LCD_APP_SIZE=720x720
exec /usr/bin/python3 menu.py
