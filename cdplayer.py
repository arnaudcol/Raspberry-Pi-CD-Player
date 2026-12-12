#!/usr/bin/python3
import pygame, vlc, sys, os, time, discid, musicbrainzngs, io
from pygame.locals import *
from evdev import *
from gpiozero import Button
from PIL import Image

#Use this to set the local environment to output to display
#os.environ["SDL_FBDEV"] = "/dev/fb1"

os.putenv('SDL_VIDEODRIVER', 'fbcon')
os.putenv('SDL_FBDEV', '/dev/fb1')
os.putenv('SDL_MOUSEDRV', 'TSLIB')
os.putenv('SDL_MOUSEDEV', '/dev/input/touchscreen')


#Setup screen
X = 320 #Screen width
Y = 240 #Screen height

#Init pygame
pygame.init()
pygame.mouse.set_visible(False)

#Init screen
scrn = pygame.display.set_mode((X, Y))

#Load font settings
pygame.font.init()
defaultFont = pygame.font.SysFont(None,200)

#Check for presence of CD-ROM
num_cddrives = pygame.cdrom.get_count()

#Init CD ROM
cddrive = pygame.cdrom.CD(0)
cddrive.init()
cdtracks = cddrive.get_numtracks()

#Setup buttons
button_1 = Button(16)
button_2 = Button(20)
button_3 = Button(21)
button_4 = Button(26)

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
#path to images
picdir = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'images')

def show_text(text):
    global scrn,current_track,paused,defaultFont,cd_tracks
    #print(cd_tracks)
    titleFont = pygame.font.SysFont(None,30)
    scrn.fill((0,0,0),Rect(160,75,300,240))
    scrn.fill((0,0,0),Rect(0,225,300,240))
    scrn.blit(titleFont.render(cd_tracks[int(current_track)-1], False, (255, 255, 255)),(10, 225))
    if(paused):
        pygameSurface = pygame.image.load(os.path.join(picdir,"pause_white.png")).convert_alpha()
        pygameSurface = pygame.transform.scale(pygameSurface, (100,100))
        scrn.blit(pygameSurface, (180,100))
    elif len(text) > 1:
        scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(165, 95))
    else:
        scrn.blit(defaultFont.render(text, False, (255, 255, 255)),(195, 95))
    pygame.display.flip()

def load_navigation():
    navigation_icons = ["previous_white.png","next_white.png","play_pause_white.png","power_white.png"]
    icon_positions = [50,117,180,250]
    scrn.fill((0,0,0),Rect(0,0,300,25))
    for i in range(len(navigation_icons)):
        img = pygame.image.load(os.path.join(picdir,navigation_icons[i])).convert_alpha()
        img = pygame.transform.scale(img, (25,25))
        scrn.blit(img, (icon_positions[i],0))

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
            titleFont = pygame.font.SysFont(None,30)
            scrn.fill((0,0,0),Rect(0,25,300,240))
            scrn.blit(titleFont.render("Title:  "+str(cd_info["title"]), False, (255, 255, 255)),(10, 35))
            scrn.blit(titleFont.render("Artist:  "+str(cd_info["artist-credit-phrase"]), False, (255, 255, 255)),(10, 55))
            try:
                cover_art_b = musicbrainzngs.get_image_front(result["disc"]["release-list"][0]["id"],size=250)
            except musicbrainzngs.ResponseError:
                pygameSurface = pygame.image.load(os.path.join(picdir,"cd.png")).convert_alpha()
                pygameSurface = pygame.transform.scale(pygameSurface, (150,150))
            else:
                image = Image.open(io.BytesIO(cover_art_b))
                pygameSurface = pygame.image.fromstring(image.tobytes(), image.size, image.mode).convert()
                pygameSurface = pygame.transform.scale(pygameSurface, (150,150))
            scrn.blit(pygameSurface, (10,75))
            pygame.display.flip()
            show_text(str(current_track))
           #time.sleep(5)
        elif result.get("cdstub"):
            print("artist:\t" % result["cdstub"]["artist"])
            print("title:\t" % result["cdstub"]["title"])
        
load_navigation()
#load_cd()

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
    global paused
    listplayer.pause()
    if(paused):
        paused = False
    else:
        paused = True
    show_text(str(current_track))

def button4():
    pygame.quit()
    sys.exit()

devices = [InputDevice(path) for path in list_devices()]
# Define IR input
irin = None
for device in devices:
    #print(device.path, device.name, device.phys)
    if(device.name=="gpio_ir_recv"):
        irin = device

if(irin == None):
    print("Unable to find IR input device, exiting")
    exit(1)

print("IR input device found at", irin.path)

# Read events and return string
def readInputEvent(device):
    for event in device.read_loop():
        #print(event)
        #print(event.code)
        #print(event.type)
        #print(event.value)
        if event.code == 4 and event.type == 4 and event.value == 156:
            print("Power")
            button4()
        if event.code == 4 and event.type == 4 and event.value == 202:
            print("Up")
        if event.code == 4 and event.type == 4 and event.value == 193:
            print("Right")
            button2()
        if event.code == 4 and event.type == 4 and event.value == 210:
            print("Down")
        if event.code == 4 and event.type == 4 and event.value == 153:
            print("Left")
            button1()
        if event.code == 4 and event.type == 4 and event.value == 206:
            print("Select")
            button3()
        if event.code == 4 and event.type == 4 and event.value == 157:
            print("Menu")
        if event.code == 4 and event.type == 4 and event.value == 203:
            print("Home")
        if event.code == 4 and event.type == 4 and event.value == 144:
            print("Back")
        if event.code == 4 and event.type == 4 and event.value == 128:
            print("Volume Up")
        if event.code == 4 and event.type == 4 and event.value == 129:
            print("Volume Down")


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
    button_1.when_pressed = button1
    button_2.when_pressed = button2
    button_3.when_pressed = button3
    button_4.when_pressed = button4
    readInputEvent(irin)