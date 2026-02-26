import pyaudio
import numpy as np
import time
import random
import requests

# --- CONFIGURATION (Clean & Easy to change) ---
THRESHOLD_DB = 40 
ALERT_DURATION = 1  # Seconds of noise required
CHUNK = 1024         
FS = 44100           

def get_decibels(data):
    """Calculates dB from raw audio data."""
    samples = np.frombuffer(data, dtype=np.int16)
    # Use float64 to prevent overflow errors during squaring
    rms = np.sqrt(np.mean(samples.astype(np.float64)**2))
    return 20 * np.log10(rms) if rms > 0 else 0




def send_discord_alert(db_level, location, floor):
    # Paste your secret URL here
    url = "https://discordapp.com/api/webhooks/1476603586829090828/f7bjZs3WsFTbT7MUvWPVgBqJ4s79gD7LyTKzZh_juy_Hs2VWqj1rRmqYQ0pigabm_CAc"
    
    # This is the "Data Package" we send
    payload = {
    "content": f"🚨 **NOISE ALERT**\n**Floor:** {floor}\n**Area:** {location}\n**Volume:** {db_level:.1f} dB"
}
    
    # Send it!
    requests.post(url, json=payload)
    print("Alert sent to Discord!")








def location():

    floor = random.randint(1, 5)
    location = random.randint(1, 10)


    return floor, location
        


# --- INITIALIZATION ---
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=FS, 
                input=True, frames_per_buffer=CHUNK)

start_time = None

print(f"{'='*30}\n  NoizeHunter: ON PATROL\n{'='*30}")

# --- MAIN LOOP ---
try:
    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)
        db = get_decibels(data)

        if db >= THRESHOLD_DB:
            if start_time is None:
                start_time = time.time()
            
            elapsed = time.time() - start_time
            # Visual feedback: Shows dB and a 'loading bar' for time
            print(f"LOUD! {db:.1f} dB | Timer: {elapsed:.1f}/5s".ljust(40), end='\r')

            if elapsed >= ALERT_DURATION:
                print(f"\n\n[!] ALERT: Sustained noise detected!")
                print("[!] ACTION: Contacting Librarian...")


                current_floor, current_area = location()
                send_discord_alert(db,current_floor, current_area)




                break 
        else:
            # Clear the timer if it gets quiet
            start_time = None
            print(f"Monitoring... {db:.1f} dB".ljust(40), end='\r')

except KeyboardInterrupt:
    print("\n\nNoizeHunter deactivated by user.")

finally:
    # Proper Cleanup
    stream.stop_stream()
    stream.close()
    p.terminate()