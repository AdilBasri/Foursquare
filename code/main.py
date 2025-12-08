import pygame
import sys
import os
import random
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

from settings import *
from grid import Grid
from player import YayPlayer
from ui import Button, Text, IntroScroll, GameUI
from battle import BattleSystem
from cutscene import CutsceneManager

class Game:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        
        # Shake
        self.shake_duration = 0
        self.shake_intensity = 0
        self.display_offset = [0, 0]
        
        # Ayarlar
        self.language_code = 'tr'
        self.lang = LANGUAGES[self.language_code]
        self.fullscreen = False
        
        # State Machine
        self.STATE_INTRO = 'intro'
        self.STATE_MENU = 'menu'
        self.STATE_GAME = 'game'
        self.STATE_SETTINGS = 'settings'
        self.STATE_CUTSCENE = 'cutscene'
        self.STATE_LEVEL_SELECT = 'level_select'
        self.current_state = self.STATE_INTRO
        
        # Oyun Modları
        self.MODE_EXPLORE = 'explore'
        self.MODE_BATTLE = 'battle'
        self.game_mode = self.MODE_EXPLORE
        
        # Seviye
        self.current_level = 1 
        self.unlocked_levels = 4
        self.total_levels = 40
        self.level_select_page = 0
        
        # RPG
        self.max_sanity = 100.0
        self.sanity = 100.0
        self.reveal_active_timer = 0 
        self.sanity_drain_rate = 0.5 
        self.sanity_regen_rate = 0.06 
        
        # Puzzle
        self.PUZZLE_IDLE = 'idle'
        self.PUZZLE_COUNTDOWN = 'countdown'
        self.PUZZLE_REVEAL = 'reveal'
        self.PUZZLE_PLAY = 'play'
        self.puzzle_state = self.PUZZLE_IDLE
        
        self.puzzle_stage = 0 
        self.puzzle_timer = 0
        self.countdown_val = 3
        self.collected_count = 0
        self.mistake_count = 0
        self.tile_wait_timer = 0
        self.last_grid_pos = (-1, -1)
        
        # Level 3 Survival
        self.survival_timer = 0
        self.survival_speed = 800
        self.survival_rounds = 0
        self.pattern_loops = 0
        
        # Level 4 Pavlov
        self.pavlov_timer = 0
        self.pavlov_target_idx = 0 
        self.pavlov_rounds = 0 
        
        self.count_font = pygame.font.Font(None, 200)
        
        # Görsel
        self.fade_surface = pygame.Surface((WIDTH, HEIGHT))
        self.fade_surface.fill(BLACK)
        self.fade_alpha = 0
        
        self.init_intro()
        self.init_menu()
        self.init_settings()
        self.init_level_select()
        
        self.grid = None
        self.player = None
        self.all_sprites = None
        self.battle_system = BattleSystem(self)
        self.game_ui = GameUI(self)
        self.cutscene_manager = CutsceneManager(self)

    def init_intro(self):
        self.intro_scroll = IntroScroll(self.lang['intro_text'], self.switch_to_menu)
        
    def init_menu(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        self.menu_title = Text(self.lang['title'], 80, cx, cy - 180, color=WHITE)
        self.btn_start = Button(self.lang['start'], cx, cy - 50, 200, 50, self.start_game)
        self.btn_levels = Button(self.lang['levels'], cx, cy + 20, 200, 50, self.open_level_select)
        self.btn_settings = Button(self.lang['settings'], cx, cy + 90, 200, 50, self.open_settings)
        self.btn_quit = Button(self.lang['quit'], cx, cy + 160, 200, 50, self.quit_game)
        self.menu_buttons = [self.btn_start, self.btn_levels, self.btn_settings, self.btn_quit]
        
    def init_settings(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        self.settings_title = Text(self.lang['settings'], 60, cx, cy - 150)
        self.btn_toggle_fs = Button(self.get_fs_text(), cx, cy - 30, 300, 50, self.toggle_fullscreen)
        self.btn_toggle_lang = Button(self.lang['language'], cx, cy + 40, 300, 50, self.toggle_language)
        self.btn_back = Button(self.lang['back'], cx, cy + 150, 200, 50, self.switch_to_menu)
        self.settings_buttons = [self.btn_toggle_fs, self.btn_toggle_lang, self.btn_back]

    def init_level_select(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        self.lvl_title = Text(self.lang['levels'], 60, cx, 100)
        self.btn_lvl_back = Button(self.lang['back'], cx, HEIGHT - 100, 200, 50, self.switch_to_menu)
        self.btn_prev_page = Button(self.lang['prev_page'], cx - 300, HEIGHT - 100, 150, 50, self.prev_page)
        self.btn_next_page = Button(self.lang['next_page'], cx + 300, HEIGHT - 100, 150, 50, self.next_page)
        
        self.level_grid_buttons = []
        start_x = 200; start_y = 250; gap_x = 180; gap_y = 120
        for i in range(10):
            row = i // 5; col = i % 5
            x = start_x + col * gap_x; y = start_y + row * gap_y
            btn = Button("?", x, y, 100, 80, None) 
            self.level_grid_buttons.append(btn)

    def open_level_select(self):
        self.current_state = self.STATE_LEVEL_SELECT
        self.update_level_buttons()

    def update_level_buttons(self):
        start_index = self.level_select_page * 10 + 1
        for i, btn in enumerate(self.level_grid_buttons):
            level_num = start_index + i
            if level_num <= self.total_levels:
                btn.update_text(str(level_num))
                if level_num <= self.unlocked_levels:
                    btn.callback = lambda lvl=level_num: self.start_specific_level(lvl)
                else:
                    btn.update_text(self.lang['locked']); btn.callback = None
            else:
                btn.update_text("-"); btn.callback = None

    def start_specific_level(self, lvl):
        self.current_level = lvl
        if lvl == 1: self.start_level_1()
        elif lvl == 2: self.start_level_2()
        elif lvl == 3: self.start_level_3()
        elif lvl == 4: self.start_level_4()
        else:
            print("Bu bölüm henüz yapılmadı!")
            self.current_state = self.STATE_MENU

    def next_page(self):
        if self.level_select_page < 3: self.level_select_page += 1; self.update_level_buttons()

    def prev_page(self):
        if self.level_select_page > 0: self.level_select_page -= 1; self.update_level_buttons()
    
    def trigger_shake(self, intensity=5, duration=200):
        self.shake_intensity = intensity
        self.shake_duration = duration

    def switch_to_menu(self): self.current_state = self.STATE_MENU

    def _base_level_init(self, level_num):
        self.fade_alpha = 255; self.current_level = level_num
        self.game_mode = self.MODE_EXPLORE; self.current_state = self.STATE_GAME
        self.lang['level_1_name'] = self.lang[f'level_{level_num}_name'] 
        self.sanity = self.max_sanity; self.puzzle_stage = 0
        self.battle_system.stop_battle()
        self.grid = Grid(); self.player = YayPlayer(self)
        self.all_sprites = pygame.sprite.Group(); self.all_sprites.add(self.player)
        self.mistake_count = 0; self.collected_count = 0

    def start_game(self):
        self.start_level_1()

    def start_level_1(self):
        self._base_level_init(1)
        self.start_puzzle_sequence()

    def start_level_2(self):
        self._base_level_init(2)
        print("BÖLÜM 2 BAŞLADI")
        self.start_puzzle_sequence()

    def start_level_3(self):
        self._base_level_init(3)
        self.survival_rounds = 0; self.pattern_loops = 0; self.survival_speed = 800
        self.grid.reset_puzzle(level=3)
        self.puzzle_state = self.PUZZLE_PLAY 
        print("BÖLÜM 3 BAŞLADI")

    def start_level_4(self):
        self._base_level_init(4)
        self.grid.reset_puzzle(level=4)
        
        # Level 4: Önce renkleri karıştır ve hedefi seç
        self.pavlov_timer = 0
        self.pavlov_target_idx = random.randint(0, 3)
        self.pavlov_rounds = 0 
        
        # Sonra geri sayımı başlat
        self.puzzle_state = self.PUZZLE_COUNTDOWN
        self.countdown_val = 3
        self.puzzle_timer = pygame.time.get_ticks()
        
        print("BÖLÜM 4 BAŞLADI")

    def start_puzzle_sequence(self):
        self.grid.reset_puzzle(level=self.current_level)
        self.puzzle_state = self.PUZZLE_COUNTDOWN
        self.countdown_val = 3
        self.puzzle_timer = pygame.time.get_ticks()
        self.mistake_count = 0; self.collected_count = 0
        self.tile_wait_timer = 0; self.last_grid_pos = (self.player.grid_x, self.player.grid_y)

    def trigger_battle(self):
        if self.game_mode == self.MODE_EXPLORE:
            self.game_mode = self.MODE_BATTLE
            self.battle_system.start_battle()
            self.trigger_shake(5, 300)
            self.puzzle_state = self.PUZZLE_IDLE 
            
    def trigger_cutscene(self):
        self.current_state = self.STATE_CUTSCENE
        self.cutscene_manager.start()

    def game_over_reset(self):
        print("KAYBETTİN! Başa sarılıyor...")
        self.trigger_shake(20, 500)
        self.start_specific_level(self.current_level)

    def open_settings(self): self.current_state = self.STATE_SETTINGS
    def quit_game(self): pygame.quit(); sys.exit()
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN) if self.fullscreen else pygame.display.set_mode((WIDTH, HEIGHT))
        self.btn_toggle_fs.update_text(self.get_fs_text())
    def toggle_language(self):
        self.language_code = 'en' if self.language_code == 'tr' else 'tr'
        self.lang = LANGUAGES[self.language_code]
        self.refresh_texts()
    def refresh_texts(self):
        self.menu_title.update_text(self.lang['title'])
        self.btn_start.update_text(self.lang['start'])
        self.btn_levels.update_text(self.lang['levels'])
        self.btn_settings.update_text(self.lang['settings'])
        self.btn_quit.update_text(self.lang['quit'])
        self.settings_title.update_text(self.lang['settings'])
        self.btn_toggle_fs.update_text(self.get_fs_text())
        self.btn_toggle_lang.update_text(self.lang['language'])
        self.btn_back.update_text(self.lang['back'])
        self.intro_scroll = IntroScroll(self.lang['intro_text'], self.switch_to_menu)
        self.lvl_title.update_text(self.lang['levels'])
        self.btn_lvl_back.update_text(self.lang['back'])
        self.btn_next_page.update_text(self.lang['next_page'])
        self.btn_prev_page.update_text(self.lang['prev_page'])
        self.update_level_buttons()

    def get_fs_text(self): return self.lang['fullscreen'] + (self.lang['on'] if self.fullscreen else self.lang['off'])

    # --- ANA MANTIK UPDATE (SIRALAMA DÜZELTİLDİ) ---
    def update_explore_logic(self):
        current_time = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        force_reveal = False
        
        # --- 1. COUNTDOWN & REVEAL (EN BAŞTA ÇALIŞMALI) ---
        if self.puzzle_state == self.PUZZLE_COUNTDOWN:
            if current_time - self.puzzle_timer > 1000:
                self.countdown_val -= 1
                self.puzzle_timer = current_time
                if self.countdown_val <= 0:
                    if self.current_level == 4:
                        self.puzzle_state = self.PUZZLE_PLAY
                        self.grid.shuffle_pavlov_colors()
                        self.pavlov_timer = current_time 
                    else:
                        self.puzzle_state = self.PUZZLE_REVEAL
                        self.puzzle_timer = current_time
            return False

        if self.puzzle_state == self.PUZZLE_REVEAL:
            if current_time - self.puzzle_timer > 1500:
                self.puzzle_state = self.PUZZLE_PLAY
                self.tile_wait_timer = 0
            return True 

        # --- 2. OYUN İÇİ (PLAY) MANTIKLARI ---
        
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            if self.game_mode == self.MODE_EXPLORE and self.puzzle_state == self.PUZZLE_PLAY and self.current_level < 4:
                if self.sanity >= self.sanity_drain_rate:
                    force_reveal = True
                    self.sanity -= self.sanity_drain_rate
                else: 
                    force_reveal = False 

        if self.puzzle_state == self.PUZZLE_PLAY and not force_reveal and self.current_level != 4:
            if self.sanity < self.max_sanity:
                self.sanity += self.sanity_regen_rate
                if self.sanity > self.max_sanity: self.sanity = self.max_sanity

        # LEVEL 4: PAVLOV
        if self.current_level == 4:
            if self.puzzle_state == self.PUZZLE_PLAY:
                if current_time - self.pavlov_timer > 3000:
                    self.pavlov_rounds += 1
                    if self.pavlov_rounds >= 5:
                        self.trigger_battle()
                        return False
                    
                    self.puzzle_state = self.PUZZLE_COUNTDOWN
                    self.countdown_val = 3
                    self.puzzle_timer = current_time
                    self.pavlov_target_idx = random.randint(0, 3)
            
            if self.puzzle_state == self.PUZZLE_PLAY:
                player_pos = (self.player.grid_x, self.player.grid_y)
                current_cell = None
                for cell in self.grid.cells:
                    if cell['grid_pos'] == player_pos: current_cell = cell; break
                
                if current_cell:
                    if current_cell['pavlov_color_idx'] != self.pavlov_target_idx:
                        self.sanity -= 0.5 
                        if self.sanity <= 0: self.sanity = 0; self.game_over_reset()
                    else:
                        self.sanity += 0.4
                        if self.sanity > self.max_sanity: self.sanity = self.max_sanity
            return force_reveal

        # LEVEL 3
        if self.current_level == 3 and self.puzzle_state == self.PUZZLE_PLAY:
            if current_time - self.survival_timer > self.survival_speed:
                self.survival_timer = current_time
                self.grid.shift_pattern()
                player_pos = (self.player.grid_x, self.player.grid_y)
                is_safe = False
                for cell in self.grid.cells:
                    if cell['grid_pos'] == player_pos and cell['is_safe']: is_safe = True; break
                
                if not is_safe:
                    print("GÜVENLİ ALANDAN ÇIKTIN!"); self.trigger_shake(20, 300); self.game_over_reset()
                else:
                    self.pattern_loops += 1
                    if self.pattern_loops >= 12:
                        self.pattern_loops = 0; self.survival_rounds += 1; self.survival_speed = max(300, self.survival_speed - 100); self.trigger_shake(10, 200)
                        self.sanity += 25
                        if self.sanity > self.max_sanity: self.sanity = self.max_sanity
                        if self.survival_rounds >= 3: self.trigger_battle()
            return force_reveal 

        # LEVEL 1 & 2
        if self.puzzle_state == self.PUZZLE_PLAY:
            if self.current_level < 3:
                px = self.player.rect.centerx; py = self.player.rect.centery
                gx = int((px - START_X) // (CELL_SIZE + GRID_GAP)); gy = int((py - START_Y) // (CELL_SIZE + GRID_GAP))
                gx = max(0, min(gx, GRID_SIZE - 1)); gy = max(0, min(gy, GRID_SIZE - 1))
                current_grid_pos = (gx, gy)
                
                if self.player.is_moving or current_grid_pos != self.last_grid_pos:
                    self.tile_wait_timer = 0; self.last_grid_pos = current_grid_pos
                else:
                    self.tile_wait_timer += self.clock.get_time()
                    if self.tile_wait_timer >= 1000: self.tile_wait_timer = 0; self.check_tile(current_grid_pos)
                    
        return force_reveal

    def run(self):
        while True:
            self.events()
            self.update()
            self.draw()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.quit_game()
            if self.current_state == self.STATE_INTRO:
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN: self.switch_to_menu()
            elif self.current_state == self.STATE_MENU:
                for btn in self.menu_buttons: btn.handle_event(event)
            elif self.current_state == self.STATE_SETTINGS:
                for btn in self.settings_buttons: btn.handle_event(event)
            elif self.current_state == self.STATE_LEVEL_SELECT:
                self.btn_lvl_back.handle_event(event)
                self.btn_prev_page.handle_event(event)
                self.btn_next_page.handle_event(event)
                for btn in self.level_grid_buttons: btn.handle_event(event)
            elif self.current_state == self.STATE_CUTSCENE:
                self.cutscene_manager.handle_event(event)
            elif self.current_state == self.STATE_GAME:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: self.switch_to_menu()

    def update(self):
        dt = self.clock.get_time()
        if self.shake_duration > 0:
            self.shake_duration -= dt; self.display_offset = [random.randint(-self.shake_intensity, self.shake_intensity) for _ in range(2)]
            if self.shake_duration <= 0: self.display_offset = [0, 0]
        
        mouse_pos = pygame.mouse.get_pos()
        if self.current_state == self.STATE_INTRO: self.intro_scroll.update()
        elif self.current_state in [self.STATE_MENU, self.STATE_SETTINGS, self.STATE_LEVEL_SELECT]:
            active_buttons = []
            if self.current_state == self.STATE_MENU: active_buttons = self.menu_buttons
            elif self.current_state == self.STATE_SETTINGS: active_buttons = self.settings_buttons
            elif self.current_state == self.STATE_LEVEL_SELECT: active_buttons = [self.btn_lvl_back, self.btn_prev_page, self.btn_next_page] + self.level_grid_buttons
            for btn in active_buttons: btn.check_hover(mouse_pos)
        elif self.current_state == self.STATE_CUTSCENE: self.cutscene_manager.update()
        elif self.current_state == self.STATE_GAME:
            if self.fade_alpha > 0: self.fade_alpha -= 5
            if self.game_mode == self.MODE_EXPLORE:
                self.all_sprites.update(); force_reveal = self.update_explore_logic() 
                show_targets = (self.puzzle_state == self.PUZZLE_REVEAL) or force_reveal
                px = self.player.rect.centerx; py = self.player.rect.centery
                vx = int((px - START_X) // (CELL_SIZE + GRID_GAP)); vy = int((py - START_Y) // (CELL_SIZE + GRID_GAP))
                vx = max(0, min(vx, GRID_SIZE - 1)); vy = max(0, min(vy, GRID_SIZE - 1))
                self.grid.update((vx, vy), show_targets=show_targets, level=self.current_level)
            elif self.game_mode == self.MODE_BATTLE: self.battle_system.update()

    def draw(self):
        self.screen.fill(BG_COLOR)
        if self.current_state == self.STATE_INTRO: self.intro_scroll.draw(self.screen)
        elif self.current_state == self.STATE_MENU:
            self.menu_title.draw(self.screen)
            for btn in self.menu_buttons: btn.draw(self.screen)
        elif self.current_state == self.STATE_SETTINGS:
            self.settings_title.draw(self.screen)
            for btn in self.settings_buttons: btn.draw(self.screen)
        elif self.current_state == self.STATE_LEVEL_SELECT:
            self.lvl_title.draw(self.screen); self.btn_lvl_back.draw(self.screen); self.btn_prev_page.draw(self.screen); self.btn_next_page.draw(self.screen)
            page_info = Text(f"{self.lang['page']} {self.level_select_page + 1}/4", 24, WIDTH // 2, HEIGHT - 100)
            page_info.draw(self.screen)
            for btn in self.level_grid_buttons: btn.draw(self.screen)
        elif self.current_state == self.STATE_CUTSCENE:
            self.grid.draw(self.screen); self.cutscene_manager.draw(self.screen)
        elif self.current_state == self.STATE_GAME:
            self.grid.draw(self.screen)
            if self.game_mode == self.MODE_EXPLORE: self.player.draw_shadow(self.screen)
            self.all_sprites.draw(self.screen); self.game_ui.draw(self.screen)
            if self.game_mode == self.MODE_EXPLORE and self.puzzle_state == self.PUZZLE_COUNTDOWN:
                count_text = str(self.countdown_val); text_surf = self.count_font.render(count_text, True, ACCENT_YELLOW)
                center_x = START_X + GRID_WIDTH // 2; center_y = START_Y + GRID_HEIGHT // 2
                rect = text_surf.get_rect(center=(center_x, center_y)); self.screen.blit(text_surf, rect)
            if self.game_mode == self.MODE_EXPLORE and self.puzzle_state == self.PUZZLE_PLAY:
                if self.tile_wait_timer > 0 and not self.player.is_moving and self.current_level < 3:
                    ratio = self.tile_wait_timer / 1000.0; 
                    if ratio > 1: ratio = 1
                    cx, cy = self.player.rect.centerx, self.player.rect.centery; radius = 30
                    rect = pygame.Rect(cx - radius, cy - radius, radius * 2, radius * 2)
                    pygame.draw.arc(self.screen, ACCENT_YELLOW, rect, 0, 6.28 * ratio, 4)
            if self.fade_alpha > 0:
                self.fade_surface.set_alpha(self.fade_alpha); self.screen.blit(self.fade_surface, (0, 0))
        self.window.blit(self.screen, self.display_offset); pygame.display.flip(); self.clock.tick(FPS)

if __name__ == '__main__':
    game = Game()
    game.run()