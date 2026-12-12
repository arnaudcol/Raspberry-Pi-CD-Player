import RPi.GPIO as GPIO
import time, os

picdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'Touch/images')
print(picdir)

GPIO.setmode(GPIO.BCM)

button_1 = 16
button_2 = 20
button_3 = 21
button_4 = 26

GPIO.setup(button_1, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_2, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_3, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_4, GPIO.IN, pull_up_down=GPIO.PUD_UP)

while True:
    press_1 = GPIO.input(button_1)
    if press_1 == False:
        print('Button 1 pressed')
        time.sleep(0.5)
    press_2 = GPIO.input(button_2)
    if press_2 == False:
        print('Button 2 pressed')
        time.sleep(0.5)
    press_3 = GPIO.input(button_3)
    if press_3 == False:
        print('Button 3 pressed')
        time.sleep(0.5)
    press_4 = GPIO.input(button_4)
    if press_4 == False:
        print('Button 4 pressed')
        time.sleep(0.5)
