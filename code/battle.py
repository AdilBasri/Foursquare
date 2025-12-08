import pygame
import math
import random
from settings import *

class BattleSystem:
    def __init__(self, game):
        self.game = game
        self.rect = pygame.Rect(UI_PANEL_X + 20, 250, UI_PANEL_WIDTH - 40, 500)
        self.active = False
        
        self.max_health = 100.0 
        self.health = 100.0
        
        # FİZİK DEĞİŞKENLERİ
        self.ball_pos = [self.rect.centerx, self.rect.centery]
        self.ball_vel = [0, 0]
        self.ball_radius = 8
        self.gravity = 0.45 
        self.base_bounce_force = -12.5 
        
        # SLAM MEKANİĞİ
        self.slam_combo = 0 
        self.is_slamming = False
        
        # LEVEL 1: YOYO
        self.yoyo_pos = [self.rect.centerx, 0]
        self.yoyo_hits = 0
        self.MAX_HITS = 2
        self.yoyo_width = 60
        self.yoyo_height = 60
        self.yoyo_angle = 0
        self.yoyo_timer = 0
        
        # LEVEL 2: KUANTUM KUTULARI
        self.box_size = 50
        self.boxes = [] 
        self.box_timer = 0
        self.box_swap_time = 2000 
        self.trigger_hits = 0 

        # LEVEL 3: PRES MAKİNESİ
        self.pistons = [] 
        self.piston_timer = 0
        self.core_hp = 3 

    def start_battle(self):
        self.active = True
        self.health = self.max_health
        self.slam_combo = 0
        self.ball_pos = [self.rect.centerx, self.rect.bottom - 50]
        self.ball_vel = [0, -10]
        
        if self.game.current_level == 1:
            self.yoyo_pos = [self.rect.centerx, self.rect.top + 100]
            
        elif self.game.current_level == 2:
            self.trigger_hits = 0
            self.setup_quantum_boxes()
            
        elif self.game.current_level == 3:
            self.core_hp = 3
            self.pistons = []
            self.piston_timer = 0

    def setup_quantum_boxes(self):
        self.boxes = []
        x1 = self.rect.left + 50
        x2 = self.rect.right - 50 - self.box_size
        y = self.rect.top + 60
        is_first_real = random.choice([True, False])
        self.boxes.append({'rect': pygame.Rect(x1, y, self.box_size, self.box_size), 'is_real': is_first_real})
        self.boxes.append({'rect': pygame.Rect(x2, y, self.box_size, self.box_size), 'is_real': not is_first_real})

    def stop_battle(self): self.active = False

    def drain_will(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.stop_battle()
            
            if self.game.current_level == 1:
                print("Yaşama hevesi tükendi... Büyümek zorundasın.")
                self.game.trigger_cutscene()
            else:
                print("KAYBETTİN: Direnemedin.")
                self.game.game_over_reset()

    def update(self):
        if not self.active: return

        keys = pygame.key.get_pressed()
        self.ball_vel[1] += self.gravity
        
        if keys[pygame.K_DOWN]:
            self.ball_vel[1] += 0.8 
            self.is_slamming = True
        else:
            self.is_slamming = False

        if keys[pygame.K_LEFT]: self.ball_vel[0] -= 0.3
        elif keys[pygame.K_RIGHT]: self.ball_vel[0] += 0.3
        self.ball_vel[0] *= 0.96 
        
        self.ball_pos[0] += self.ball_vel[0]
        self.ball_pos[1] += self.ball_vel[1]

        # Duvarlar
        if self.ball_pos[0] < self.rect.left + self.ball_radius:
            self.ball_pos[0] = self.rect.left + self.ball_radius; self.ball_vel[0] *= -0.8
        if self.ball_pos[0] > self.rect.right - self.ball_radius:
            self.ball_pos[0] = self.rect.right - self.ball_radius; self.ball_vel[0] *= -0.8
            
        # Tavan
        if self.ball_pos[1] < self.rect.top + self.ball_radius:
            self.ball_pos[1] = self.rect.top + self.ball_radius
            self.ball_vel[1] = abs(self.ball_vel[1]) * 1.2 
            
            if self.game.current_level == 3:
                self.core_hp -= 1
                self.game.trigger_shake(10, 200)
                if self.core_hp <= 0:
                    self.stop_battle()
                    self.game.trigger_cutscene()
            else:
                self.game.trigger_shake(2, 50)

        # Zemin
        if self.ball_pos[1] > self.rect.bottom - self.ball_radius:
            self.ball_pos[1] = self.rect.bottom - self.ball_radius
            if self.is_slamming:
                self.slam_combo += 1
                multiplier = 1.0 + (self.slam_combo * 0.5)
                force = self.base_bounce_force * multiplier
                if force < -28: force = -28 
                self.ball_vel[1] = force
                self.game.trigger_shake(5 + self.slam_combo, 100)
            else:
                self.slam_combo = 0
                self.ball_vel[1] = self.base_bounce_force
            
            self.drain_will(5)

        if self.game.current_level == 1: self.update_level_1()
        elif self.game.current_level == 2: self.update_level_2()
        elif self.game.current_level == 3: self.update_level_3()

    def update_level_1(self):
        # YOYO
        self.yoyo_timer += 0.04
        self.yoyo_angle += 8 
        base_y = self.rect.top + 150 
        offset_x = math.sin(self.yoyo_timer) * 120 
        offset_y = math.cos(self.yoyo_timer * 0.7) * 180 
        self.yoyo_pos[0] = self.rect.centerx + offset_x
        self.yoyo_pos[1] = max(self.rect.top + 50, min(base_y + offset_y, self.rect.bottom - 40))

        hitbox_radius = (self.yoyo_height / 2) + 5 
        dist_x = self.ball_pos[0] - self.yoyo_pos[0]
        dist_y = self.ball_pos[1] - self.yoyo_pos[1]
        distance = math.sqrt(dist_x**2 + dist_y**2)
        
        if distance < (hitbox_radius + self.ball_radius):
            self.game.trigger_shake(15, 300)
            self.drain_will(35) 
            direction = [dist_x / distance, dist_y / distance]
            self.ball_vel[0] = direction[0] * 15
            self.ball_vel[1] = direction[1] * 15

    def update_level_2(self):
        # KUANTUM
        current_time = pygame.time.get_ticks()
        if current_time - self.box_timer > self.box_swap_time:
            self.setup_quantum_boxes()
            self.box_timer = current_time
            
        ball_rect = pygame.Rect(self.ball_pos[0]-8, self.ball_pos[1]-8, 16, 16)
        for box in self.boxes:
            if ball_rect.colliderect(box['rect']):
                self.ball_vel[1] *= -1 
                self.ball_vel[0] += random.uniform(-5, 5)
                
                if box['is_real']:
                    self.trigger_hits += 1
                    self.game.trigger_shake(5, 100)
                    self.setup_quantum_boxes() 
                    if self.trigger_hits >= 2:
                        self.stop_battle()
                        self.game.trigger_cutscene()
                else:
                    self.drain_will(20) 
                    self.game.trigger_shake(20, 300)
                    self.setup_quantum_boxes()

    def update_level_3(self):
        # PRES PİSTONLARI
        current_time = pygame.time.get_ticks()
        
        # Yeni piston oluştur
        if current_time - self.piston_timer > 1500:
            self.piston_timer = current_time
            gap_x = random.randint(self.rect.left + 20, self.rect.right - 80)
            gap_width = 70
            
            # [HIZ DÜŞÜRÜLDÜ] speed: 3 -> 2
            w1 = gap_x - self.rect.left
            if w1 > 10:
                p1 = pygame.Rect(self.rect.left, self.rect.top, w1, 40)
                self.pistons.append({'rect': p1, 'speed': 2})
                
            w2 = self.rect.right - (gap_x + gap_width)
            if w2 > 10:
                p2 = pygame.Rect(gap_x + gap_width, self.rect.top, w2, 40)
                self.pistons.append({'rect': p2, 'speed': 2})

        ball_rect = pygame.Rect(self.ball_pos[0]-8, self.ball_pos[1]-8, 16, 16)
        
        for p in self.pistons[:]:
            p['rect'].y += p['speed']
            
            if p['rect'].top > self.rect.bottom:
                self.pistons.remove(p)
                continue
            
            # Çarpışma Kontrolü
            if ball_rect.colliderect(p['rect']):
                
                # [YENİ] Üstüne Basma Kontrolü (Platforming)
                # Top aşağı düşüyorsa (vel > 0) VE Topun altı barın üstüne yakınsa
                is_landing = self.ball_vel[1] > 0 and self.ball_pos[1] < p['rect'].top + 15
                
                if is_landing:
                    # GÜVENLİ İNİŞ (Hasar Yok)
                    self.ball_pos[1] = p['rect'].top - self.ball_radius
                    self.ball_vel[1] = p['speed'] # Barla beraber in
                    self.slam_combo = 0 # Komboyu sıfırla ki zıplayabilsin
                else:
                    # EZİLME / ÇARPMA (Hasar Var)
                    self.drain_will(10) 
                    self.game.trigger_shake(5, 100)
                    self.ball_pos[1] = p['rect'].bottom + self.ball_radius + 2
                    self.ball_vel[1] = 5

    def draw(self, surface):
        pygame.draw.rect(surface, PANEL_BG, self.rect)
        pygame.draw.rect(surface, BORDER_COLOR, self.rect, 2)
        if not self.active: return

        if self.game.current_level == 1:
            pygame.draw.line(surface, (200, 200, 200), (self.rect.centerx, self.rect.top), self.yoyo_pos, 1)
            yoyo_rect = pygame.Rect(0, 0, self.yoyo_width, self.yoyo_height)
            yoyo_rect.center = (self.yoyo_pos[0], self.yoyo_pos[1])
            pygame.draw.ellipse(surface, WHITE, yoyo_rect, 3)
            shape_surf = pygame.Surface((self.yoyo_width, self.yoyo_height), pygame.SRCALPHA)
            pygame.draw.ellipse(shape_surf, (255, 215, 0, 100), (0, 0, self.yoyo_width, self.yoyo_height))
            surface.blit(shape_surf, yoyo_rect.topleft)
            inner_rect = yoyo_rect.inflate(-15, -15)
            pygame.draw.ellipse(surface, ACCENT_YELLOW, inner_rect, 2)
            
        elif self.game.current_level == 2:
            for box in self.boxes:
                if box['is_real']:
                    pygame.draw.rect(surface, (0, 255, 150), box['rect'])
                    pygame.draw.rect(surface, WHITE, box['rect'], 2)
                else:
                    s = pygame.Surface((self.box_size, self.box_size), pygame.SRCALPHA)
                    s.fill((255, 255, 255, 30))
                    surface.blit(s, box['rect'].topleft)
                    pygame.draw.rect(surface, (100, 100, 100), box['rect'], 1)
                    
        elif self.game.current_level == 3:
            for p in self.pistons:
                pygame.draw.rect(surface, (180, 60, 60), p['rect'])
                pygame.draw.rect(surface, (255, 100, 100), p['rect'], 2)
            core_rect = pygame.Rect(self.rect.centerx - 30, self.rect.top, 60, 20)
            c_color = (0, 255, 0) if self.core_hp > 1 else (255, 0, 0)
            pygame.draw.rect(surface, c_color, core_rect)
            pygame.draw.rect(surface, WHITE, core_rect, 2)

        pygame.draw.circle(surface, WHITE, (int(self.ball_pos[0]), int(self.ball_pos[1])), self.ball_radius)