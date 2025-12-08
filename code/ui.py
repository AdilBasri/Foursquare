import pygame
from settings import *

# --- TEMEL METİN SINIFI ---
class Text: 
    def __init__(self, text, size, x, y, color=TEXT_COLOR, align="center"):
        self.font = pygame.font.Font(None, size)
        self.text_str = text
        self.color = color
        self.x = x
        self.y = y
        self.align = align
        self.render()
        
    def render(self):
        self.image = self.font.render(self.text_str, True, self.color)
        self.rect = self.image.get_rect()
        if self.align == "center":
            self.rect.center = (self.x, self.y)
        elif self.align == "left":
            self.rect.topleft = (self.x, self.y)
            
    def update_text(self, new_text):
        self.text_str = new_text
        self.render()
        
    def draw(self, surface):
        surface.blit(self.image, self.rect)

# --- BUTON SINIFI ---
class Button: 
    def __init__(self, text, x, y, width, height, callback_func=None):
        self.text_str = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (x, y)
        self.callback = callback_func
        self.is_hovered = False
        self.text_obj = Text(text, 40, x, y)
        
    def update_text(self, new_text):
        self.text_str = new_text
        self.text_obj.update_text(new_text)
        
    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.callback:
                self.callback()
                
    def draw(self, surface):
        color = BUTTON_HOVER_COLOR if self.is_hovered else GRID_COLOR
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, BORDER_COLOR, self.rect, 2)
        self.text_obj.draw(surface)

# --- GİRİŞ METNİ KAYDIRMA ---
class IntroScroll:
    def __init__(self, text_lines, on_finish):
        self.lines = text_lines
        self.on_finish = on_finish
        self.font = pygame.font.Font(None, 36)
        self.y_positions = [HEIGHT + i * 50 for i in range(len(text_lines))]
        self.speed = 1.5
        self.finished = False
        
    def update(self):
        all_off_screen = True
        for i in range(len(self.y_positions)):
            self.y_positions[i] -= self.speed
            if self.y_positions[i] > -50:
                all_off_screen = False
        
        if all_off_screen and not self.finished:
            self.finished = True
            self.on_finish()
            
    def draw(self, surface):
        for i, line in enumerate(self.lines):
            text_surf = self.font.render(line, True, ACCENT_YELLOW)
            rect = text_surf.get_rect(center=(WIDTH // 2, self.y_positions[i]))
            surface.blit(text_surf, rect)

# --- OYUN İÇİ ARAYÜZ (HUD) ---
class GameUI:
    def __init__(self, game):
        self.game = game
        self.title_font = pygame.font.Font(None, 40)
        self.small_title_font = pygame.font.Font(None, 28) 
        self.bar_font = pygame.font.Font(None, 24)
        self.panel_rect = pygame.Rect(UI_PANEL_X, 0, UI_PANEL_WIDTH, HEIGHT)

    def draw(self, surface):
        # 1. BÖLÜM BAŞLIĞI
        level_text = self.game.lang['level_1_name']
        target_font = self.title_font
        if len(level_text) > 22: 
            target_font = self.small_title_font
        text_surf = target_font.render(level_text, True, ACCENT_YELLOW)
        center_x = UI_PANEL_X + (UI_PANEL_WIDTH // 2)
        text_rect = text_surf.get_rect(center=(center_x, 40))
        surface.blit(text_surf, text_rect)
        
        bar_w = UI_PANEL_WIDTH - 60
        bar_h = 25 
        bar_x = UI_PANEL_X + 30
        
        # 2. CAN BARI
        bar_y = 80
        pygame.draw.rect(surface, HEALTH_BAR_BG, (bar_x, bar_y, bar_w, bar_h))
        current_hp = self.game.battle_system.health
        max_hp = self.game.battle_system.max_health 
        fill_w = int((current_hp / max_hp) * bar_w)
        if fill_w > 0: pygame.draw.rect(surface, HEALTH_BAR_FILL, (bar_x, bar_y, fill_w, bar_h))
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)
        hp_text = self.game.lang['hp_bar_text']
        text_surf = self.bar_font.render(hp_text, True, WHITE)
        text_rect = text_surf.get_rect(center=(bar_x + bar_w//2, bar_y + bar_h//2))
        surface.blit(text_surf, text_rect)
        
        # 3. SANITY BARI
        sanity_y = bar_y + 40 
        pygame.draw.rect(surface, SANITY_BAR_BG, (bar_x, sanity_y, bar_w, bar_h))
        current_sanity = self.game.sanity
        max_sanity = self.game.max_sanity
        s_fill_w = int((current_sanity / max_sanity) * bar_w)
        if s_fill_w > 0: pygame.draw.rect(surface, SANITY_BAR_FILL, (bar_x, sanity_y, s_fill_w, bar_h))
        pygame.draw.rect(surface, WHITE, (bar_x, sanity_y, bar_w, bar_h), 2)
        san_text = self.game.lang['sanity_bar_text']
        text_surf = self.bar_font.render(san_text, True, WHITE)
        text_rect = text_surf.get_rect(center=(bar_x + bar_w//2, sanity_y + bar_h//2))
        surface.blit(text_surf, text_rect)

        # 4. ORBLAR
        orb_y = sanity_y + 50
        orb_radius = 15
        orb_gap = 50
        start_orb_x = center_x - ((3 * orb_radius * 2) + (2 * orb_gap)) // 2 + orb_radius
        for i in range(3):
            pos = (start_orb_x + i * (orb_radius * 2 + orb_gap), orb_y)
            if i < self.game.puzzle_stage: 
                pygame.draw.circle(surface, ACCENT_YELLOW, pos, orb_radius)
                pygame.draw.circle(surface, WHITE, pos, orb_radius + 2, 2)
            else:
                pygame.draw.circle(surface, (50, 50, 50), pos, orb_radius)
                pygame.draw.circle(surface, (100, 100, 100), pos, orb_radius, 2)

        # --- [ÖNEMLİ DÜZELTME] ÖNCE SAVAŞ SİSTEMİ ÇİZİLMELİ, SONRA GÖSTERGELER ---
        self.game.battle_system.draw(surface)

        # 5. LEVEL 4 HEDEF GÖSTERGESİ (Artık Battle System'in ÜSTÜNDE çizilecek)
        if self.game.current_level == 4 and self.game.game_mode == self.game.MODE_EXPLORE:
            target_idx = self.game.pavlov_target_idx
            color = PAVLOV_COLORS[target_idx]
            
            indicator_rect = pygame.Rect(0, 0, 120, 120)
            indicator_rect.center = (UI_PANEL_X + UI_PANEL_WIDTH//2, 400)
            
            pygame.draw.rect(surface, color, indicator_rect, border_radius=20)
            pygame.draw.rect(surface, WHITE, indicator_rect, 5, border_radius=20)
            
            # Geri sayım sırasında metin değişimi
            if self.game.puzzle_state == self.game.PUZZLE_COUNTDOWN:
                cd_text = str(self.game.countdown_val)
                font = pygame.font.Font(None, 80)
                ts = font.render(cd_text, True, WHITE)
                # Gölge
                ts_s = font.render(cd_text, True, BLACK)
                tr = ts.get_rect(center=indicator_rect.center)
                surface.blit(ts_s, (tr.x+2, tr.y+2))
                surface.blit(ts, tr)
                
                info_text = self.bar_font.render("HAZIRLAN...", True, WHITE)
            else:
                info_text = self.bar_font.render("BU RENGE BAS!", True, WHITE)
            
            ir = info_text.get_rect(center=(indicator_rect.centerx, indicator_rect.top - 20))
            surface.blit(info_text, ir)