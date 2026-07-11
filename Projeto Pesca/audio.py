import numpy as np
import time
import psutil
import soundcard as sc

try:
    from proctap.core import ProcessAudioCapture
except ImportError:
    ProcessAudioCapture = None

class AudioListener:
    def __init__(self):
        self.samplerate = 48000
        
    def _get_wow_pid(self):
        valid_names = ['wow.exe', 'wowclassic.exe', 'wow-64.exe', 'wowb.exe', 'wowt.exe']
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] and proc.info['name'].lower() in valid_names:
                return proc.info['pid'], proc.info['name']
        return None, None

    def listen_for_splash(self, timeout=20, threshold=1.0, stop_callback=None, log_callback=None):
        start_time = time.time()
        time.sleep(0.6)
        
        pid, pname = self._get_wow_pid()
        
        if pid and ProcessAudioCapture:
            try:
                if log_callback:
                    log_callback(f"[Áudio Isolado] Conectado ao processo: {pname} (PID: {pid})")
                
                # Ouve especificamente o processo do WoW
                tap = ProcessAudioCapture(pid)
                tap.start()
                _ = tap.read(timeout=0.1)
                
                while time.time() - start_time < timeout:
                    if stop_callback and stop_callback():
                        tap.stop()
                        return False
                        
                    raw_bytes = tap.read(timeout=0.1)
                    if raw_bytes:
                        data = np.frombuffer(raw_bytes, dtype=np.float32).reshape(-1, 2)
                        mono = np.mean(data, axis=1)
                        agudos = np.diff(mono)
                        rms = np.sqrt(np.mean(agudos**2))
                        volume = rms * 1000
                        
                        if volume > threshold:
                            if log_callback:
                                log_callback(f"SPLASH DETECTADO (Áudio Isolado do Jogo): {volume:.1f} (Limiar: {threshold:.1f})")
                            tap.stop()
                            return True
                tap.stop()
                return False
            except Exception as e:
                if log_callback:
                    log_callback(f"Falha ao isolar processo. Usando fallback do sistema: {str(e)}")
        
        try:
            speaker = sc.default_speaker()
            mic = sc.get_microphone(id=speaker.id, include_loopback=True)
            num_frames = int(self.samplerate * 0.05)
            
            with mic.recorder(samplerate=self.samplerate) as recorder:
                recorder.record(numframes=self.samplerate)
                while time.time() - start_time < timeout:
                    if stop_callback and stop_callback():
                        return False
                    data = recorder.record(numframes=num_frames)
                    if len(data) > 1:
                        mono = np.mean(data, axis=1) if len(data.shape) > 1 else data
                        agudos = np.diff(mono)
                        rms = np.sqrt(np.mean(agudos**2))
                        volume = rms * 1000
                        if volume > threshold:
                            if log_callback:
                                log_callback(f"SPLASH DETECTADO (Áudio Mixado): {volume:.1f} (Limiar: {threshold:.1f})")
                            return True
        except Exception as e:
            if log_callback:
                log_callback(f"Erro Áudio: {str(e)}")
                
        return False
