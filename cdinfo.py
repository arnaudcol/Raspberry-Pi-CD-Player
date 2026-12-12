import discid
import musicbrainzngs
#!/usr/bin/python3
import pygame, vlc, sys, os, time
from pygame.locals import *
from gpiozero import Button
from PIL import Image
import io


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

#Load font settings
pygame.font.init()
defaultFont = pygame.font.SysFont(None,30)

musicbrainzngs.set_useragent("python-discid-example", "0.1", "yosur@mail")
disc = discid.read()
try:
    result = musicbrainzngs.get_releases_by_discid(disc.id,
                                                   includes=["artists","labels"])
except musicbrainzngs.ResponseError:
    print("disc not found or bad response")
else:
    if result.get("disc"):
        scrn.fill((0,0,0))
        scrn.blit(defaultFont.render("Title:  "+str(result["disc"]["release-list"][0]["title"]), False, (255, 255, 255)),(10, 10))
        scrn.blit(defaultFont.render("Artist:  "+str(result["disc"]["release-list"][0]["artist-credit-phrase"]), False, (255, 255, 255)),(10, 30))
        cover_art_b = musicbrainzngs.get_image_front(result["disc"]["release-list"][0]["id"],size=250)
        image = Image.open(io.BytesIO(cover_art_b))
        pygameSurface = pygame.image.fromstring(image.tobytes(), image.size, image.mode).convert()
        pygameSurface = pygame.transform.scale(pygameSurface, (150,150))
        scrn.blit(pygameSurface, (10,50))
        pygame.display.flip()
        time.sleep(5)
    elif result.get("cdstub"):
        print("artist:\t" % result["cdstub"]["artist"])
        print("title:\t" % result["cdstub"]["title"])