import customtkinter as ctk
import time
import json
import os
from bot import FishingBot

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("WoW Audio Fishing Bot")
        self.geometry("400x700")
        self.resizable(False, False)
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.bot_thread = None
        self.buff1_config = None

        self.lbl_title = ctk.CTkLabel(self, text="Pescaria Automática", font=ctk.CTkFont(size=20, weight="bold"))
        self.lbl_title.pack(pady=(15, 5))

        self.frame_config = ctk.CTkFrame(self)
        self.frame_config.pack(pady=5, padx=20, fill="x")

        self.lbl_cast = ctk.CTkLabel(self.frame_config, text="Tecla de Pesca:")
        self.lbl_cast.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_cast = ctk.CTkEntry(self.frame_config, width=50)
        self.entry_cast.insert(0, "]")
        self.entry_cast.grid(row=0, column=1, padx=10, pady=5, sticky="e")

        self.lbl_interact = ctk.CTkLabel(self.frame_config, text="Tecla Interagir:")
        self.lbl_interact.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.entry_interact = ctk.CTkEntry(self.frame_config, width=50)
        self.entry_interact.insert(0, "[")
        self.entry_interact.grid(row=1, column=1, padx=10, pady=5, sticky="e")
        
        self.lbl_sens_title = ctk.CTkLabel(self.frame_config, text="Sensibilidade (Limiar):")
        self.lbl_sens_title.grid(row=2, column=0, padx=10, pady=(5, 0), sticky="w")
        
        self.lbl_sens_val = ctk.CTkLabel(self.frame_config, text="0.80")
        self.lbl_sens_val.grid(row=2, column=1, padx=10, pady=(5, 0), sticky="e")
        
        self.slider_sens = ctk.CTkSlider(self.frame_config, from_=0.01, to=2.0, number_of_steps=199, command=self.update_sens_label)
        self.slider_sens.set(0.80)
        self.slider_sens.grid(row=3, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

        # Painel de Auto-Buffs
        self.frame_buffs = ctk.CTkFrame(self)
        self.frame_buffs.pack(pady=5, padx=20, fill="x")
        
        self.lbl_buffs = ctk.CTkLabel(self.frame_buffs, text="Auto-Buffs (Opcional)", font=ctk.CTkFont(weight="bold"))
        self.lbl_buffs.pack(pady=5)
        
        self.frame_buff_row = ctk.CTkFrame(self.frame_buffs, fg_color="transparent")
        self.frame_buff_row.pack(pady=5, padx=10, fill="x")
        
        self.lbl_buff_key = ctk.CTkLabel(self.frame_buff_row, text="Tecla:")
        self.lbl_buff_key.pack(side="left", padx=5)
        
        self.entry_buff_key = ctk.CTkEntry(self.frame_buff_row, width=40)
        self.entry_buff_key.insert(0, "9")
        self.entry_buff_key.pack(side="left", padx=5)
        
        self.btn_buff1 = ctk.CTkButton(self.frame_buff_row, text="Capturar Buff", fg_color="#8E44AD", hover_color="#732D91", command=lambda: self.start_capture(1))
        self.btn_buff1.pack(side="left", padx=10, fill="x", expand=True)

        self.frame_status = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_status.pack(pady=5, fill="x")
        
        self.lbl_time = ctk.CTkLabel(self.frame_status, text="00:00:00", font=ctk.CTkFont(size=36, weight="bold"), text_color="#1f6aa5")
        self.lbl_time.pack()

        self.textbox_log = ctk.CTkTextbox(self, width=360, height=130, state="disabled", font=ctk.CTkFont(size=11))
        self.textbox_log.pack(pady=5, padx=20)

        self.btn_start = ctk.CTkButton(self, text="INICIAR BOT", command=self.toggle_bot, font=ctk.CTkFont(weight="bold", size=14), height=40)
        self.btn_start.pack(pady=10)
        
        self.load_config()

    def load_config(self):
        try:
            if os.path.exists("config.json"):
                with open("config.json", "r") as f:
                    data = json.load(f)
                    if 'cast_key' in data:
                        self.entry_cast.delete(0, "end")
                        self.entry_cast.insert(0, data['cast_key'])
                    if 'interact_key' in data:
                        self.entry_interact.delete(0, "end")
                        self.entry_interact.insert(0, data['interact_key'])
                    if 'sensitivity' in data:
                        self.slider_sens.set(data['sensitivity'])
                        self.update_sens_label(data['sensitivity'])
                    if 'buff1' in data and data['buff1']:
                        self.buff1_config = data['buff1']
                        # Converte de volta para tupla caso o json salve como lista
                        if isinstance(self.buff1_config['color'], list):
                            self.buff1_config['color'] = tuple(self.buff1_config['color'])
                        self.btn_buff1.configure(text=f"Buff OK: RGB {self.buff1_config['color']}")
                        
                        if 'key' in self.buff1_config:
                            self.entry_buff_key.delete(0, "end")
                            self.entry_buff_key.insert(0, self.buff1_config['key'])
                            
                    # Garante que a tecla solta seja carregada mesmo se o buff não existir
                    if 'buff_key_only' in data and not self.buff1_config:
                        self.entry_buff_key.delete(0, "end")
                        self.entry_buff_key.insert(0, data['buff_key_only'])
        except Exception as e:
            self.add_log(f"Erro ao carregar config: {e}")

    def on_closing(self):
        self.save_config()
        if self.bot_thread and self.bot_thread.running:
            self.bot_thread.stop()
        self.destroy()

    def save_config(self):
        try:
            if self.buff1_config:
                self.buff1_config['key'] = self.entry_buff_key.get()
                
            data = {
                'cast_key': self.entry_cast.get(),
                'interact_key': self.entry_interact.get(),
                'sensitivity': self.slider_sens.get(),
                'buff_key_only': self.entry_buff_key.get(),
                'buff1': self.buff1_config
            }
            with open("config.json", "w") as f:
                json.dump(data, f)
        except Exception as e:
            pass

    def start_capture(self, buff_id):
        self.btn_buff1.configure(state="disabled")
        btn = self.btn_buff1
        original_text = btn.cget("text")
        
        btn.configure(text="Coloque o mouse no buff! (3s)")
        
        def capture():
            import pyautogui
            try:
                x, y = pyautogui.position()
                color = pyautogui.pixel(x, y)
                buff_key = self.entry_buff_key.get()
                self.buff1_config = {'x': x, 'y': y, 'color': color, 'key': buff_key}
                btn.configure(text=f"Buff OK: RGB {color}")
                
                self.save_config()
                
                if self.bot_thread and self.bot_thread.running:
                    self.bot_thread.config['buff1'] = self.buff1_config
                    self.add_log("Configuração de Buff atualizada em tempo real!")
                    
            except Exception as e:
                self.add_log(f"Erro ao capturar pixel: {e}")
                btn.configure(text=original_text)
                
            self.btn_buff1.configure(state="normal")
            
        self.after(3000, capture)

    def add_log(self, message):
        self.textbox_log.configure(state="normal")
        self.textbox_log.insert("end", message + "\n")
        self.textbox_log.see("end")
        self.textbox_log.configure(state="disabled")

    def update_time(self, time_str):
        self.lbl_time.configure(text=time_str)

    def update_sens_label(self, value):
        self.lbl_sens_val.configure(text=f"{value:.2f}")

    def toggle_bot(self):
        if self.bot_thread and self.bot_thread.running:
            self.bot_thread.stop()
            self.bot_thread = None
            self.btn_start.configure(text="INICIAR BOT", fg_color=["#3a7ebf", "#1f538d"], hover_color=["#325882", "#14375e"])
            self.entry_cast.configure(state="normal")
            self.entry_interact.configure(state="normal")
            self.slider_sens.configure(state="normal")
        else:
            if self.buff1_config:
                self.buff1_config['key'] = self.entry_buff_key.get()

            config = {
                'cast_key': self.entry_cast.get(),
                'interact_key': self.entry_interact.get(),
                'sensitivity': self.slider_sens.get(),
                'buff1': self.buff1_config
            }
            
            self.save_config()
            
            if not config['cast_key'] or not config['interact_key']:
                self.add_log("Erro: Informe as teclas!")
                return
                
            self.entry_cast.configure(state="disabled")
            self.entry_interact.configure(state="disabled")
            self.slider_sens.configure(state="disabled")
            
            self.bot_thread = FishingBot(self.add_log, self.update_time, config)
            self.bot_thread.start()
            self.btn_start.configure(text="PARAR BOT", fg_color="#C0392B", hover_color="#922B21")

if __name__ == "__main__":
    app = App()
    app.mainloop()
