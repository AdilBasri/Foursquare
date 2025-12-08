import pygame
import os
from settings import *
from ui import Button

class CutsceneManager:
    def __init__(self, game):
        self.game = game
        self.active = False
        self.state = 'SAD' 
        
        # --- GÖRSEL LİSTELERİ ---
        self.kid_sad_frames = []
        self.kid_angry_frames = []
        
        self.cat_sad_frames = []
        self.cat_angry_frames = []
        
        self.wolf_sad_frames = []   
        self.wolf_angry_frames = [] 
        
        self.dog_sad_frames = []   # [YENİ]
        self.dog_angry_frames = [] # [YENİ]
        
        self.current_frames = [] 
        
        self.load_assets()
        
        self.frame_index = 0
        self.anim_timer = 0
        self.anim_speed = 150 
        self.anim_loop = False 
        
        # Metin
        self.full_text = ""
        self.displayed_text = ""
        self.char_index = 0
        self.text_timer = 0
        self.text_speed = 40
        self.font = pygame.font.Font(None, 32)
        
        # Butonlar
        cx, cy = WIDTH // 2, HEIGHT - 150
        self.btn_left = Button("BTN1", cx - 200, cy, 350, 60, lambda: self.make_choice('left'))
        self.btn_right = Button("BTN2", cx + 200, cy, 350, 60, lambda: self.make_choice('right'))
        
        self.choice_made = None
        self.fade_alpha = 0 
        
    def load_assets(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        img_dir = os.path.join(parent_dir, 'assets')
        
        print(f"--- CUTSCENE ASSETS YÜKLENİYOR ---")
        
        # 1. ÇOCUK (9 Kare)
        kid_frames = self._load_sequence(img_dir, 'kid', 9, placeholder_color=(200, 0, 0))
        self.kid_sad_frames = kid_frames[0:6]
        self.kid_angry_frames = kid_frames[6:9]
        
        # 2. KEDİ (11 Kare)
        cat_frames = self._load_sequence(img_dir, 'cat', 11, placeholder_color=(0, 0, 200)) 
        self.cat_sad_frames = cat_frames[0:6]
        self.cat_angry_frames = cat_frames[6:11]

        # 3. KURT (8 Kare)
        wolf_frames = self._load_sequence(img_dir, 'wolf', 8, placeholder_color=(100, 100, 100))
        self.wolf_sad_frames = wolf_frames[0:4] 
        self.wolf_angry_frames = wolf_frames[3:8]
        
        # 4. KÖPEK (9 Kare) [YENİ]
        dog_frames = self._load_sequence(img_dir, 'dog', 9, placeholder_color=(200, 200, 50))
        self.dog_sad_frames = dog_frames[0:5] 
        self.dog_angry_frames = dog_frames[5:9]

    def _load_sequence(self, folder, prefix, count, placeholder_color):
        frames = []
        for i in range(1, count + 1):
            fname = f'{prefix}_{i}.png'
            path = os.path.join(folder, fname)
            
            if not os.path.exists(path):
                path = os.path.join(folder, f'{prefix}_{i}.jpg')
                
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    img = pygame.transform.scale(img, (450, 450))
                    frames.append(img)
                except:
                    frames.append(self.create_placeholder(i, placeholder_color, prefix))
            else:
                frames.append(self.create_placeholder(i, placeholder_color, prefix))
        return frames

    def create_placeholder(self, num, color, text_prefix):
        surf = pygame.Surface((450, 450))
        surf.fill(color)
        font = pygame.font.Font(None, 80)
        text = font.render(f"{text_prefix} {num}", True, (255, 255, 255))
        surf.blit(text, (130, 200))
        return surf

    def start(self):
        self.active = True
        self.state = 'SAD'
        self.choice_made = None
        self.fade_alpha = 0
        self.anim_loop = False 
        self.char_index = 0
        self.displayed_text = ""
        self.frame_index = 0
        
        # SEVİYEYE GÖRE İÇERİK SEÇİMİ
        if self.game.current_level == 1:
            self.current_frames = self.kid_sad_frames
            self.full_text = self.game.lang['scene_sad']
            self.btn_left.update_text(self.game.lang['choice_take'])
            self.btn_right.update_text(self.game.lang['choice_forgive'])
        
        elif self.game.current_level == 2:
            self.current_frames = self.cat_sad_frames
            self.full_text = self.game.lang['cat_sad']
            self.btn_left.update_text(self.game.lang['choice_open'])
            self.btn_right.update_text(self.game.lang['choice_close'])
            
        elif self.game.current_level == 3:
            self.current_frames = self.wolf_sad_frames 
            self.full_text = self.game.lang['level3_sad']
            self.btn_left.update_text(self.game.lang['choice_rebel'])
            self.btn_right.update_text(self.game.lang['choice_obey'])
            
        elif self.game.current_level == 4: # [YENİ]
            self.current_frames = self.dog_sad_frames
            self.full_text = self.game.lang['dog_sad']
            self.btn_left.update_text(self.game.lang['choice_break'])
            self.btn_right.update_text(self.game.lang['choice_stay'])

    def make_choice(self, choice):
        print(f"SEÇİM: {choice}")
        self.choice_made = choice
        self.state = 'ENDING'
        self.char_index = 0
        self.displayed_text = ""
        self.frame_index = 0
        
        if self.game.current_level == 1:
            if choice == 'left': self.full_text = self.game.lang['result_take'] 
            else: self.full_text = self.game.lang['result_forgive'] 
            
        elif self.game.current_level == 2:
            if choice == 'left': self.full_text = self.game.lang['result_open'] 
            else: self.full_text = self.game.lang['result_close'] 

        elif self.game.current_level == 3:
            if choice == 'left': self.full_text = self.game.lang['result_rebel'] 
            else: self.full_text = self.game.lang['result_obey']
            
        elif self.game.current_level == 4: # [YENİ]
            if choice == 'left': self.full_text = self.game.lang['result_break'] 
            else: self.full_text = self.game.lang['result_stay']

    def update(self):
        current_time = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()
        
        if self.state == 'CHOOSING':
            self.btn_left.check_hover(mouse_pos)
            self.btn_right.check_hover(mouse_pos)

        # ANİMASYON SEÇİMİ (LEVELA GÖRE)
        target_anim_set = []
        
        if self.game.current_level == 1:
            sad_set, angry_set = self.kid_sad_frames, self.kid_angry_frames
        elif self.game.current_level == 2:
            sad_set, angry_set = self.cat_sad_frames, self.cat_angry_frames
        elif self.game.current_level == 3:
            sad_set, angry_set = self.wolf_sad_frames, self.wolf_angry_frames
        elif self.game.current_level == 4:
            sad_set, angry_set = self.dog_sad_frames, self.dog_angry_frames
        else:
            sad_set, angry_set = self.kid_sad_frames, self.kid_angry_frames # Default
        
        if self.state == 'SAD':
            target_anim_set = sad_set
            self.anim_loop = False
        elif self.state in ['ANGRY', 'CHOOSING']:
            target_anim_set = angry_set
            self.anim_loop = False 
        elif self.state == 'ENDING':
            if self.choice_made == 'left':
                target_anim_set = sad_set
            else:
                target_anim_set = [sad_set[0]]
            self.anim_loop = False
            
        self.current_frames = target_anim_set
        
        # Animasyon Oynat
        if self.current_frames:
            if current_time - self.anim_timer > self.anim_speed:
                if self.anim_loop:
                     self.frame_index = (self.frame_index + 1) % len(self.current_frames)
                else:
                    if self.frame_index < len(self.current_frames) - 1:
                        self.frame_index += 1
                self.anim_timer = current_time
        
        # Yazı
        if self.char_index < len(self.full_text):
            if current_time - self.text_timer > self.text_speed:
                self.displayed_text += self.full_text[self.char_index]
                self.char_index += 1
                self.text_timer = current_time
        
        # Toz Olma Efekti
        if self.state == 'ENDING' and self.choice_made == 'left':
            if self.fade_alpha < 255:
                self.fade_alpha += 2

    def handle_event(self, event):
        if self.state == 'SAD':
            if self.char_index >= len(self.full_text):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.state = 'ANGRY'
                    if self.game.current_level == 1: self.full_text = self.game.lang['scene_angry']
                    elif self.game.current_level == 2: self.full_text = self.game.lang['cat_angry']
                    elif self.game.current_level == 3: self.full_text = self.game.lang['level3_angry']
                    elif self.game.current_level == 4: self.full_text = self.game.lang['dog_angry']
                    
                    self.displayed_text = ""
                    self.char_index = 0
                    self.frame_index = 0
                    
        elif self.state == 'ANGRY':
            if self.char_index >= len(self.full_text):
                 self.state = 'CHOOSING'
                 
        elif self.state == 'CHOOSING':
            self.btn_left.handle_event(event)
            self.btn_right.handle_event(event)
            
        elif self.state == 'ENDING':
             if self.char_index >= len(self.full_text):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # --- GEÇİŞ MANTIĞI ---
                    if self.game.current_level == 1:
                        self.game.start_level_2()
                    elif self.game.current_level == 2:
                        self.game.start_level_3()
                    elif self.game.current_level == 3:
                        self.game.start_level_4()
                    elif self.game.current_level == 4:
                        # [DÜZELTME] Level 4 bitince Menüye dön
                        print("4. BÖLÜM BİTTİ - DEVAMI YAKINDA...")
                        self.game.switch_to_menu()
                        
    def draw(self, surface):
        # ... (Aynı kalıyor)
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(240)
        surface.blit(overlay, (0,0))
        
        cx, cy = WIDTH // 2, HEIGHT // 2 - 120 
        
        if self.current_frames:
            idx = self.frame_index 
            if idx >= len(self.current_frames): idx = len(self.current_frames) - 1
            
            img = self.current_frames[idx].copy()
            
            if self.state == 'ENDING' and self.choice_made == 'left':
                img.set_alpha(max(0, 255 - self.fade_alpha))
                
            rect = img.get_rect(center=(cx, cy))
            surface.blit(img, rect)
        
        text_y = cy + 250 
        words = self.displayed_text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if self.font.size(test_line)[0] < 800:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)
        
        for i, line in enumerate(lines):
            t_surf = self.font.render(line, True, WHITE)
            t_rect = t_surf.get_rect(center=(WIDTH//2, text_y + i * 30))
            surface.blit(t_surf, t_rect)
            
        if self.state == 'SAD' and self.char_index >= len(self.full_text):
            cont_surf = self.font.render(self.game.lang['btn_continue'], True, ACCENT_YELLOW)
            surface.blit(cont_surf, (WIDTH - 300, HEIGHT - 50))
            
        if self.state == 'CHOOSING':
            self.btn_left.draw(surface)
            self.btn_right.draw(surface)
            
        if self.state == 'ENDING' and self.char_index >= len(self.full_text):
             # Sonraki aşama yazısı
             end_text = self.game.lang['btn_next_level'] if self.game.current_level < 4 else "ANA MENÜ >>"
             end_surf = self.font.render(end_text, True, ACCENT_YELLOW)
             surface.blit(end_surf, (WIDTH - 300, HEIGHT - 50))