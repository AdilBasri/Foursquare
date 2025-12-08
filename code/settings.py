import pygame

# --- EKRAN AYARLARI ---
WIDTH = 1200 
HEIGHT = 800
FPS = 60
TITLE = "Foursquare"

# --- IZGARA (GRID) ---
GRID_SIZE = 6
CELL_SIZE = 90
GRID_GAP = 8 
GRID_WIDTH = (CELL_SIZE * GRID_SIZE) + (GRID_GAP * (GRID_SIZE - 1))
GRID_HEIGHT = (CELL_SIZE * GRID_SIZE) + (GRID_GAP * (GRID_SIZE - 1))

START_X = (800 - GRID_WIDTH) // 2
START_Y = (HEIGHT - GRID_HEIGHT) // 2

# --- SAĞ PANEL (UI) ---
UI_PANEL_X = 800
UI_PANEL_WIDTH = 400
BATTLE_AREA_HEIGHT = 400

# --- RENKLER ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRID_COLOR = (40, 40, 40)

# Menü Renkleri
LOCKED_COLOR = (50, 50, 50) 
UNLOCKED_COLOR = (0, 150, 255) 

# Atmosfer
BG_COLOR = (20, 22, 26)
TILE_EMPTY = (35, 38, 45)
TILE_BORDER = (60, 65, 75)
TILE_ACTIVE = (55, 60, 70) 
TILE_ACTIVE_BORDER = (255, 215, 0)

# Level 1 Renkleri
TILE_TARGET = (0, 150, 255)    
TILE_COLLECTED = (50, 200, 100)
TILE_WRONG = (200, 50, 50)     
TILE_WAITING = (100, 100, 100)

# Level 2 (Kuantum) Renkleri
TILE_UNKNOWN = (80, 80, 90)     
TILE_QUANTUM_SAFE = (0, 255, 150) 
TILE_QUANTUM_TRAP = (255, 0, 100) 

# Level 3 (Konformizm) Renkleri
TILE_LAVA = (200, 50, 50)       
TILE_SAFE_ZONE = (100, 200, 255)
SURVIVAL_SPEED = 800            

# Level 4 (Şartlanma) Renkleri
PAVLOV_COLORS = [
    (200, 50, 50),   # Kırmızı
    (50, 200, 50),   # Yeşil
    (50, 50, 200),   # Mavi
    (200, 200, 50)   # Sarı
]

# UI Renkleri
PANEL_BG = (15, 17, 20)
TEXT_COLOR = (240, 240, 240)
ACCENT_YELLOW = (255, 215, 0)
BUTTON_HOVER_COLOR = (70, 70, 80)

# Bar Renkleri
HEALTH_BAR_BG = (40, 10, 10)
HEALTH_BAR_FILL = (200, 60, 60)
SANITY_BAR_BG = (10, 10, 40)      
SANITY_BAR_FILL = (60, 100, 220)  
BORDER_COLOR = (200, 200, 200)

# --- OYNANIŞ AYARLARI ---
SANITY_COST = 25      
REVEAL_DURATION = 2000 

