#!/usr/bin/python3

##
# Prerequisites:
# A Touchscreen properly installed on your system:
# - a device to output to it, e.g. /dev/fb1
# - a device to get input from it, e.g. /dev/input/touchscreen
##

import pygame, vlc, threading, sys, os, time
from pygame.locals import *
import RPi.GPIO as GPIO

#Setup Buttons
GPIO.setmode(GPIO.BCM)
button_1 = 16
button_2 = 20
button_3 = 21
button_4 = 26
GPIO.setup(button_1, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_2, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_3, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(button_4, GPIO.IN, pull_up_down=GPIO.PUD_UP)


# Very important: the exact pixel size of the TFT screen must be known so we can build graphics at this exact format
surfaceSize = (320, 240)

# Note that we don't instantiate any display!
pygame.init()
num_drives = pygame.cdrom.get_count()
if num_drives == 0:
    raise ValueError("Computer does not have a CD-drive")

drive = pygame.cdrom.CD(0)
drive.init()

tracks = drive.get_numtracks()

#Flag to check if the drive is empty
listplayer = "Empty"
current_track = 1
stop_threads = True
print("Ready")

# The pygame surface we are going to draw onto. 
# /!\ It must be the exact same size of the target display /!\
lcd = pygame.Surface(surfaceSize)

# This is the important bit
def refresh():
    # We open the TFT screen's framebuffer as a binary file. Note that we will write bytes into it, hence the "wb" operator
    f = open("/dev/fb1","wb")
    # According to the TFT screen specs, it supports only 16bits pixels depth
    # Pygame surfaces use 24bits pixels depth by default, but the surface itself provides a very handy method to convert it.
    # once converted, we write the full byte buffer of the pygame surface into the TFT screen framebuffer like we would in a plain file:
    f.write(lcd.convert(16,0).get_buffer())
    # We can then close our access to the framebuffer
    f.close()
    time.sleep(0.1)

# Now we've got a function that can get the bytes from a pygame surface to the TFT framebuffer, 
# we can use the usual pygame primitives to draw on our surface before calling the refresh function.

# Here we just blink the screen background in a few colors with the "Hello World!" text
pygame.font.init()
defaultFont = pygame.font.SysFont(None,200)
lcd.fill((0,0,0))
lcd.blit(defaultFont.render(str(current_track), False, (255, 255, 255)),(120, 50))
refresh()

status = True
while (status):
    #print(currenttrack)
    if not drive.get_empty():
        #print("A CD is in this drive"
        if listplayer=="Empty":
            current_track = 1
            instance = vlc.Instance()
            player = instance.media_player_new()
            medialist = instance.media_list_new()
            listplayer = instance.media_list_player_new()
            listplayer.set_media_player(player)
            for i in (range(1,tracks)):          # the second value for range() can be set without problem also higher
                track = instance.media_new("cdda:///dev/sr0", (":cdda-track=" + str(i)))
                medialist.add_media(track)
            listplayer.set_media_list(medialist)
            listplayer.play()
        else:
            pass
            #print("CD is playing")
    else:
        #print("No CD is in this drive")
        if listplayer != "Empty":
            listplayer.stop()
            listplayer="Empty"
        else:
            pass
    press_1 = GPIO.input(button_1)
    if press_1 == False:
        if current_track > tracks:
            listplayer.stop()
            current_track = 0
        else:
            current_track += 1
            if current_track >= 10:
                lcd.fill((0,0,0))
                lcd.blit(defaultFont.render(str(current_track), False, (255, 255, 255)),(90, 50))
                refresh()

            else:
                lcd.fill((0,0,0))
                lcd.blit(defaultFont.render(str(current_track), False, (255, 255, 255)),(120, 50))
                refresh()
        listplayer.next()
        time.sleep(0.5)
        #pygame.quit()
        #sys.exit()
    press_2 = GPIO.input(button_2)
    if press_2 == False:
        current_track -= 1
        if current_track <= 1:
            current_track = 1
            listplayer.play()
        elif current_track >= 10:
            lcd.fill((0,0,0))
            lcd.blit(defaultFont.render(str(current_track), False, (255, 255, 255)),(90, 50))
            refresh()
        else:
            lcd.fill((0,0,0))
            lcd.blit(defaultFont.render(str(current_track), False, (255, 255, 255)),(120, 50))
            refresh()
        listplayer.previous()
        time.sleep(0.5)
    press_3 = GPIO.input(button_3)
    if press_3 == False:
        listplayer.pause()
        lcd.fill((0,0,0))
        lcd.blit(defaultFont.render("Pause", False, (255, 255, 255)),(120, 50))
        refresh()
        time.sleep(0.5)
    press_4 = GPIO.input(button_4)
    if press_4 == False:
        print('Button 4 pressed')
        time.sleep(0.5)
        status = False
        pygame.quit()
        sys.exit()