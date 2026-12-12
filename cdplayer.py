#!/usr/bin/python3
import pygame, vlc, sys, os, time
from pygame.locals import *
from gpiozero import Button

#Use this to set the local environment to output to display
os.environ["SDL_FBDEV"] = "/dev/fb1"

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

#Setup buttons
button_1 = Button(16)
button_2 = Button(20)
button_3 = Button(21)
button_4 = Button(26)

#Functions for button presses
def button1():
    global current_track
    current_track -= 1
    if current_track <= 1:
        current_track = 1
        listplayer.play()
    else:
        show_text(str(current_track))
    listplayer.previous()

def button2():
    global current_track
    if current_track > cdtracks:
        listplayer.stop()
        current_track = 0
    else:
        current_track += 1
        show_text(str(current_track))
    listplayer.next()

def button3():
    listplayer.pause()
    show_text("||")

def button4():
    pygame.quit()
    sys.exit()

while True:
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

    button_1.when_pressed = button1
    button_2.when_pressed = button2
    button_3.when_pressed = button3
    button_4.when_pressed = button4