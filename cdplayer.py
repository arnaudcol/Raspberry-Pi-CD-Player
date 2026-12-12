#!/usr/bin/python3
import pygame, vlc, sys, os, time, discid, musicbrainzngs, io, evdev
import RPi.GPIO as GPIO
from pygame.locals import *
from PIL import Image

#Setup the remote control
GPIO.setmode(GPIO.BOARD)  # Numbers GPIOs by physical location
GPIO.setup(11, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# Setup the touchscreen
touchscreen = "wch.cn USB2IIC_CTP_CONTROL"
devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
for device in devices:
        #print(device.path, device.name, device.phys)
        if device.name==touchscreen:
                #print(device.path, device.name, device.phys)
            touch = evdev.InputDevice(device.path)

#Init pygame
pygame.init()

#Init screen
scrn = pygame.display.set_mode([1920,1080], pygame.FULLSCREEN)
pygame.mouse.set_visible(False)

#Load font settings
pygame.font.init()
defaultFont = pygame.font.SysFont(None,200)

#Check for presence of CD-ROM
#print(pygame.cdrom.get_count())
num_cddrives = pygame.cdrom.get_count()

#Init CD ROM
cddrive = pygame.cdrom.CD(0)
cddrive.init()
cdtracks = cddrive.get_numtracks()

####
#Global Variables
####
#Flag to check if the drive is empty
listplayer = "Empty"
#current track number
current_track = 1
#play/pause state
paused = False
#track list
cd_tracks = []
#volume level
current_volume=25
#path to images
picdir = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'images')

def show_text(text):
    global scrn,current_track,paused,defaultFont,cd_tracks
    #print(cd_tracks)
    titleFont = pygame.font.SysFont(None,100)
    #scrn.fill((0,0,0),Rect(160,75,1000,400))
    #scrn.fill((0,0,0),Rect(0,225,300,240))
    #scrn.fill((0,0,0), Rect(30,200,1000,200))
    pygame.draw.rect(scrn, (0,0,0), (30,200,1280,200))
    scrn.blit(titleFont.render(cd_tracks[int(current_track)-1], False, (255, 255, 255)),(50, 300))
    #if(paused):
    #    pygameSurface = pygame.image.load(os.path.join(picdir,"pause_white.png")).convert_alpha()
    #    pygameSurface = pygame.transform.scale(pygameSurface, (100,100))
    #    scrn.blit(pygameSurface, (180,100))
    #elif len(text) > 1:
    #    scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(500, 10))
    #scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(165, 95))
    #else:
    #    scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(500, 10))
    pygame.display.flip()

