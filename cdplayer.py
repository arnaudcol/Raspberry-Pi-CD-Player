#!/usr/bin/python3
import pygame, vlc, sys, os, time, discid, musicbrainzngs, io, evdev, pycdio, cdio, threading
import RPi.GPIO as GPIO
from pygame.locals import *
from PIL import Image

musicbrainzngs.set_useragent("python-discid-example", "0.1", "yosur@mail")

#os.putenv('SDL_FBDEV', '/dev/fb0') 
os.environ['SDL_VIDEODRIVER'] = 'fbcon'
os.environ["SDL_FBDEV"] = "/dev/fb0"

#Setup the remote control
GPIO.setmode(GPIO.BOARD)  # Numbers GPIOs by physical location
GPIO.setup(11, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

def binary_aquire(pin, duration):
    # aquires data as quickly as possible
    t0 = time.time()
    results = []
    while (time.time() - t0) < duration:
        results.append(GPIO.input(pin))
    return results

def on_ir_receive(pinNo, bouncetime=150):
    # when edge detect is called (which requires less CPU than constant
    # data acquisition), we acquire data as quickly as possible
    data = binary_aquire(pinNo, bouncetime/1000.0)
    if len(data) < bouncetime:
        return
    rate = len(data) / (bouncetime / 1000.0)
    pulses = []
    i_break = 0
    # detect run lengths using the acquisition rate to turn the times in to microseconds
    for i in range(1, len(data)):
        if (data[i] != data[i-1]) or (i == len(data)-1):
            pulses.append((data[i-1], int((i-i_break)/rate*1e6)))
            i_break = i
    # decode ( < 1 ms "1" pulse is a 1, > 1 ms "1" pulse is a 1, longer than 2 ms pulse is something else)
    # does not decode channel, which may be a piece of the information after the long 1 pulse in the middle
    outbin = ""
    for val, us in pulses:
        if val != 1:
            continue
        if outbin and us > 2000:
            break
        elif us < 1000:
            outbin += "0"
        elif 1000 < us < 2000:
            outbin += "1"
    try:
        return int(outbin, 2)
    except ValueError:
        # probably an empty code
        return None

def destroy():
    GPIO.cleanup()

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

cd_rom = cdio.Device(driver_id=pycdio.DRIVER_UNKNOWN)

#path to images
picdir = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'images')

####
#Global Variables
####
cd_state = "empty"      #Flag to check if the drive is empty
current_track = 1       #Current track number
total_tracks = 0        #Total number of tracks
#vlc_player = "Empty"    #Variable for the VLC cli library
current_volume = 25     #Volume level
cd_track_list = []          #Track list

def disc_loaded():
    global cd_rom
    try:
        disc_mode = cd_rom.get_disc_mode()
        if len(disc_mode) > 0:
            return True
        else:
            return False
    except:
        return False

def show_text(text):
    titleFont = pygame.font.SysFont(None,100)
    pygame.draw.rect(scrn, (0,0,0), (30,200,1280,200))
    if(isinstance(text,(int,float))):
        scrn.blit(titleFont.render(str(current_track) + "/" + str(total_tracks) + " " + cd_track_list[int(current_track)-1], False, (255, 255, 255)),(50, 300))
    else:
        scrn.blit(titleFont.render(text, False, (255, 255, 255)),(50, 300))
    pygame.display.flip()

def change_volume():
    titleFont = pygame.font.SysFont(None,125)
    pygame.draw.rect(scrn, (0,0,0), (1450,0,250,125))
    scrn.blit(titleFont.render(str(current_volume) + "%", False, (255, 255, 255)),(1500, 20))
    pygame.display.flip()
    if(vlc_player != "Empty"):
        vlc_player.audio_set_volume(current_volume)

def load_interface():
    scrn.fill((0,0,0))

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

    #Volume Up
    img = pygame.image.load(os.path.join(picdir,"audio-add-xxl.png")).convert_alpha()
    img = pygame.transform.scale(img, (125,125))
    scrn.blit(img, (1740,0))

    #Volume Down
    img = pygame.image.load(os.path.join(picdir,"audio-remove-xxl.png")).convert_alpha()
    img = pygame.transform.scale(img, (125,125))
    scrn.blit(img, (1300,0))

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
    global cd_track_list, current_track, total_tracks, vlc_player
    cd_track_list = []
    disc = discid.read()
    current_track = disc.first_track_num
    total_tracks = disc.last_track_num
    try:
        result = musicbrainzngs.get_releases_by_discid(disc.id,includes=["artists","recordings"])
    except musicbrainzngs.ResponseError:
        show_text("Disc not found or bad response")
    else:
        if result.get("disc"):
            cd_info = result["disc"]["release-list"][0]
            for x in cd_info['medium-list'][0]['track-list']:
                cd_track_list.append(x['recording']['title'])
            titleFont = pygame.font.SysFont(None,75)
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
            show_text(current_track)
            change_volume()
        elif result.get("cdstub"):
            print("artist:\t" % result["cdstub"]["artist"])
            print("title:\t" % result["cdstub"]["title"])
        cd_state == "playing"
        play_track("nope",current_track,current_volume)



