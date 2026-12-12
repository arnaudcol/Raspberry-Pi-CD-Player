#!/usr/bin/python3
import pygame, vlc, sys, os, time
from pygame.locals import *
import RPi.GPIO as GPIO

#Use this to set the local environment to output to display
os.environ["SDL_FBDEV"] = "/dev/fb1"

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

#Init pygame
pygame.init()
pygame.mouse.set_visible(False)

#Setup screen
X = 320 #Screen width
Y = 240 #Screen height
DEFAULT_IMAGE_SIZE = (X, Y) #default size of images
scrn = pygame.display.set_mode((X, Y))

def show_text(text):
    global scrn
    scrn.fill((0,0,0))
    if len(text) > 1:
        scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(90, 50))
    else:
        scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(120, 50))
    pygame.display.flip()

#Load font settings
pygame.font.init()
defaultFont = pygame.font.SysFont(None,200)

#Check for CD-ROM
num_cddrives = pygame.cdrom.get_count()
if num_cddrives == 0:
    show_text("No CD-ROM")

#Load pygame CD information
cddrive = pygame.cdrom.CD(0)
cddrive.init()
cdtracks = cddrive.get_numtracks()

#Flag to check if the drive is empty
listplayer = "Empty"
current_track = 1
print("Ready")

#Load Default screen
show_text(str(current_track))

while (1):
    #print(currenttrack)
    if not cddrive.get_empty():
        #print("A CD is in this drive"
        if listplayer=="Empty":
            current_track = 1
            instance = vlc.Instance()
            player = instance.media_player_new()
            medialist = instance.media_list_new()
            listplayer = instance.media_list_player_new()
            listplayer.set_media_player(player)
            for i in (range(1,cdtracks)):          # the second value for range() can be set without problem also higher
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
        if current_track > cdtracks:
            listplayer.stop()
            current_track = 0
        else:
            current_track += 1
            show_text(str(current_track))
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
        else:
            show_text(str(current_track))
        listplayer.previous()
        time.sleep(0.5)
    press_3 = GPIO.input(button_3)
    if press_3 == False:
        listplayer.pause()
        show_text("||")
        time.sleep(0.5)
    press_4 = GPIO.input(button_4)
    if press_4 == False:
        print('Button 4 pressed')
        time.sleep(0.5)
        pygame.quit()
        sys.exit()