import os
import sys
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import yt_dlp
import requests
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC, TALB, TPE1, TIT2

def get_playlist_tracks(playlist_url):
    """Katjbed ga3 l'ma3loumat dyal l'aghani men lien dyal playlist Spotify."""
    load_dotenv()
    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")

    if not client_id or not client_secret:
        print("Ghalat: Ma l9inach les clés dyal Spotify API.")
        print("3afak sawb fichier '.env' w dir fih SPOTIPY_CLIENT_ID w SPOTIPY_CLIENT_SECRET dyalk.")
        sys.exit(1)

    try:
        auth_manager = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
        sp = spotipy.Spotify(auth_manager=auth_manager)
        print(" Tconnectina m3a Spotify.")
        print(" Kanjbdo l'aghani men l'playlist...")

        results = sp.playlist_tracks(playlist_url)
        tracks = results['items']
        while results['next']:
            results = sp.next(results)
            tracks.extend(results['items'])

        track_list = []
        for item in tracks:
            if item['track']:
                track = item['track']
                track_list.append({
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'art_url': track['album']['images'][0]['url'] if track['album']['images'] else None
                })
        print(f" L9ina {len(track_list)} dyal l'aghani f l'playlist.")
        return track_list
    except Exception as e:
        print(f" Ghalat melli bghina njbdo l'playlist. Wach l'lien s7i7 w l'playlist 3amma (public)? Tafassil: {e}")
        return None

def download_track(track_info, download_path):
    """Kat9elleb 3la oghniya w katelecharjiha men YouTube b'sta3mal yt-dlp."""
    search_query = f"{track_info['artist']} {track_info['name']} audio"
    filename = f"{track_info['artist']} - {track_info['name']}"
    filepath = os.path.join(download_path, filename)
    filepath = "".join(c for c in filepath if c.isalnum() or c in (' ', '.', '_', '-', os.path.sep)).rstrip()

    if os.path.exists(filepath):
        print(f"    Had l'fichier kayn déja, ghantfawtoh: {filename}")
        return

    try:
        print(f"  Kaytelecharja: {filename}")
        video_url_to_download = f"ytsearch1:{search_query}"

        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': filepath,
            'quiet': True,
            'noplaylist': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url_to_download])
        
        add_metadata(filepath, track_info)

    except Exception as e:
        print(f"Ma9dernach ntelecharjiw {track_info['name']}. Sabab: {e}")

def add_metadata(filepath, track_info):
    """Katzid les tags dyal ID3 (metadata) l fichier MP3 li telecharja."""
    try:
        audio = MP3(filepath, ID3=ID3)
        if track_info['art_url']:
            image_data = requests.get(track_info['art_url']).content
            audio.tags.add(
                APIC(encoding=3, mime='image/jpeg', type=3, desc='Cover', data=image_data)
            )
        audio.tags.add(TIT2(encoding=3, text=track_info['name']))
        audio.tags.add(TPE1(encoding=3, text=track_info['artist']))
        audio.tags.add(TALB(encoding=3, text=track_info['album']))
        audio.save()
    except Exception as e:
        print(f"  !! Ma9dernach nzido l'metadata l {os.path.basename(filepath)}. Sabab: {e}")

def main():
    """L'fonction l'ra2issia bach tkhddem l'program."""
    playlist_url = input("🔗 Dkhel l'lien dyal l'playlist Spotify: ")
    tracks = get_playlist_tracks(playlist_url)

    if tracks:
        download_folder = "Downloaded_Songs"
        os.makedirs(download_folder, exist_ok=True)
        print(f"\nSongs will be saved in the '{download_folder}' folder.")
        
        for i, track in enumerate(tracks):
            print(f"\n[{i+1}/{len(tracks)}] Kan7edro '{track['name']}'...")
            download_track(track, download_folder)
            
        print("\nAll tasks complete! Enjoy your music.")

if __name__ == "__main__":
    main()