def play_track(event, track, volume):
    global vlc_player
    print(track)
    #if(vlc_player != "Empty"):
   #     vlc_player.stop()
   # else:
   #     pass
    media = instance.media_new("cdda:///dev/sr0", (":cdda-track=" + str(track)))
    vlc_player.set_media(media)
    vlc_player.audio_set_volume(volume)
    vlc_player.play()

    
    
    
    #vlc_player = vlc.MediaPlayer("cdda:///dev/sr0", (":cdda-track=" + str(track))) # Replace /dev/sr0 with your CD drive path
    #event_manager = vlc_player.event_manager()
    #event_manager.event_attach(vlc.EventType.MediaPlayerEndReached, play_track, track+1, current_volume)

    #vlc_player.audio_set_volume(volume)
    #vlc_player.play()

# Create a VLC instance and MediaPlayer
instance = vlc.Instance()
vlc_player = instance.media_player_new()
event_manager = vlc_player.event_manager()
event_manager.event_attach(vlc.EventType.MediaPlayerEndReached, play_track, current_track+1, current_volume)

def check_cd():
    global cd_state
    while True:
        if disc_loaded():
            if cd_state == "empty":
                load_cd()
                cd_state = "playing"
            else:
                pass
        else:
            load_interface()
            show_text("Insert Disc")
            cd_state = "empty"
        time.sleep(0.5)

def touch_control():
    global current_track, vlc_player, current_volume
    #f = open("position.txt", "a")
    for event in touch.read_loop():                 # Loop over all events
        if event.type == evdev.ecodes.EV_ABS:       # Check if the event is a touch event
            if(event.code == 53):
                x = event.value
            if(event.code == 54):
                y = event.value
        elif event.type == evdev.ecodes.EV_KEY:
            if(event.value == 0):                   #This is triggered on release
                #f.write("X:"+str(x)+" Y:"+str(y)+'\n')
                if x < 500 and y < 500:
                    pygame.quit()
                    quit()
                elif x < 400 and y > 3300:                  #Previous Track
                    current_track -= 1
                    if current_track <= 1:
                        current_track = 1
                    else:
                        pass
                    show_text(current_track)
                    play_track("nope",current_track,current_volume)

                elif x > 1650 and x < 2500 and y > 3300:    #Play/Paude
                    vlc_player.pause()

                elif x > 3500 and y > 3300:                 #Next Track
                    current_track += 1
                    if current_track > total_tracks:
                        current_track = total_tracks
                    else:
                        pass
                    show_text(current_track)
                    play_track("nope",current_track,current_volume)
                
                elif x > 3500 and y < 500:                  #Volume Up
                    current_volume += 5
                    change_volume()

                elif x > 2750 and x < 3000 and y < 500:     #Volume Down
                    current_volume -= 5
                    change_volume()

def remote_control():
    global current_track, vlc_player, current_volume
    while True:
        GPIO.wait_for_edge(11, GPIO.FALLING)
        code = on_ir_receive(11)
        if code == 16726470:                        #Power
            pygame.quit()
            quit()

        elif code == 16733100:                      #Arrow Up
            pass

        elif code == 16731060:                      #Arrow Down
            pass

        elif code == 16750950:                      #Arrow Left
            current_track -= 1
            if current_track <= 1:
                current_track = 1
            else:
                pass
            show_text(current_track)
            play_track(current_track,current_volume)

        elif code == 16745340:                      #Arrow Right
            current_track += 1
            if current_track > total_tracks:
                current_track = total_tracks
            else:
                pass
            show_text(current_track)
            play_track(current_track,current_volume)

        elif code == 16741260:                      #Select
            vlc_player.pause()

        elif code == 16759110:                      #Menu
            pass

        elif code == 16765740:                      #Home
            pass

        elif code == 16714230:                      #Return
            pass

        elif code == 16712190:                      #Volume Up
            current_volume += 5
            change_volume()

        elif code == 16744830:                      #Volume Down
            current_volume -= 5
            change_volume()

if __name__ =="__main__":
    load_interface()

    cd_load = threading.Thread(target = check_cd)
    remote_load = threading.Thread(target = remote_control)
    touch_load = threading.Thread(target = touch_control)
    
    cd_load.start()
    remote_load.start()
    touch_load.start()