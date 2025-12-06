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
                    'is_target': False,    
                    'is_collected': False, 
                    'is_wrong': False,
                    # Level 2 için özellikler
                    'is_trap': False, 
                })

    def reset_puzzle(self, level=1):
        """Seviyeye göre bulmacayı kur"""
        # Temizle
        for cell in self.cells:
            cell['is_target'] = False
            cell['is_collected'] = False
            cell['is_wrong'] = False
            cell['is_trap'] = False
            cell['color'] = TILE_EMPTY

        all_coords = [(c['grid_pos']) for c in self.cells]
        
        if level == 1:
            # LEVEL 1: 6 sabit hedef
            targets = random.sample(all_coords, 6)
            for cell in self.cells:
                if cell['grid_pos'] in targets:
                    cell['is_target'] = True
        
        elif level == 2:
            # LEVEL 2: Kuantum (Sürekli değişen)
            # Rastgele 6 hedef seçiyoruz ama bunlar gizli kalacak
            # Ayrıca geri kalanların bazıları "Tuzak" olacak
            targets = random.sample(all_coords, 6)
            
            for cell in self.cells:
                if cell['grid_pos'] in targets:
                    cell['is_target'] = True
                else:
                    # Hedef olmayanların %50'si tuzak olsun
                    if random.random() < 0.5:
                        cell['is_trap'] = True

    def shuffle_uncollected(self):
        """Level 2'ye özel: Toplanmamış her şeyi karıştır! (Kuantum etkisi)"""
        uncollected_cells = [c for c in self.cells if not c['is_collected']]
        
        # Mevcut durumları kaydet (kaç hedef, kaç tuzak var?)
        target_count = sum(1 for c in uncollected_cells if c['is_target'])
        trap_count = sum(1 for c in uncollected_cells if c['is_trap'])
        neutral_count = len(uncollected_cells) - target_count - trap_count
        
        # Havuzu oluştur
        pool = ['target'] * target_count + ['trap'] * trap_count + ['neutral'] * neutral_count
        random.shuffle(pool)
        
        # Hücrelere yeniden dağıt
        for i, cell in enumerate(uncollected_cells):
            state = pool[i]
            cell['is_target'] = (state == 'target')
            cell['is_trap'] = (state == 'trap')

    def update(self, player_grid_pos, show_targets=False, level=1):
        for cell in self.cells:
            fill_color = TILE_EMPTY
            border_c = TILE_BORDER
            border_w = 1
            
            if level == 1:
                # LEVEL 1 MANTIĞI
                if cell['is_collected']: fill_color = TILE_COLLECTED
                elif cell['is_wrong']: fill_color = TILE_WRONG
                elif show_targets and cell['is_target']: fill_color = TILE_TARGET
            
            elif level == 2:
                # LEVEL 2 MANTIĞI (KUANTUM)
                if cell['is_collected']: 
                    fill_color = TILE_COLLECTED
                elif cell['is_wrong']:
                    fill_color = TILE_WRONG
                elif show_targets:
                    # Gözlem yapıldığında (Shift) gerçek yüzlerini göster
                    if cell['is_target']: fill_color = TILE_QUANTUM_SAFE
                    elif cell['is_trap']: fill_color = TILE_QUANTUM_TRAP
                    else: fill_color = TILE_UNKNOWN
                else:
                    # Gözlem yoksa hepsi Kapalı Kutu
                    fill_color = TILE_UNKNOWN

            # Oyuncu üzerindeyse
            if cell['grid_pos'] == player_grid_pos:
                if not cell['is_collected'] and not cell['is_wrong']:
                    fill_color = TILE_ACTIVE
                border_c = TILE_ACTIVE_BORDER
                border_w = 3

            cell['color'] = fill_color
            cell['border_color'] = border_c
            cell['border_width'] = border_w

    def draw(self, surface):
        for cell in self.cells:
            pygame.draw.rect(surface, cell['color'], cell['rect'], border_radius=8)
            pygame.draw.rect(surface, cell['border_color'], cell['rect'], cell.get('border_width', 1), border_radius=8)