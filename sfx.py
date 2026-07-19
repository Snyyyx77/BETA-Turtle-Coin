import sys
import os
import ctypes

def get_data_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "data", relative_path)

SFX_VOLUME_PERCENT = 25    
MUSIC_VOLUME_PERCENT = 40  

def mci_send(command):
    try:
        ctypes.windll.winmm.mciSendStringW(command, None, 0, 0)
    except Exception as e:
        pass

def _set_wave_out_volume(percent):
    if sys.platform != "win32":
        return
    try:
        percent = max(0, min(100, percent))
        volume_level = int((percent / 100.0) * 65535)
        dwVolume = (volume_level & 0xFFFF) | ((volume_level & 0xFFFF) << 16)
        ctypes.windll.winmm.waveOutSetVolume(0, dwVolume)
    except:
        pass

def init_sounds():
    if sys.platform != "win32":
        return
    
    _set_wave_out_volume(SFX_VOLUME_PERCENT)
    
    sfx_names = ["coin", "tap", "error"]
    for name in sfx_names:
        sound_file = get_data_path(f"{name}.wav")
        if os.path.exists(sound_file):
            mci_send(f'close sfx_{name}')
            mci_send(f'open "{sound_file}" type waveaudio alias sfx_{name}')
        else:
            print(f"\033[91m[АУДИО ОШИБКА] Файл эффекта не найден: {sound_file}\033[0m")

def start_bg_music():
    if sys.platform != "win32":
        return
    
    music_file = get_data_path("bg_music.mp3")
    if not os.path.exists(music_file):
        print(f"\033[91m[АУДИО ОШИБКА] ФОНОВАЯ МУЗЫКА НЕ НАЙДЕНА! Проверьте путь: {music_file}\033[0m")
        return
        
    try:
        mci_send('close bgmusic')
        mci_send(f'open "{music_file}" type mpegvideo alias bgmusic')
        
        volume_mci = int((MUSIC_VOLUME_PERCENT / 100.0) * 1000)
        mci_send(f'setaudio bgmusic volume to {volume_mci}')
        
        mci_send('play bgmusic repeat')
    except Exception as e:
        print(f"[АУДИО ОШИБКА] Не удалось запустить музыку: {e}")

def stop_bg_music():
    if sys.platform != "win32":
        return
    mci_send('stop bgmusic')
    mci_send('close bgmusic')

def play_sfx(sound_name):
    if sys.platform != "win32":
        return
    try:
        mci_send(f'seek sfx_{sound_name} to start')
        mci_send(f'play sfx_{sound_name}')
    except:
        pass

def update_audio_timers():
    pass
