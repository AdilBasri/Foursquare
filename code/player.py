import pygame
import os
from settings import *

class YayPlayer(pygame.sprite.Sprite):
    def __init__(self, game):
        super().__init__()
        self.game = game
        
        # --- GENEL AYARLAR ---
        self.target_size = 135
        self.offsets = {'side': 25, 'up': 15, 'down': 15}
        
        self.anim_speed = 0.40
        self.move_speed = 10
        self.move_cooldown = 150
        self.last_move_time = 0
        
        self.STATUS_RIGHT = 'right'
        self.STATUS_LEFT = 'left'
        self.STATUS_UP = 'up'
        self.STATUS_DOWN = 'down'
        self.status = self.STATUS_RIGHT 
        
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.assets_dir = os.path.join(base_dir, 'assets')
        
        # --- GÖRSEL YÜKLEME ---
        def load_and_process_sheet(filename, cols, rows, limit_frames=None):
            path = os.path.join(self.assets_dir, filename)
            sheet = None
            if os.path.exists(path):
                try: sheet = pygame.image.load(path).convert_alpha()
                except: 
                    sheet = pygame.image.load(path).convert()
                    sheet.set_colorkey((223, 223, 223))
            else:
                jpg_path = path.replace('.png', '.jpg')
                if os.path.exists(jpg_path):
                    sheet = pygame.image.load(jpg_path).convert()
                    sheet.set_colorkey((223, 223, 223))
                else:
                    return [pygame.Surface((self.target_size, self.target_size))] * (limit_frames or 1)

            sheet_w = sheet.get_width()
            sheet_h = sheet.get_height()
            frame_w = sheet_w // cols
            frame_h = sheet_h // rows
            frames = []
            total_potential_frames = cols * rows
            target_count = limit_frames if limit_frames else total_potential_frames
            count = 0
            for i in range(total_potential_frames):
                if count >= target_count: break
                col = i % cols 
                row = i // cols
                if (col * frame_w < sheet_w) and (row * frame_h < sheet_h):
                    frame = sheet.subsurface((col*frame_w, row*frame_h, frame_w, frame_h))
                    scaled = pygame.transform.scale(frame, (self.target_size, self.target_size))
                    frames.append(scaled)
                    count += 1
            return frames

        # --- ANİMASYONLARI YÜKLE ---
        side_frames = load_and_process_sheet('rabbit.png', cols=3, rows=3, limit_frames=9)
        self.frames_right = side_frames
        self.frames_left = [pygame.transform.flip(f, True, False) for f in side_frames]
        self.frames_down = load_and_process_sheet('rabbit_front.png', cols=2, rows=3, limit_frames=6)
        self.frames_up = load_and_process_sheet('rabbit_back.png', cols=2, rows=3, limit_frames=6)
        
        self.animations = {
            self.STATUS_RIGHT: self.frames_right,
            self.STATUS_LEFT: self.frames_left,
            self.STATUS_UP: self.frames_up,
            self.STATUS_DOWN: self.frames_down
        }

        # --- BAŞLANGIÇ ---
        self.grid_x = 0
        self.grid_y = 0
        self.is_moving = False
        self.frame_index = 0
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect()
        self.snap_to_grid()

    def get_target_pos(self, gx, gy):
        cell_x = START_X + gx * (CELL_SIZE + GRID_GAP)
        cell_y = START_Y + gy * (CELL_SIZE + GRID_GAP)
        cell_bottom_center_x = cell_x + (CELL_SIZE // 2)
        cell_bottom_y = cell_y + CELL_SIZE 
        current_offset = self.offsets['side'] if self.status in [self.STATUS_LEFT, self.STATUS_RIGHT] else self.offsets['down']
        target_midbottom = (cell_bottom_center_x, cell_bottom_y + current_offset)
        return target_midbottom

    def snap_to_grid(self):
        target_midbottom = self.get_target_pos(self.grid_x, self.grid_y)
        self.rect.midbottom = target_midbottom
        self.pixel_x = float(self.rect.centerx)
        self.pixel_y = float(self.rect.centery)
        self.target_pixel_x = self.pixel_x
        self.target_pixel_y = self.pixel_y

    def draw_shadow(self, surface):
        shadow_width = 60
        shadow_height = 12
        current_offset = self.offsets['side'] if self.status in [self.STATUS_LEFT, self.STATUS_RIGHT] else self.offsets['down']
        shadow_y = self.rect.bottom - current_offset - 5
        shadow_rect = pygame.Rect(0, 0, shadow_width, shadow_height)
        shadow_rect.centerx = self.rect.centerx
        shadow_rect.centery = shadow_y
        shadow_surf = pygame.Surface((shadow_width, shadow_height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 120), (0, 0, shadow_width, shadow_height))
        surface.blit(shadow_surf, shadow_rect)

    def input(self):
        if self.is_moving: return
        if pygame.time.get_ticks() - self.last_move_time < self.move_cooldown: return

        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        new_status = self.status
        
        if keys[pygame.K_LEFT]: dx = -1; new_status = self.STATUS_LEFT
        elif keys[pygame.K_RIGHT]: dx = 1; new_status = self.STATUS_RIGHT
        elif keys[pygame.K_UP]: dy = -1; new_status = self.STATUS_UP
        elif keys[pygame.K_DOWN]: dy = 1; new_status = self.STATUS_DOWN

        if dx != 0 or dy != 0:
            self.status = new_status
            new_grid_x = self.grid_x + dx
            new_grid_y = self.grid_y + dy

            if 0 <= new_grid_x < GRID_SIZE and 0 <= new_grid_y < GRID_SIZE:
                self.grid_x = new_grid_x
                self.grid_y = new_grid_y
                target_midbottom = self.get_target_pos(self.grid_x, self.grid_y)
                self.target_pixel_x = target_midbottom[0]
                self.target_pixel_y = target_midbottom[1] - (self.rect.height / 2)
                self.is_moving = True
                self.frame_index = 1

    def move_smoothly(self):
        dx = self.target_pixel_x - self.pixel_x
        dy = self.target_pixel_y - self.pixel_y
        distance = (dx**2 + dy**2)**0.5

        if distance < self.move_speed:
            self.pixel_x = self.target_pixel_x
            self.pixel_y = self.target_pixel_y
            self.is_moving = False
            self.last_move_time = pygame.time.get_ticks()
            self.snap_to_grid() 
            # [DÜZELTME] Buradaki 'trigger_shake' kaldırıldı. Artık yürürken titreme yok.
        else:
            self.pixel_x += (dx / distance) * self.move_speed
            self.pixel_y += (dy / distance) * self.move_speed
            
        self.rect.centerx = int(self.pixel_x)
        self.rect.centery = int(self.pixel_y)

    def animate(self):
        current_frames = self.animations[self.status]
        if self.is_moving or (self.frame_index > 0 and self.frame_index < len(current_frames) - 0.5):
            self.frame_index += self.anim_speed
            if self.frame_index >= len(current_frames): self.frame_index = 0
            self.image = current_frames[int(self.frame_index)]
        else:
            self.image = current_frames[0]

    def update(self):
        self.input()
        if self.is_moving: self.move_smoothly()
        self.animate()