def load_default():
    #Default CD image
    pygameSurface = pygame.image.load(os.path.join(picdir,"cd.png")).convert_alpha()
    pygameSurface = pygame.transform.scale(pygameSurface, (600,600))
    scrn.blit(pygameSurface, (1320,200))
    #Next Image
    img = pygame.image.load(os.path.join(picdir,"next_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (180,180))
    scrn.blit(img, (1740,900))
    #Previous Image
    img = pygame.image.load(os.path.join(picdir,"previous_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (180,180))
    scrn.blit(img, (0,900))
    #Play Pause Image
    img = pygame.image.load(os.path.join(picdir,"play_pause_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (220,220))
    scrn.blit(img, (850,890))
    #Power Image
    img = pygame.image.load(os.path.join(picdir,"power_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (125,125))
    scrn.blit(img, (20,20))
    #Artist Image
    img = pygame.image.load(os.path.join(picdir,"artist_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (100,100))
    scrn.blit(img, (50,450))    
    #Album Image
    img = pygame.image.load(os.path.join(picdir,"cd_white.png")).convert_alpha()
    img = pygame.transform.scale(img, (100,100))
    scrn.blit(img, (50,650))
    pygame.display.flip()

def load_cd():
    global cd_tracks,current_track,paused
    if num_cddrives == 0:
        show_text("No CD-ROM")
        return
    musicbrainzngs.set_useragent("python-discid-example", "0.1", "yosur@mail")
    disc = discid.read()
    try:
        result = musicbrainzngs.get_releases_by_discid(disc.id,includes=["artists","recordings"])
    except musicbrainzngs.ResponseError:
        print("disc not found or bad response")
    else:
        if result.get("disc"):
            cd_tracks=[]
            paused = False
            cd_info = result["disc"]["release-list"][0]
            for x in cd_info['medium-list'][0]['track-list']:
                cd_tracks.append(x['recording']['title'])
            titleFont = pygame.font.SysFont(None,75)
            #scrn.fill((0,0,0),Rect(0,25,300,240))
            scrn.blit(titleFont.render(str(cd_info["artist-credit-phrase"]), False, (255, 255, 255)),(175, 480))
            scrn.blit(titleFont.render(str(cd_info["title"]), False, (255, 255, 255)),(175, 680))
            try:
                cover_art_b = musicbrainzngs.get_image_front(result["disc"]["release-list"][0]["id"],size=250)
            except musicbrainzngs.ResponseError:
                pygameSurface = pygame.image.load(os.path.join(picdir,"cd.png")).convert_alpha()
                pygameSurface = pygame.transform.scale(pygameSurface, (600,600))
            else:
                image = Image.open(io.BytesIO(cover_art_b))
                pygameSurface = pygame.image.fromstring(image.tobytes(), image.size, image.mode).convert()
                pygameSurface = pygame.transform.scale(pygameSurface, (600,600))
            scrn.blit(pygameSurface, (1320,200))
            pygame.display.flip()
            show_text(str(current_track))
           #time.sleep(5)
        elif result.get("cdstub"):
            print("artist:\t" % result["cdstub"]["artist"])
            print("title:\t" % result["cdstub"]["title"])

load_default()
#load_cd()

def Touch(touch):
    global scrn,current_track,paused,defaultFont,cd_tracks
    #f = open("position.txt", "a")
    # Loop over all events
    for event in touch.read_loop():
        #time.sleep(0.1)
        # Check if the event is a touch event
        if event.type == evdev.ecodes.EV_ABS:
            if(event.code == 53):
                x = event.value
            if(event.code == 54):
                y = event.value
        elif event.type == evdev.ecodes.EV_KEY:
            if(event.value == 0): #This is triggered on release

                #f.write("X:"+str(x)+" Y:"+str(y)+'\n')
                #show_text("X:"+str(x)+" Y:"+str(y))
                if x < 500 and y < 500:
                    print("quit")
                    pygame.quit()
                    quit()
                elif x < 400 and y > 3300:
                    #show_text("Previous")
                    current_track -= 1
                    if current_track <= 1:
                        current_track = 1
                    else:
                        pass
                    show_text(str(current_track))
                    listplayer.previous()
                    listplayer.get_media_player().audio_set_volume(current_volume)

                elif x > 1650 and x < 2500 and y > 3300:
                    #show_text("Play/Pause")
                    listplayer.pause()
                    if(paused):
                        paused = False
                    else:
                        paused = True

                elif x > 3500 and y > 3300:
                    #show_text("Next")
                    current_track += 1
                    if current_track > cdtracks:
                        listplayer.stop()
                        current_track = cdtracks
                    else:
                        pass
                    show_text(str(current_track))
                    listplayer.next()
                    listplayer.get_media_player().audio_set_volume(current_volume)

def next_song(event):
    global scrn,current_track,paused,defaultFont,cd_tracks
    current_track += 1
    if current_track > cdtracks:
    #    listplayer.stop()
        current_track = cdtracks
    show_text(str(current_track))

while True:
    #print(currenttrack)
    if not cddrive.get_empty():
        #print("A CD is in this drive"
        if listplayer=="Empty":
            current_track = 1
            instance = vlc.Instance()
            player = instance.media_player_new()
            player.audio_set_volume(current_volume)
            medialist = instance.media_list_new()
            listplayer = instance.media_list_player_new()

            event_manager = listplayer.event_manager() #Attempt to catch when the next song starts
            event_manager.event_attach(vlc.EventType.MediaListPlayerNextItemSet, next_song)

            listplayer.set_media_player(player)
            for i in (range(1,cdtracks)):          # the second value for range() can be set without problem also higher
                track = instance.media_new("cdda:///dev/sr0", (":cdda-track=" + str(i)))
                medialist.add_media(track)
            listplayer.set_media_list(medialist)
            listplayer.get_media_player().audio_set_volume(current_volume)
            listplayer.play()
            load_cd()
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
    Touch(touch)