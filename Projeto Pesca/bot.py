import time
import threading
import pyautogui
import random
import ctypes
import pygetwindow as gw
from audio import AudioListener

class FishingBot(threading.Thread):
    def __init__(self, log_callback, time_callback, config):
        super().__init__(daemon=True)
        self.log = log_callback
        self.update_time = time_callback
        self.config = config
        self.running = False
        self.start_time = 0
        self.fish_count = 0
        
        self.audio = AudioListener()

    def update_work_time(self):
        elapsed = int(time.time() - self.start_time)
        hours, rem = divmod(elapsed, 3600)
        minutes, seconds = divmod(rem, 60)
        self.update_time(f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def get_wow_window(self):
        for win in gw.getAllWindows():
            if "world of warcraft" in win.title.lower():
                return win
        return None

    def force_activate(self, win):
        if win:
            # Engana a proteção antispam de foco do Windows usando a tecla ALT
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
            try:
                win.activate()
            except Exception:
                pass
            time.sleep(0.05) # Pequeno delay pro Windows processar o visual

    def send_keystroke_to_wow(self, action_func):
        wow_win = self.get_wow_window()
        current_win = gw.getActiveWindow()
        if not wow_win:
            self.log("Janela do WoW não encontrada!")
            return

        # ALT-TAB RELÂMPAGO
        try:
            ctypes.windll.user32.BlockInput(True)
        except Exception:
            pass
            
        try:
            if current_win:
                self.force_activate(wow_win)
                action_func()
                self.force_activate(current_win)
            else:
                self.force_activate(wow_win)
                action_func()
        finally:
            try:
                ctypes.windll.user32.BlockInput(False)
            except Exception:
                pass

    def press_key(self, key, hold_time=0):
        if hold_time > 0:
            pyautogui.keyDown(key)
            time.sleep(hold_time)
            pyautogui.keyUp(key)
        else:
            pyautogui.press(key)

    def check_buffs(self):
        def color_match(c1, c2, tolerance=0):
            return all(abs(a - b) <= tolerance for a, b in zip(c1, c2))
            
        for buff_name, buff_cfg in [("Buff", self.config.get('buff1'))]:
            if buff_cfg:
                try:
                    import pyautogui
                    current_color = pyautogui.pixel(int(buff_cfg['x']), int(buff_cfg['y']))
                    match = color_match(current_color, buff_cfg['color'])
                    self.log(f"[DEBUG] Lendo pixel ({buff_cfg['x']}, {buff_cfg['y']}) | Atual: {current_color} | Esperado: {buff_cfg['color']} | Match: {match}")
                    
                    if not match:
                        self.log(f"{buff_name} apagado! Reaplicando (tecla {buff_cfg['key']})...")
                        self.press_key(buff_cfg['key'])
                        time.sleep(2.5) # Aguarda o GCD ou o cast do buff no jogo
                except Exception as e:
                    self.log(f"Erro na checagem de cor: {e}")

    def run(self):
        self.running = True
        self.start_time = time.time()
        
        try:
            if not ctypes.windll.shell32.IsUserAnAdmin():
                self.log("⚠️ AVISO: Execute como Administrador para o Bloqueio de Teclado funcionar!")
        except Exception:
            pass
            
        self.log("Bot em Modo Alt-Tab Relâmpago iniciado!")
        self.log("Você pode usar o PC livremente agora.")
        time.sleep(1)
        
        while self.running:
            self.update_work_time()
            
            self.log(f"Checando buffs e Lançando a isca...")
            
            def buff_and_cast():
                self.check_buffs()
                self.press_key(self.config['cast_key'])
                
            # Pula pro WoW, checa/aplica buffs, casta e volta pro seu YouTube
            self.send_keystroke_to_wow(buff_and_cast)
            
            threshold = self.config['sensitivity']
            self.log(f"Ouvindo a água... (Limiar Agudos: {threshold:.2f})")
            
            # Ouve de forma silenciosa e invisível em background
            splashed = self.audio.listen_for_splash(
                timeout=20, 
                threshold=threshold, 
                stop_callback=lambda: not self.running,
                log_callback=self.log
            )
            
            if splashed and self.running:
                self.log("Fisgou! (Puxando)")
                
                # Pula pro WoW, puxa o peixe, e volta pro seu YouTube num piscar de olhos
                def loot():
                    self.press_key(self.config['interact_key'])
                    time.sleep(0.5)

                self.send_keystroke_to_wow(loot)
                
                self.fish_count += 1
                self.log(f"Peixes pescados: {self.fish_count}")
                time.sleep(0.5) # Tempo extra de 500ms
                
            elif not splashed and self.running:
                self.log("Nenhum peixe em 20s. Repetindo...")

    def stop(self):
        self.running = False
        self.log("Bot parado.")