# --- DİL VE METİNLER ---
LANGUAGES = {
    'tr': {
        # MENÜ
        'title': 'FOURSQUARE',
        'start': 'BAŞLA',
        'levels': 'BÖLÜMLER',
        'settings': 'AYARLAR',
        'quit': 'ÇIKIŞ',
        'back': 'GERİ',
        'next_page': 'İLERİ >',
        'prev_page': '< GERİ',
        'locked': 'KİLİTLİ',
        'page': 'SAYFA',
        'fullscreen': 'TAM EKRAN: ',
        'language': 'DİL: TÜRKÇE',
        'on': 'AÇIK',
        'off': 'KAPALI',
        
        # BÖLÜM İSİMLERİ
        'level_1_name': 'BÖLÜM 1: ÇOCUKLAR',
        'level_2_name': "BÖLÜM 2: SCHRÖDINGER'İN KEDİSİ",
        'level_3_name': "BÖLÜM 3: KONFORMİZM",
        'level_4_name': "BÖLÜM 4: ŞARTLANMA",
        
        # BARLAR VE HINTS
        'hp_bar_text': 'YAŞAMA HEVESİ',
        'sanity_bar_text': 'AKIL SAĞLIĞI',
        'intro_text': ["Başlangıçta sadece kareler vardı...", "Yolunu bul..."],
        'pavlov_target_text': 'HEDEF RENK: ',
        
        # --- CUTSCENE METİNLERİ ---
        
        # Level 1 (Çocuk)
        'scene_sad': "Karelerin içine doğduk... Sınırları onlar çizdi, bize sadece uymak düştü. Masumiyetimiz, bu keskin kenarlarda yontuldu...",
        'scene_angry': "Ama artık yeter! Neden ben? Neden biz? Bu düzeni kim kurdu? Parçalanmalı... Her şey parçalanmalı!",
        'choice_take': 'SAHİP OLDUKLARINI AL',
        'choice_forgive': 'AFFET',
        'result_take': "Varlığı silindi. Hatıraları, rüzgardaki toz zerrecikleri gibi dağıldı. Sadece sessizlik kaldı.",
        'result_forgive': "Öfkesi dindi ama izleri kaldı. Bir heykel gibi donuk, sonsuz bir bekleyişe hapsoldu.",
        
        # Level 2 (Kedi)
        'cat_sad': "Bir kutunun içindeyim. Dışarıda mıyım, içeride mi? Canlı mıyım, ölü mü? Biri bakmadığı sürece ben kimim?",
        'cat_angry': "Bu belirsizlikten nefret ediyorum! İhtimaller denizi beni boğuyor! Ya var olayım ya da yok olayım!",
        'choice_open': 'KUTUYU AÇ',
        'choice_close': 'KAPALI TUT',
        'result_open': "Gerçeklik çöktü. Belirsizlik bitti ama büyü de bozuldu. Artık sadece sıradan bir kedi.",
        'result_close': "Sonsuz potansiyel korundu. O hem her şey, hem de hiçbir şey olarak kaldı.",
        
        # Level 3 (Kurt - Konformizm)
        'level3_sad': "Herkes aynı yöne gidiyor... Durursam ezilirim. Sürüden ayrılanı kurt kapar diyorlar.",
        'level3_angry': "Ama bu yol benim yolum değil! Neden başkalarının ayak izlerine basmak zorundayım?",
        'choice_rebel': 'İSYAN ET',
        'choice_obey': 'UYUM SAĞLA',
        'result_rebel': "Zincirlerini kırdı ama yalnız kaldı. Özgürlüğün bedeli ağır bir sessizlikti.",
        'result_obey': "Kalabalığın içinde kayboldu. Artık güvende ama kendisi değil.",
        
        # Level 4 (Köpek - Şartlanma)
        'dog_sad': "Bir ses duydum ve itaat ettim. Kuyruğumu salladım, ödülümü bekledim. İradem nerede?",
        'dog_angry': "O çan artık benim sahibim değil! Salya akıtmayı reddediyorum! Zincirleri kıracağım!",
        'choice_break': 'ZİNCİRLERİ KIR',
        'choice_stay': 'BEKLE',
        'result_break': "Özgürlüğe koştu, ama aç kaldı. Yine de kendi efendisi oldu.",
        'result_stay': "Güvenli bir hayatı seçti. Karnı tok ama ruhu tutsak.",
        
        # Navigasyon
        'btn_continue': "Devam etmek için tıkla >>",
        'btn_next_level': "Diğer Bölüme Geç >>"
    },
    'en': {
        # MENU
        'title': 'FOURSQUARE',
        'start': 'START',
        'levels': 'LEVELS',
        'settings': 'SETTINGS',
        'quit': 'QUIT',
        'back': 'BACK',
        'next_page': 'NEXT >',
        'prev_page': '< PREV',
        'locked': 'LOCKED',
        'page': 'PAGE',
        'fullscreen': 'FULLSCREEN: ',
        'language': 'LANGUAGE: ENGLISH',
        'on': 'ON',
        'off': 'OFF',
        
        # LEVEL NAMES
        'level_1_name': 'LEVEL 1: KIDS',
        'level_2_name': "LEVEL 2: SCHRÖDINGER'S CAT",
        'level_3_name': "LEVEL 3: CONFORMISM",
        'level_4_name': "LEVEL 4: CONDITIONING",
        
        # BARS & HINTS
        'hp_bar_text': 'WILL TO LIVE',
        'sanity_bar_text': 'SANITY',
        'intro_text': ["In the beginning...", "Find your way..."],
        'pavlov_target_text': 'TARGET COLOR: ',
        
        # CUTSCENES
        'scene_sad': "We were born into squares... They drew the borders...",
        'scene_angry': "But enough! Why me? Who built this order?...",
        'choice_take': 'TAKE EVERYTHING',
        'choice_forgive': 'FORGIVE',
        'result_take': "His existence was erased...",
        'result_forgive': "His anger subsided...",
        
        'cat_sad': "I am in a box. Am I alive or dead?...",
        'cat_angry': "I hate this uncertainty!...",
        'choice_open': 'OPEN BOX',
        'choice_close': 'KEEP CLOSED',
        'result_open': "Reality collapsed...",
        'result_close': "Infinite potential preserved...",
        
        'level3_sad': "Everyone goes the same way...",
        'level3_angry': "But this is not my path!...",
        'choice_rebel': 'REBEL',
        'choice_obey': 'OBEY',
        'result_rebel': "He broke his chains...",
        'result_obey': "Lost in the crowd...",
        
        'dog_sad': "I heard a sound and obeyed...",
        'dog_angry': "That bell is not my master anymore!...",
        'choice_break': 'BREAK CHAINS',
        'choice_stay': 'STAY',
        'result_break': "Ran to freedom...",
        'result_stay': "Chose a safe life...",
        
        'btn_continue': "Click to continue >>",
        'btn_next_level': "Next Level >>"
    }
}