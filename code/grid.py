import pygame
import random
from settings import *

class Grid:
    def __init__(self):
        self.cells = []
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = START_X + col * (CELL_SIZE + GRID_GAP)
                y = START_Y + row * (CELL_SIZE + GRID_GAP)
                
                self.cells.append({
                    'rect': pygame.Rect(x, y, CELL_SIZE, CELL_SIZE),
                    'grid_pos': (col, row),
                    'color': TILE_EMPTY,
                    'border_color': TILE_BORDER,
                    'border_width': 1,     # [DÜZELTME] Varsayılan değer eklendi
                    'is_target': False,    
                    'is_collected': False, 
                    'is_wrong': False,     
                    'is_safe': False,      
                    'pavlov_color_idx': 0  
                })

        self.safe_columns = [0, 1, 2, 3, 4, 5] 
        self.pattern_offset = 0
        
        # Level 4 için başlangıç
        self.shuffle_pavlov_colors()

    def reset_puzzle(self, level):
        """Tüm grid durumunu sıfırla"""
        for cell in self.cells:
            cell['is_target'] = False
            cell['is_collected'] = False
            cell['is_wrong'] = False
            cell['is_trap'] = False
            cell['is_safe'] = False
            cell['color'] = TILE_EMPTY
            cell['border_color'] = TILE_BORDER
            cell['border_width'] = 1 # [DÜZELTME] Resetlenirken de varsayılana dön
        
        all_coords = [(c['grid_pos']) for c in self.cells]

        if level == 1:
            targets = random.sample(all_coords, 6)
            for cell in self.cells:
                if cell['grid_pos'] in targets: cell['is_target'] = True
        
        elif level == 2:
            targets = random.sample(all_coords, 6)
            for cell in self.cells:
                if cell['grid_pos'] in targets: cell['is_target'] = True
                else:
                    if random.random() < 0.5: cell['is_trap'] = True
        
        elif level == 3:
            self.pattern_offset = 0
            self.apply_survival_pattern()
        
        elif level == 4:
            self.shuffle_pavlov_colors()
            
    def shuffle_pavlov_colors(self):
        for cell in self.cells:
            cell['pavlov_color_idx'] = random.randint(0, len(PAVLOV_COLORS) - 1)

    def apply_survival_pattern(self):
        for cell in self.cells:
            col, row = cell['grid_pos']
            effective_shift = (row - self.pattern_offset) % GRID_SIZE
            pattern_val = (col - effective_shift) % 6
            # YYXYYX Deseni
            if pattern_val in [0, 1, 3, 4]:
                cell['is_safe'] = True
            else:
                cell['is_safe'] = False

    def shift_pattern(self):
        self.pattern_offset += 1 
        self.apply_survival_pattern()

    def shuffle_uncollected(self):
        uncollected_cells = [c for c in self.cells if not c['is_collected']]
        target_count = sum(1 for c in uncollected_cells if c['is_target'])
        trap_count = sum(1 for c in uncollected_cells if c['is_trap'])
        neutral_count = len(uncollected_cells) - target_count - trap_count
        pool = ['target'] * target_count + ['trap'] * trap_count + ['neutral'] * neutral_count
        random.shuffle(pool)
        for i, cell in enumerate(uncollected_cells):
            state = pool[i]
            cell['is_target'] = (state == 'target')
            cell['is_trap'] = (state == 'trap')

    def get_cell_center(self, grid_pos):
        for cell in self.cells:
            if cell['grid_pos'] == grid_pos:
                return cell['rect'].center
        return None

    def update(self, player_grid_pos, show_targets=False, level=1):
        for cell in self.cells:
            fill_color = TILE_EMPTY
            border_c = TILE_BORDER
            border_w = 1
            
            # 1. Renk Belirleme
            if level == 1:
                if cell['is_collected']: fill_color = TILE_COLLECTED
                elif cell['is_wrong']: fill_color = TILE_WRONG
                elif show_targets and cell['is_target']: fill_color = TILE_TARGET
            
            elif level == 2:
                if cell['is_collected']: fill_color = TILE_COLLECTED
                elif cell['is_wrong']: fill_color = TILE_WRONG
                elif show_targets:
                    if cell['is_target']: fill_color = TILE_QUANTUM_SAFE
                    elif cell['is_trap']: fill_color = TILE_QUANTUM_TRAP
                    else: fill_color = TILE_UNKNOWN
                else: fill_color = TILE_UNKNOWN
            
            elif level == 3:
                if cell['is_safe']: fill_color = TILE_SAFE_ZONE 
                else: fill_color = TILE_LAVA 
                if cell['grid_pos'] == player_grid_pos and not cell['is_safe']:
                    border_c = (255, 255, 255); border_w = 5

            elif level == 4:
                fill_color = PAVLOV_COLORS[cell['pavlov_color_idx']]

            # 2. Oyuncu Highlight
            if cell['grid_pos'] == player_grid_pos:
                if level != 3 and level != 4:
                    if not cell['is_collected'] and not cell['is_wrong']:
                        fill_color = TILE_ACTIVE
                
                # Level 4'te sadece çerçeve yanar, renk değişmez
                if level == 4:
                    border_c = (255, 255, 255)
                    border_w = 3
                else:
                    if level != 3: # Level 3'te border uyarısı yukarıda yapıldı
                        border_c = TILE_ACTIVE_BORDER
                        border_w = 3

            cell['color'] = fill_color
            cell['border_color'] = border_c
            cell['border_width'] = border_w

    def draw(self, surface):
        for cell in self.cells:
            pygame.draw.rect(surface, cell['color'], cell['rect'], border_radius=8)
            # [DÜZELTME] .get() kullanarak hata almasını engelledik
            b_width = cell.get('border_width', 1) 
            pygame.draw.rect(surface, cell['border_color'], cell['rect'], b_width, border_radius=8)