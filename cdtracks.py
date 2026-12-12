import discid
import musicbrainzngs

musicbrainzngs.set_useragent("python-discid-example", "0.1", "yosur@mail")
disc = discid.read()
release  = musicbrainzngs.get_releases_by_discid(disc.id,includes=["artists","recordings"])
release.get('disc')
this_release=release['disc']['release-list'][0]
title = this_release['title']
artist = this_release['artist-credit'][0]['artist']['name']

this_release['medium-list'][0]['track-list']

cd_tracks = []
for x in this_release['medium-list'][0]['track-list']:
    cd_tracks.append(x['recording']['title'])

print(cd_tracks)
print(cd_tracks[0])