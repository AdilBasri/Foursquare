import pygame

# --- EKRAN ---
WIDTH = 1200 
HEIGHT = 800
FPS = 60
TITLE = "Foursquare"

# Izgara
GRID_SIZE = 6
CELL_SIZE = 90
GRID_GAP = 8 
GRID_WIDTH = (CELL_SIZE * GRID_SIZE) + (GRID_GAP * (GRID_SIZE - 1))
GRID_HEIGHT = (CELL_SIZE * GRID_SIZE) + (GRID_GAP * (GRID_SIZE - 1))

START_X = (800 - GRID_WIDTH) // 2
START_Y = (HEIGHT - GRID_HEIGHT) // 2

# Sağ Panel
UI_PANEL_X = 800
UI_PANEL_WIDTH = 400
BATTLE_AREA_HEIGHT = 400

# --- RENKLER ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRID_COLOR = (40, 40, 40)

# Atmosfer
BG_COLOR = (20, 22, 26)
TILE_EMPTY = (35, 38, 45)
TILE_BORDER = (60, 65, 75)
TILE_ACTIVE = (55, 60, 70) 
TILE_ACTIVE_BORDER = (255, 215, 0)

# Bulmaca Renkleri
TILE_TARGET = (0, 150, 255)    
TILE_COLLECTED = (50, 200, 100)
TILE_WRONG = (200, 50, 50)     

# Level 2 (Kuantum)
TILE_UNKNOWN = (80, 80, 90)     
TILE_QUANTUM_SAFE = (0, 255, 150) 
TILE_QUANTUM_TRAP = (255, 0, 100) 

# Level 3 (Konformizm)
TILE_LAVA = (200, 50, 50)       
TILE_SAFE_ZONE = (100, 200, 255)
SURVIVAL_SPEED = 800            

# UI
PANEL_BG = (15, 17, 20)
TEXT_COLOR = (240, 240, 240)
ACCENT_YELLOW = (255, 215, 0)
BUTTON_HOVER_COLOR = (70, 70, 80)

# Barlar
HEALTH_BAR_BG = (40, 10, 10)
HEALTH_BAR_FILL = (200, 60, 60)
SANITY_BAR_BG = (10, 10, 40)      
SANITY_BAR_FILL = (60, 100, 220)  
BORDER_COLOR = (200, 200, 200)

# Oynanış
SANITY_COST = 25      
REVEAL_DURATION = 2000 

# --- DİL ---
LANGUAGES = {
    'tr': {
        'title': 'FOURSQUARE',
        'start': 'BAŞLA',
        'settings': 'AYARLAR',
        'quit': 'ÇIKIŞ',
        'back': 'GERİ',
        'fullscreen': 'TAM EKRAN: ',
        'language': 'DİL: TÜRKÇE',
        'on': 'AÇIK',
        'off': 'KAPALI',
        
        # BÖLÜM İSİMLERİ
        'level_1_name': 'BÖLÜM 1: ÇOCUKLAR',
        'level_2_name': "BÖLÜM 2: SCHRÖDINGER'İN KEDİSİ",
        'level_3_name': "BÖLÜM 3: KONFORMİZM", # [YENİ]
        
        'hp_bar_text': 'YAŞAMA HEVESİ',
        'sanity_bar_text': 'AKIL SAĞLIĞI',
        'intro_text': ["Başlangıçta sadece kareler vardı...", "Yolunu bul..."],
        
        # Cutscene 1 (Çocuk)
        'scene_sad': "Karelerin içine doğduk... Sınırları onlar çizdi, bize sadece uymak düştü. Masumiyetimiz, bu keskin kenarlarda yontuldu...",
        'scene_angry': "Ama artık yeter! Neden ben? Neden biz? Bu düzeni kim kurdu? Parçalanmalı... Her şey parçalanmalı!",
        'choice_take': 'SAHİP OLDUKLARINI AL',
        'choice_forgive': 'AFFET',
        'result_take': "Varlığı silindi. Hatıraları, rüzgardaki toz zerrecikleri gibi dağıldı. Sadece sessizlik kaldı.",
        'result_forgive': "Öfkesi dindi ama izleri kaldı. Bir heykel gibi donuk, sonsuz bir bekleyişe hapsoldu.",
        
        # Cutscene 2 (Kedi)
        'cat_sad': "Bir kutunun içindeyim. Dışarıda mıyım, içeride mi? Canlı mıyım, ölü mü? Biri bakmadığı sürece ben kimim?",
        'cat_angry': "Bu belirsizlikten nefret ediyorum! İhtimaller denizi beni boğuyor! Ya var olayım ya da yok olayım!",
        'choice_open': 'KUTUYU AÇ',
        'choice_close': 'KAPALI TUT',
        'result_open': "Gerçeklik çöktü. Belirsizlik bitti ama büyü de bozuldu. Artık sadece sıradan bir kedi.",
        'result_close': "Sonsuz potansiyel korundu. O hem her şey, hem de hiçbir şey olarak kaldı.",
        
        # Cutscene 3 (Konformizm - Placeholder)
        'level3_sad': "Herkes aynı yöne gidiyor... Durursam ezilirim. Sürüden ayrılanı kurt kapar diyorlar.",
        'level3_angry': "Ama bu yol benim yolum değil! Neden başkalarının ayak izlerine basmak zorundayım?",
        'choice_rebel': 'İSYAN ET',
        'choice_obey': 'UYUM SAĞLA',
        'result_rebel': "Zincirlerini kırdı ama yalnız kaldı. Özgürlüğün bedeli ağır bir sessizlikti.",
        'result_obey': "Kalabalığın içinde kayboldu. Artık güvende ama kendisi değil.",
        
        'btn_continue': "Devam etmek için tıkla >>",
        'btn_next_level': "Diğer Bölüme Geç >>"
    },
    'en': {
        'title': 'FOURSQUARE',
        'start': 'START',
        'settings': 'SETTINGS',
        'quit': 'QUIT',
        'back': 'BACK',
        'fullscreen': 'FULLSCREEN: ',
        'language': 'LANGUAGE: ENGLISH',
        'on': 'ON',
        'off': 'OFF',
        'level_1_name': 'LEVEL 1: KIDS',
        'level_2_name': "LEVEL 2: SCHRÖDINGER'S CAT",
        'level_3_name': "LEVEL 3: CONFORMISM",
        'hp_bar_text': 'WILL TO LIVE',
        'sanity_bar_text': 'SANITY',
        'intro_text': ["In the beginning...", "Find your way..."],
        'scene_sad': "...", 'scene_angry': "...",
        'cat_sad': "...", 'cat_angry': "...",
        'choice_take': 'TAKE', 'choice_forgive': 'FORGIVE',
        'choice_open': 'OPEN', 'choice_close': 'CLOSE',
        'choice_rebel': 'REBEL', 'choice_obey': 'OBEY',
        'result_take': "...", 'result_forgive': "...",
        'result_open': "...", 'result_close': "...",
        'result_rebel': "...", 'result_obey': "...",
        'level3_sad': "...", 'level3_angry': "...",
        'btn_continue': "Continue >>",
        'btn_next_level': "Next Level >>"
    }
}