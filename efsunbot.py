# -*- coding: utf-8 -*-
# Importieren der benötigten Bibliotheken für GUI, Bildverarbeitung und System-Funktionen
import sys, os, time, json, re, pyautogui, cv2, numpy as np, requests
from PyQt5.QtWidgets import *  # GUI-Widgets für die Benutzeroberfläche
from PyQt5.QtCore import *     # Kern-Funktionen von PyQt5 (Threads, Signale)
from PyQt5.QtGui import *      # GUI-Grafik-Funktionen (Icons, Bilder)
from PyQt5.QtWidgets import QShortcut  # Tastenkürzel-Funktionalität
from PyQt5.QtGui import QKeySequence    # Tastenkombinationen definieren
from PIL import Image, ImageGrab        # Bildverarbeitung und Screenshot-Funktionen
from typing import List, Tuple, Optional # Type-Hints für bessere Code-Dokumentation
import uuid  # Eindeutige Identifier generieren

# =================================================================================
# KONFIGURATION & KONSTANTEN
# =================================================================================
CONFIG_FILE = "user_config.json"  # Dateiname für Benutzerkonfiguration
IMG_DIR = "bilder"                 # Verzeichnis für Bilddateien
EFSUN_FILE = "Efsun.txt"          # Datei mit Verzauberungsdaten
VERSION = "3.1.0"                 # Aktuelle Version der Anwendung

# =================================================================================
# TESSERACT INSTALLATION PRÜFUNG
# =================================================================================
TESSERACT_INSTALLED = True  # Flag für Tesseract-Installation
try:
    import pytesseract  # OCR-Bibliothek importieren
    # Explizit den Tesseract-Befehlspfad setzen
    tesseract_cmd_path = os.path.join(os.getcwd(), 'Tesseract-OCR', 'tesseract.exe')
    if os.path.exists(tesseract_cmd_path):
        # Lokale Tesseract-Installation im Projektverzeichnis verwenden
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd_path
    else:
        # Fallback für Standardinstallation (falls nicht im Projektverzeichnis gefunden)
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

    # TESSDATA_PREFIX auf das tessdata-Verzeichnis im Projekt setzen
    tessdata_dir = os.path.join(os.getcwd(), 'Tesseract-OCR', 'tessdata')
    if os.path.exists(tessdata_dir):
        os.environ['TESSDATA_PREFIX'] = tessdata_dir
    
    # Tesseract-Version prüfen um sicherzustellen, dass es funktioniert
    pytesseract.get_tesseract_version()
except Exception as e:
    TESSERACT_INSTALLED = False  # Installation fehlgeschlagen
    print(f"Tesseract-Installationsprüfung fehlgeschlagen: {e}")  # Fehler für Debugging ausgeben

# =================================================================================
# SPRACHUNTERSTÜTZUNG (TR & DE)
# =================================================================================
# Wörterbuch mit Übersetzungen für Türkisch und Deutsch
LANGUAGES = {
    "tr": {  # Türkische Übersetzungen
        "app_title": "EfsunBot",
        "login_title": "Giriş Yap",
        "discord_id": "Discord ID",
        "api_key": "API Anahtarı",
        "login_button": "Giriş Yap",
        "select_language": "Dil:",
        "loading_profile": "Yükleniyor...",
        "remember_me": "Beni Hatırla",
        "login_error_title": "Giriş Hatası",
        "login_error_message": "Kullanıcı doğrulanamadı! Lütfen API Anahtarınızı kontrol ediniz.",
        "main_panel_title": "EfsunBot Kontrol Paneli",
        "weapon_selection": "Hedef Silah:",
        "enchant_selection_ocr": "İstenen Efsunlar (CTRL ile çoklu seç):",
        "start_button": "Başlat",
        "stop_button": "Durdur",
        "log_title": "İşlem Kayıtları",
        "test_ocr_button": "OCR Test",
        "warn_no_enchants": "Lütfen durdurulacak en az bir efsun seçin.",
        "err_file_not_found": "dosyası bulunamadı.",
        "err_tesseract_critical": "Kritik Hata: Tesseract OCR bulunamadı!",
        "err_tesseract_detail": "Programın çalışması için Tesseract'ın sisteminize kurulu olması ve PATH'e eklenmiş olması gerekmektedir. Lütfen Tesseract'ı kurup tekrar deneyin.",
        "log_bot_starting": "Bot başlatılıyor...",
        "log_bot_stopped_manual": "Bot manuel olarak durduruluyor...",
        "log_thread_finished": "Bot iş parçacığı sonlandı.",
        "log_found_enchants_ocr": "OCR ile bulundu:",
        "log_stopping_bot": "Bot durduruluyor.",
        "log_no_item_tooltip": "İtem açıklaması bulunamadı, OCR yapılamadı.",
        "log_ocr_error": "OCR Hatası:",
        "log_no_enchant_found": "Efsun nesnesi yok, marketten alınıyor...",
        "log_opening_packet": "Paket açılıyor...",
        "log_applying_enchant": "Efsun silaha uygulanıyor...",
        "log_security_block_ocr": "Güvenlik (OCR): İstenen efsun zaten ekranda.",
        "log_throwing_enchant": "Efsun yere atılıyor...",
        "log_throwing_to_trash": "Efsun çöp kutusuna atılıyor...",
        "log_confirming_trash": "Çöp onaylanıyor...",
        "ocr_test_title": "OCR Test Sonucu",
        "ocr_test_fail": "Test için 'silah_aciklama.PNG' ekranda bulunamadı.",
        "ocr_test_log_start": "OCR Testi başlatılıyor...",
        "ocr_test_log_result": "OCR Test Sonucu:",
        "ocr_test_log_error": "OCR Testi sırasında hata:",
        "ocr_test_dialog_text": "<b>Okunan Metin:</b><br><pre>{text}</pre><br><i>(Ekran görüntüsü 'temp_ocr_capture.png' olarak kaydedildi.)</i>",
        "ocr_no_text_found": "Metin bulunamadı veya okunamadı."
    },
    "de": {  # Deutsche Übersetzungen
        "app_title": "EfsunBot",
        "login_title": "Anmelden",
        "discord_id": "Discord ID",
        "api_key": "API-Schlüssel",
        "login_button": "Anmelden",
        "select_language": "Sprache:",
        "loading_profile": "Wird geladen...",
        "remember_me": "Angemeldet bleiben",
        "login_error_title": "Anmeldefehler",
        "login_error_message": "Benutzer konnte nicht authentifiziert werden! Bitte überprüfen Sie Ihren API-Schlüssel.",
        "main_panel_title": "EfsunBot Steuerpult",
        "weapon_selection": "Zielwaffe:",
        "enchant_selection_ocr": "Gewünschte Verzauberungen (Mehrfachauswahl mit STRG):",
        "start_button": "Starten",
        "stop_button": "Stoppen",
        "log_title": "Protokolle",
        "test_ocr_button": "OCR Test",
        "warn_no_enchants": "Bitte wählen Sie mindestens eine Verzauberung zum Stoppen aus.",
        "err_file_not_found": "Datei nicht gefunden.",
        "err_tesseract_critical": "Kritischer Fehler: Tesseract OCR nicht gefunden!",
        "err_tesseract_detail": "Tesseract muss auf Ihrem System installiert und zum PATH hinzugefügt werden, damit das Programm funktioniert. Bitte installieren Sie Tesseract und versuchen Sie es erneut.",
        "log_bot_starting": "Bot wird gestartet...",
        "log_bot_stopped_manual": "Bot wird manuell gestoppt...",
        "log_thread_finished": "Bot-Thread beendet.",
        "log_found_enchants_ocr": "Gefunden mit OCR:",
        "log_stopping_bot": "Bot wird gestoppt.",
        "log_no_item_tooltip": "Gegenstandsbeschreibung nicht gefunden, OCR konnte nicht durchgeführt werden.",
        "log_ocr_error": "OCR Fehler:",
        "log_no_enchant_found": "Kein Verzauberungsobjekt gefunden, wird vom Markt geholt...",
        "log_opening_packet": "Paket wird geöffnet...",
        "log_applying_enchant": "Verzauberung wird auf die Waffe angewendet...",
        "log_security_block_ocr": "Sicherheit (OCR): Die gewünschte Verzauberung ist bereits auf dem Bildschirm.",
        "log_throwing_enchant": "Verzauberung wird weggeworfen...",
        "log_throwing_to_trash": "Verzauberung wird in den Mülleimer geworfen...",
        "log_confirming_trash": "Mülleimer wird bestätigt...",
        "ocr_test_title": "OCR Testergebnis",
        "ocr_test_fail": "'silah_aciklama.PNG' für den Test nicht auf dem Bildschirm gefunden.",
        "ocr_test_log_start": "OCR Test wird gestartet...",
        "ocr_test_log_result": "OCR Testergebnis:",
        "ocr_test_log_error": "Fehler während des OCR Tests:",
        "ocr_test_dialog_text": "<b>Gelesener Text:</b><br><pre>{text}</pre><br><i>(Screenshot wurde als 'temp_ocr_capture.png' gespeichert.)</i>",
        "ocr_no_text_found": "Kein Text gefunden oder lesbar."
    }
}

# =================================================================================
# MODERNES THEME & STYLE SYSTEM (Catppuccin Mocha Inspiriert)
# =================================================================================
class ModernColors:
    """Farbpalette basierend auf Catppuccin Mocha Theme für moderne Benutzeroberfläche"""
    # Catppuccin Mocha Palette - Grundfarben
    ROSEWATER = "#F5E0DC"  # Zarte Rosa-Farbe
    FLAMINGO = "#F2CDCD"   # Flamingo-Rosa
    PINK = "#F5C2E7"       # Pink-Ton
    MAUVE = "#CBA6F7"      # Mauve-Lila
    RED = "#F38BA8"        # Rot für Fehlermeldungen
    MAROON = "#EBA0AC"     # Kastanienrot
    PEACH = "#FAB387"      # Pfirsich-Orange
    YELLOW = "#F9E2AF"     # Gelb für Warnungen
    GREEN = "#A6E3A1"      # Grün für Erfolg
    TEAL = "#94E2D5"       # Türkis
    SKY = "#89DCEB"        # Himmelblau
    SAPPHIRE = "#74C7EC"   # Saphirblau
    BLUE = "#89B4FA"       # Primärblau
    LAVENDER = "#B4BEFE"   # Lavendel
    TEXT_PRIMARY = "#CDD6F4"    # Haupttext-Farbe
    TEXT_SECONDARY = "#BAC2DE"  # Sekundärtext-Farbe
    TEXT_MUTED = "#6C7086"      # Gedämpfte Text-Farbe
    SURFACE_0 = "#313244"       # Oberflächenfarbe 0
    SURFACE_1 = "#45475A"       # Oberflächenfarbe 1
    SURFACE_2 = "#585B70"       # Oberflächenfarbe 2
    BASE = "#1E1E2E"           # Basis-Hintergrundfarbe
    MANTLE = "#181825"         # Mantel-Farbe
    CRUST = "#11111B"          # Kruste-Farbe (dunkelstes Element)

    # Benutzerdefinierte abgeleitete Farben für UI-Elemente
    BG_DARK_START = CRUST      # Dunkler Gradient-Start
    BG_DARK_END = MANTLE       # Dunkler Gradient-Ende
    BG_CARD = SURFACE_0        # Karten-Hintergrund
    BG_SURFACE = SURFACE_1     # Oberflächen-Hintergrund

    PRIMARY_BUTTON = BLUE              # Primäre Schaltflächen-Farbe
    PRIMARY_BUTTON_HOVER = SAPPHIRE    # Hover-Zustand für primäre Schaltflächen
    PRIMARY_BUTTON_PRESSED = BLUE      # Gedrückter Zustand (gleich für subtilen Effekt)

    DANGER_BUTTON = RED                # Gefahr-Schaltflächen-Farbe
    DANGER_BUTTON_HOVER = MAROON       # Hover-Zustand für Gefahr-Schaltflächen
    DANGER_BUTTON_PRESSED = RED        # Gedrückter Zustand (gleich für subtilen Effekt)

    BORDER_DEFAULT = SURFACE_2         # Standard-Rahmenfarbe
    BORDER_FOCUS = BLUE               # Fokus-Rahmenfarbe
    BORDER_HOVER = SAPPHIRE           # Hover-Rahmenfarbe

class ModernStyles:
    """CSS-Stil-Definitionen für moderne UI-Komponenten"""
    
    @staticmethod
    def get_main_window_style():
        """Gibt den CSS-Stil für das Hauptfenster zurück"""
        return f"""
            QMainWindow, QDialog {{
                background-color: {ModernColors.BG_DARK_END};
                border-radius: 15px;
            }}
        """

    @staticmethod
    def get_modern_button_style(style_type="primary"):
        """
        Gibt den CSS-Stil für moderne Schaltflächen zurück
        Args:
            style_type: "primary" für normale Schaltflächen, "danger" für Gefahr-Schaltflächen
        """
        if style_type == "danger":
            # Gefahr-Schaltflächen (rot) für wichtige/destruktive Aktionen
            bg, hover, pressed = ModernColors.DANGER_BUTTON, ModernColors.DANGER_BUTTON_HOVER, ModernColors.DANGER_BUTTON_PRESSED
        else:
            # Primäre Schaltflächen (blau) für normale Aktionen
            bg, hover, pressed = ModernColors.PRIMARY_BUTTON, ModernColors.PRIMARY_BUTTON_HOVER, ModernColors.PRIMARY_BUTTON_PRESSED

        return f"""
            QPushButton {{
                background-color: {bg};
                color: {ModernColors.TEXT_PRIMARY};
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: 700;
                font-size: 11pt;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
            }}
            QPushButton:hover {{
                background-color: {hover};
                box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3);
            }}
            QPushButton:pressed {{
                background-color: {pressed};
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }}
            QPushButton:disabled {{
                background-color: {ModernColors.SURFACE_2};
                color: {ModernColors.TEXT_MUTED};
                box-shadow: none;
            }}
        """

    @staticmethod
    def get_modern_input_style():
        """Gibt den CSS-Stil für Eingabefelder (LineEdit, TextEdit, ComboBox) zurück"""
        return f"""
            QLineEdit, QTextEdit, QComboBox {{
                background-color: {ModernColors.BG_SURFACE};
                color: {ModernColors.TEXT_PRIMARY};
                border: 2px solid {ModernColors.BORDER_DEFAULT};
                border-radius: 10px;
                padding: 10px 12px;
                font-size: 11pt;
                selection-background-color: {ModernColors.BLUE};
                selection-color: white;
            }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                border-color: {ModernColors.BORDER_FOCUS};
                box-shadow: 0 0 0 3px {ModernColors.BLUE}40;
            }}
            QLineEdit:hover, QTextEdit:hover, QComboBox:hover {{
                border-color: {ModernColors.BORDER_HOVER};
            }}
            QComboBox::drop-down {{
                border: 0px;
            }}
            QComboBox::down-arrow {{
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTcgMTBMMTIgMTVMMTcgMTBaIiBmaWxsPSIjQ0RENjY0Ii8+Cjwvc3ZnPg==);
                width: 16px;
                height: 16px;
                margin-right: 8px;
            }}
        """

    @staticmethod
    def get_modern_list_style():
        """Gibt den CSS-Stil für Listen-Widgets zurück"""
        return f"""
            QListWidget {{
                background-color: {ModernColors.BG_SURFACE};
                border: 1px solid {ModernColors.BORDER_DEFAULT};
                border-radius: 10px;
                padding: 8px;
                font-size: 11pt;
                outline: none;
                selection-background-color: {ModernColors.BLUE};
                selection-color: white;
            }}
            QListWidget::item {{
                color: {ModernColors.TEXT_PRIMARY};
                padding: 8px 12px;
                border-radius: 8px;
            }}
            QListWidget::item:hover {{
                background-color: {ModernColors.SURFACE_2};
            }}
            QListWidget::item:selected {{
                background-color: {ModernColors.PRIMARY_BUTTON};
                color: white;
            }}
        """
    
    @staticmethod
    def get_checkbox_style():
        """Gibt den CSS-Stil für Checkboxen zurück"""
        return f"""
            QCheckBox {{
                color: {ModernColors.TEXT_PRIMARY};
                font-size: 10pt;
                font-weight: 500;
                padding: 6px 0 6px 0;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {ModernColors.BORDER_DEFAULT};
                border-radius: 5px;
                background-color: {ModernColors.BG_SURFACE};
            }}
            QCheckBox::indicator:hover {{
                border-color: {ModernColors.BORDER_HOVER};
            }}
            QCheckBox::indicator:checked {{
                background-color: {ModernColors.PRIMARY_BUTTON};
                border: 2px solid {ModernColors.PRIMARY_BUTTON};
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTkgMTYuMTdMMTkuNTkgNS41OEwyMSA3TDEwLjQxIDE3LjU5TDkgMTYuMTdMNCAxMS4xN0w1LjQxIDEwLjQxTDkgMTYuMTdaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4=);
            }}
        """

class ModernIcons:
    """Unicode-Zeichen für grundlegende Icons. Für komplexere Designs sollten SVG oder FontAwesome verwendet werden."""
    PLAY = "▶"      # Wiedergabe-Symbol
    STOP = "⏹"      # Stopp-Symbol
    SEARCH = "🔍"   # Such-Symbol
    USER = "👤"     # Benutzer-Symbol
    LOCK = "🔒"     # Schloss-Symbol
    CLOSE = "✖"     # Schließen-Symbol
    MINIMIZE = "➖"  # Minimieren-Symbol
    MAXIMIZE = "🗖"  # Maximieren-Symbol

# =================================================================================
# ERWEITERTE OCR SYSTEM (OPENCV-BASIERT)
# =================================================================================
def hex_to_rgb(hex_color):
    """Konvertiert einen Hex-Farbstring in ein RGB-Tupel."""
    hex_color = hex_color.lstrip('#')  # Entfernt das '#' am Anfang
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))  # Konvertiert Hex zu RGB

class OCR:
    """Klasse für erweiterte OCR-Funktionalität mit OpenCV-Bildvorverarbeitung"""
    
    @staticmethod
    def preprocess_image_for_ocr(image: Image.Image) -> Image.Image:
        """
        Vorverarbeitung eines Bildes für OCR mit OpenCV-Techniken.
        Verbessert die Textsichtbarkeit und reduziert Rauschen.
        
        Args:
            image: PIL Image-Objekt zum Verarbeiten
            
        Returns:
            Vorverarbeitetes PIL Image-Objekt
        """
        # PIL Image zu NumPy Array konvertieren
        img_np = np.array(image)
        # RGB zu BGR für OpenCV konvertieren
        img_cv = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        # In Graustufen konvertieren für bessere OCR-Ergebnisse
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

        # Farben invertieren für bessere OCR (weißer Text auf dunklem Hintergrund -> schwarzer Text auf weißem Hintergrund)
        inverted_gray = cv2.bitwise_not(gray)

        # Bild 2x vergrößern für bessere Auflösung (besonders bei niedrig aufgelösten Screenshots)
        resized_img = cv2.resize(inverted_gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

        # Rauschentfernung (Non-local Means Denoising)
        denoised_img = cv2.fastNlMeansDenoising(resized_img, None, h=30, templateWindowSize=7, searchWindowSize=21)

        # Adaptive Schwellenwertbildung zur Kontrastverbesserung
        thresh = cv2.adaptiveThreshold(denoised_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                       cv2.THRESH_BINARY, 11, 2)

        # Morphologische Operationen (optional, um Zeichen zu verbinden oder zu trennen)
        kernel = np.ones((1,1), np.uint8)  # Kleiner Kernel für feine Zeichen
        processed_img = cv2.dilate(thresh, kernel, iterations=1)   # Dilatation (Aufblähen)
        processed_img = cv2.erode(processed_img, kernel, iterations=1)  # Erosion (Schrumpfen)
        
        # Zurück zu PIL Image konvertieren
        return Image.fromarray(processed_img)

    @staticmethod
    def image_to_string(image: Image.Image, lang: str = 'deu', config: str = '--psm 6 --oem 3') -> str:
        """
        Führt OCR auf dem gegebenen Bild mit Tesseract durch.
        
        Args:
            image: PIL Image-Objekt für OCR
            lang: Sprache für OCR ('deu' für Deutsch, 'eng' für Englisch)
            config: Tesseract-Konfiguration
            
        Returns:
            Erkannter Text als String
        """
        try:
            # OCR mit Tesseract durchführen
            text = pytesseract.image_to_string(image, lang=lang, config=config)
            # Prozentzeichen-Erkennungsfehler korrigieren
            text = OCR.fix_percentage_signs(text)
            return text
        except Exception as e:
            print(f"Pytesseract Fehler: {e}")
            return ""

    @staticmethod
    def fix_percentage_signs(text: str) -> str:
        """
        Korrigiert häufige OCR-Prozentzeichen-Erkennungsfehler.
        Konvertiert Muster wie "96 Hasar", "96 Schaden" zu "96% Hasar", "96% Schaden"
        
        Args:
            text: Zu korrigierender Text
            
        Returns:
            Korrigierter Text mit Prozentzeichen
        """
        # Türkische Schaden/Bonus-Muster korrigieren
        text = re.sub(r'(\d+)\s+(Hasar|Bonusu|Hızı|Süresi|Şansı|Direnci)', r'\1% \2', text)
        
        # Deutsche Schaden/Bonus-Muster korrigieren
        text = re.sub(r'(\d+)\s+(Schaden|Bonus|Geschwindigkeit|Dauer|Chance|Widerstand)', r'\1% \2', text)
        
        # Englische Schaden/Bonus-Muster korrigieren
        text = re.sub(r'(\d+)\s+(Damage|Bonus|Speed|Duration|Chance|Resistance)', r'\1% \2', text)
        
        # Häufige Prozentmuster wo % fehlt
        text = re.sub(r'(\d+)\s+(percent|pct|proc)', r'\1%', text, flags=re.IGNORECASE)
        
        return text

# =================================================================================
# MODERNE BENUTZERDEFINIERTE WIDGETS
# =================================================================================
class ModernButton(QPushButton):
    """Moderne Schaltfläche mit benutzerdefiniertem Styling"""
    def __init__(self, text, style_type="primary", parent=None):
        """
        Initialisiert eine moderne Schaltfläche
        
        Args:
            text: Text der Schaltfläche
            style_type: "primary" für normale, "danger" für Gefahr-Schaltflächen
            parent: Übergeordnetes Widget
        """
        super().__init__(text, parent)
        # Anwenden des entsprechenden Stils
        self.setStyleSheet(ModernStyles.get_modern_button_style(style_type))

class ModernLineEdit(QLineEdit):
    """Modernes Eingabefeld mit benutzerdefiniertem Styling"""
    def __init__(self, placeholder="", parent=None):
        """
        Initialisiert ein modernes Eingabefeld
        
        Args:
            placeholder: Platzhaltertext
            parent: Übergeordnetes Widget
        """
        super().__init__(parent)
        self.setPlaceholderText(placeholder)  # Platzhaltertext setzen
        self.setStyleSheet(ModernStyles.get_modern_input_style())  # Stil anwenden

class ModernComboBox(QComboBox):
    """Moderne Auswahlbox mit benutzerdefiniertem Styling"""
    def __init__(self, parent=None):
        """
        Initialisiert eine moderne Auswahlbox
        
        Args:
            parent: Übergeordnetes Widget
        """
        super().__init__(parent)
        self.setStyleSheet(ModernStyles.get_modern_input_style())  # Stil anwenden

class ModernMessageBox(QMessageBox):
    """Moderne Nachrichtenbox mit benutzerdefiniertem Styling"""
    def __init__(self, icon, title, text, parent=None):
        """
        Initialisiert eine moderne Nachrichtenbox
        
        Args:
            icon: Icon-Typ für die Nachrichtenbox
            title: Titel der Nachrichtenbox
            text: Anzuzeigender Text
            parent: Übergeordnetes Widget
        """
        super().__init__(parent)
        self.setIcon(icon)          # Icon setzen
        self.setWindowTitle(title)  # Fenstertitel setzen
        self.setText(text)          # Text setzen
        # Benutzerdefiniertes Styling anwenden
        self.setStyleSheet(f"""
            QMessageBox {{
                background-color: {ModernColors.BG_CARD};
                color: {ModernColors.TEXT_PRIMARY};
                font-size: 10pt;
            }}
            QLabel {{
                color: {ModernColors.TEXT_PRIMARY};
            }}
            QPushButton {{
                {ModernStyles.get_modern_button_style('primary')}
                padding: 8px 16px;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background-color: {ModernColors.PRIMARY_BUTTON_HOVER};
            }}
        """)

    @staticmethod
    def show_warning(title, text, parent=None):
        """
        Zeigt eine Warnung-Nachrichtenbox an
        
        Args:
            title: Titel der Warnung
            text: Warnungstext
            parent: Übergeordnetes Widget
        """
        msg = ModernMessageBox(QMessageBox.Warning, title, text, parent)
        msg.exec_()  # Nachrichtenbox modal anzeigen

class ModernTitleBar(QWidget):
    """Moderne Titelleiste mit Minimize-, Maximize- und Close-Buttons"""
    # Signale für Fensteroperationen
    minimize_clicked = pyqtSignal()  # Signal für Minimieren
    maximize_clicked = pyqtSignal()  # Signal für Maximieren
    close_clicked = pyqtSignal()     # Signal für Schließen

    def __init__(self, title, parent=None):
        """
        Initialisiert die moderne Titelleiste
        
        Args:
            title: Titel der Anwendung
            parent: Übergeordnetes Widget (Hauptfenster)
        """
        super().__init__(parent)
        self.parent = parent  # Referenz zum Hauptfenster speichern
        self.setFixedHeight(40)  # Feste Höhe für die Titelleiste
        # Styling für die Titelleiste mit abgerundeten Ecken oben
        self.setStyleSheet(f"background-color: {ModernColors.CRUST}; border-top-left-radius: 15px; border-top-right-radius: 15px;")

        # Haupt-Layout für die Titelleiste
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 0, 0)  # Rand setzen
        layout.setSpacing(0)  # Kein Abstand zwischen Elementen

        layout.addStretch()  # Flexibler Raum links

        # Container für Titel und Icon
        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(10)  # Abstand zwischen Icon und Titel

        # Icon-Label für das Anwendungsicon
        icon_label = QLabel()
        icon_label.setStyleSheet("background-color: transparent;")
        icon_path = os.path.join(IMG_DIR, "icon.ico")  # Pfad zum Icon
        if os.path.exists(icon_path):
            # Icon laden und skalieren
            pixmap = QPixmap(icon_path)
            icon_label.setPixmap(pixmap.scaled(24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        title_layout.addWidget(icon_label)
        
        # Titel-Label
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {ModernColors.TEXT_PRIMARY}; font-weight: 600; font-size: 10pt; background-color: transparent;")
        title_layout.addWidget(title_label)

        layout.addWidget(title_container)  # Titel-Container hinzufügen
        layout.addStretch()  # Flexibler Raum rechts

        # Stil für die Fenster-Schaltflächen (Minimize, Maximize, Close)
        button_style = f"""
            QPushButton {{
                background: transparent;
                color: {ModernColors.TEXT_PRIMARY};
                border: none;
                width: 30px;
                height: 30px;
                font-size: 14pt;
            }}
            QPushButton:hover {{
                background-color: {ModernColors.SURFACE_2};
            }}
            QPushButton#closeButton:hover {{
                background-color: {ModernColors.RED};
            }}
        """

        # Fenster-Schaltflächen erstellen (Minimize, Maximize, Close)
        for icon, slot, obj_name in [
            (ModernIcons.MINIMIZE, self.minimize_clicked, "minimizeButton"),
            (ModernIcons.MAXIMIZE, self.maximize_clicked, "maximizeButton"),
            (ModernIcons.CLOSE, self.close_clicked, "closeButton")
        ]:
            btn = QPushButton(icon)  # Schaltfläche mit Icon erstellen
            btn.setFixedSize(30, 30)  # Feste Größe
            btn.setStyleSheet(button_style)  # Stil anwenden
            btn.setObjectName(obj_name)  # Objekt-Name für spezifisches Styling
            btn.clicked.connect(slot)  # Signal verbinden
            layout.addWidget(btn)  # Schaltfläche hinzufügen

        # Variablen für Fenster-Verschiebung
        self.start_pos = None    # Startposition für Drag
        self.start_geom = None   # Start-Geometrie für Drag

    def mousePressEvent(self, event):
        """Behandelt Maus-Drück-Ereignisse für Fenster-Verschiebung"""
        if event.button() == Qt.LeftButton:
            self.start_pos = event.globalPos()         # Globale Mausposition speichern
            self.start_geom = self.parent.frameGeometry()  # Fenster-Geometrie speichern

    def mouseMoveEvent(self, event):
        """Behandelt Maus-Bewegungs-Ereignisse für Fenster-Verschiebung"""
        if event.buttons() == Qt.LeftButton and self.start_pos:
            # Fenster zur neuen Position verschieben
            self.parent.move(self.start_geom.topLeft() + (event.globalPos() - self.start_pos))

    def mouseReleaseEvent(self, event):
        """Behandelt Maus-Loslassen-Ereignisse"""
        # Drag-Variablen zurücksetzen
        self.start_pos = None
        self.start_geom = None

# =================================================================================
# BILD- & MAUSSTEUERUNG
# =================================================================================
# Sicherstellen, dass das Bildverzeichnis existiert und die notwendigen Bilder enthält
if not os.path.exists(IMG_DIR):
    print(f"Fehler: Bildverzeichnis '{IMG_DIR}' nicht gefunden. Bitte erstellen Sie es und fügen Sie die notwendigen PNG-Dateien hinzu.")
    sys.exit(1)

# Wörterbuch mit allen verfügbaren Bildern (nur PNG-Dateien)
IMAGES = {name.split('.')[0]: os.path.join(IMG_DIR, name) for name in os.listdir(IMG_DIR) if name.endswith('.PNG')}

def locate(image_path, confidence=0.85):
    """
    Lokalisiert ein Bild auf dem Bildschirm und gibt dessen Mittelpunkt-Koordinaten zurück.
    
    Args:
        image_path: Pfad zum zu suchenden Bild
        confidence: Übereinstimmungsgrad (0.0-1.0), Standard ist 0.85
        
    Returns:
        Koordinaten des Bildmittelpunkts oder None wenn nicht gefunden
    """
    try:
        # PyAutoGUI verwenden um Bild auf dem Bildschirm zu finden
        return pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
    except pyautogui.ImageNotFoundException:
        # Bild nicht gefunden
        return None
    except Exception as e:
        print(f"Fehler beim Lokalisieren des Bildes {image_path}: {e}")
        return None

def drag_to(start, end, duration=0.4):
    """
    Führt eine Drag-and-Drop-Operation von Start- zu Endkoordinaten durch.
    
    Args:
        start: Startkoordinaten (x, y)
        end: Endkoordinaten (x, y)
        duration: Dauer der Bewegung in Sekunden
    """
    if start and end:
        pyautogui.moveTo(start)              # Zur Startposition bewegen
        pyautogui.mouseDown()                # Maus-Taste drücken
        time.sleep(0.1)                      # Kurz warten
        pyautogui.moveTo(end, duration=duration)  # Zur Endposition bewegen
        pyautogui.mouseUp()                  # Maus-Taste loslassen

def click(coords):
    """
    Klickt an den angegebenen Koordinaten.
    
    Args:
        coords: Koordinaten (x, y) zum Klicken
    """
    if coords:
        pyautogui.moveTo(coords)   # Zur Position bewegen
        pyautogui.mouseDown()      # Maus-Taste drücken
        time.sleep(0.05)           # Kurz warten
        pyautogui.mouseUp()        # Maus-Taste loslassen

def right_click(coords):
    """
    Führt einen Rechtsklick an den angegebenen Koordinaten durch.
    
    Args:
        coords: Koordinaten (x, y) für Rechtsklick
    """
    if coords:
        pyautogui.moveTo(coords)   # Zur Position bewegen
        pyautogui.rightClick()     # Rechtsklick ausführen
        time.sleep(0.2)            # Warten für Kontextmenü

def surukle_efsun_sola(efsun):
    """
    Zieht das Verzauberungs-Item nach links (für Mülleimer).
    
    Args:
        efsun: Koordinaten der Verzauberung (x, y)
    """
    x, y = efsun
    pyautogui.moveTo(x, y)                          # Zur Verzauberung bewegen
    pyautogui.mouseDown()                           # Maus-Taste drücken
    time.sleep(0.1)                                 # Kurz warten
    pyautogui.moveTo(x - 70, y, duration=0.2)      # 70 Pixel nach links ziehen
    pyautogui.mouseUp()                             # Maus-Taste loslassen
    time.sleep(0.1)                                 # Kurz warten

# =================================================================================
# KERN BOT WORKER
# =================================================================================
class BotWorker(QObject):
    """
    Hauptklasse für Bot-Operationen. Läuft in einem separaten Thread.
    Behandelt Verzauberungslogik, OCR-Erkennung und Automatisierung.
    """
    # Signale für Kommunikation mit der Hauptoberfläche
    log_message = pyqtSignal(str)    # Signal für Log-Nachrichten
    finished = pyqtSignal()          # Signal wenn Bot fertig ist
    request_hide = pyqtSignal()      # Signal zum Verstecken des Fensters
    request_show = pyqtSignal()      # Signal zum Anzeigen des Fensters

    def __init__(self, selected_silah, selected_ocr_efsunlar, lang):
        """
        Initialisiert den Bot Worker
        
        Args:
            selected_silah: Ausgewählte Waffe (Bilddatei)
            selected_ocr_efsunlar: Liste der gewünschten Verzauberungen
            lang: Sprache für Meldungen ('tr' oder 'de')
        """
        super().__init__()
        self.selected_silah = selected_silah              # Zielwaffe
        self.selected_ocr_efsunlar = selected_ocr_efsunlar or []  # Gewünschte Verzauberungen
        self.lang = lang                                  # Sprache
        self._is_running = True                           # Bot-Status Flag

    def stop(self):
        """Stoppt die Bot-Operation."""
        self._is_running = False

    def parse_desired_efsun(self, efsun_str: str) -> Tuple[str, Optional[str]]:
        """
        Parst einen gewünschten Verzauberungs-String.
        Gibt ein Tupel von (efsun_name, efsun_value_str) oder (efsun_name, None) zurück.
        
        Beispiele: 
            "Fertigkeitsschaden 10" -> ("Fertigkeitsschaden", "10")
            "Max. TP" -> ("Max. TP", None)
            "Durchschn. Schaden 16" -> ("Durchschn. Schaden", "16")
            "-Durchschn. Schaden 16" -> ("-Durchschn. Schaden", "16")
            
        Args:
            efsun_str: Verzauberungs-String zum Parsen
            
        Returns:
            Tupel (Name, Wert) der Verzauberung
        """
        # Zahl und vorhergehenden Text trennen mit Regex
        # Zahl kann am Ende oder in der Mitte des Strings stehen
        match = re.search(r'(.+?)\s*(-?\d+)', efsun_str)

        if match:
            name = match.group(1).strip()   # Name der Verzauberung
            value = match.group(2)          # Zahlenwert
            return (name, value)
        return (efsun_str.strip(), None)    # Keine Zahl gefunden

    def write_ocr_log(self, ocr_lines):
        """
        Schreibt OCR-Ergebnisse in eine Log-Datei
        
        Args:
            ocr_lines: Liste der erkannten Textzeilen
        """
        try:
            with open('ocr_log.txt', 'w', encoding='utf-8') as f:
                for line in ocr_lines:
                    f.write(line + '\n')
            self.log_message.emit(f"OCR-Ergebnis in ocr_log.txt geschrieben: {len(ocr_lines)} Zeilen")
        except Exception as e:
            self.log_message.emit(f"ocr_log.txt konnte nicht geschrieben werden: {e}")

    def check_efsun_match(self, ocr_lines, efsunlar):
        """
        Überprüft ob eine der gewünschten Verzauberungen in den OCR-Zeilen gefunden wurde
        
        Args:
            ocr_lines: Erkannte Textzeilen vom OCR
            efsunlar: Liste der gewünschten Verzauberungen
            
        Returns:
            Tupel (gefunden: bool, match_info: str)
        """
        for ocr_line in ocr_lines:
            for efsun in efsunlar:
                # Zahlenvergleich: Erste zwei Ziffern extrahieren
                ocr_num = re.search(r'(\d{2})', ocr_line)
                efsun_num = re.search(r'(\d{2})', efsun)
                if ocr_num and efsun_num and ocr_num.group(1) == efsun_num.group(1):
                    return True, f"Zahlen-Übereinstimmung: {efsun} <-> {ocr_line}"
                # Volltext-Übereinstimmung prüfen
                if efsun.lower() in ocr_line.lower():
                    return True, f"Text-Übereinstimmung: {efsun} <-> {ocr_line}"
        return False, None  # Keine Übereinstimmung gefunden

    @staticmethod
    def is_panel_open():
        """
        Überprüft ob das Verzauberungs-Panel geöffnet ist
        
        Returns:
            True wenn Panel geöffnet ist, False sonst
        """
        marker = locate(IMAGES.get('silah_aciklama2'), confidence=0.9)
        return marker is not None

    @staticmethod
    def get_panel_bbox():
        """
        Bestimmt die Bounding-Box (Koordinaten) des Verzauberungs-Panels für OCR
        
        Returns:
            Tupel (left, top, right, bottom) oder None wenn nicht gefunden
        """
        marker = locate(IMAGES.get('silah_aciklama2'), confidence=0.9)
        if marker:
            x, y = marker  # Marker-Position
            # Definiere OCR-Bereich relativ zum Marker
            left = x - 60    # 60 Pixel links vom Marker
            top = y - 180    # 180 Pixel über dem Marker
            right = x + 200  # 200 Pixel rechts vom Marker
            bottom = y + 80  # 80 Pixel unter dem Marker
            return (left, top, right, bottom)
        return None

    def ocr_efsun_kontrol(self):
        """
        Führt OCR-Kontrolle der Verzauberungen durch.
        Überprüft ob eine der gewünschten Verzauberungen im Panel sichtbar ist.
        
        Returns:
            True wenn gewünschte Verzauberung gefunden wurde, False sonst
        """
        if not self.selected_ocr_efsunlar:
            return False  # Keine Verzauberungen ausgewählt
            
        # Panel-Status prüfen
        if not self.is_panel_open():
            self.log_message.emit("Panel nicht geöffnet, OCR übersprungen.")
            return False
            
        bbox = self.get_panel_bbox()
        if not bbox:
            self.log_message.emit("Panel-Marker nicht gefunden, OCR übersprungen.")
            return False
            
        # 3 Versuche für OCR-Erkennung
        for attempt in range(3):
            # Screenshot des Panel-Bereichs
            img = ImageGrab.grab(bbox=bbox)
            
            # Verschiedene Sprachen für OCR versuchen
            for lang in ['deu', 'eng']:
                try:
                    # OCR mit der erweiterten Klasse durchführen (inkl. % Korrektur)
                    text = OCR.image_to_string(img, lang=lang)
                    lines = [l.strip() for l in text.splitlines() if l.strip()]
                    self.write_ocr_log(lines)  # OCR-Ergebnis in Datei schreiben
                    
                    # Verzauberungsliste aus Datei laden
                    try:
                        with open(EFSUN_FILE, 'r', encoding='utf-8') as f:
                            efsunlar = [line.strip() for line in f if line.strip()]
                    except Exception as e:
                        self.log_message.emit(f"Efsun.txt konnte nicht gelesen werden: {e}")
                        return False
                    
                    # Übereinstimmung prüfen
                    match, match_info = self.check_efsun_match(lines, efsunlar)
                    if match:
                        self.log_message.emit(f"Verzauberung gefunden und Bot gestoppt: {match_info}")
                        return True
                    else:
                        # Keine Übereinstimmung - Log löschen
                        with open('ocr_log.txt', 'w', encoding='utf-8') as f:
                            f.write("")
                except Exception as e:
                    self.log_message.emit(f"OCR ({lang}) Fehler: {e}")
        return False  # Keine gewünschte Verzauberung gefunden

    def run(self):
        """
        Hauptschleife für Bot-Operationen.
        Implementiert die Prioritäts-basierte Logik für Verzauberungsautomatisierung.
        """
        islem_yapildi = False      # Flag um zu verfolgen ob eine Aktion ausgeführt wurde
        paket_ac_basilan = False   # Flag um wiederholtes Paket-Öffnen zu verhindern

        while self._is_running:
            # Alle notwendigen Bilder auf dem Bildschirm lokalisieren
            efsun = locate(IMAGES.get("efsun"))                              # Verzauberung im Inventar
            silah = locate(os.path.join(IMG_DIR, self.selected_silah))       # Ausgewählte Waffe
            paket_al = locate(IMAGES.get("paket_al"))                        # Paket aus Shop nehmen
            bosluk = locate(IMAGES.get("bosluk"))                            # Leerer Inventarplatz
            paket_ac = locate(IMAGES.get("paket_ac"))                        # Paket öffnen Button
            efsun_yere_at = locate(IMAGES.get("efsun_yere_at"))             # Verzauberung wegwerfen
            efsun_cop = locate(IMAGES.get("efsun_cop"))                     # Mülleimer für Verzauberung
            evet_2 = locate(IMAGES.get("evet_2"))                           # Bestätigung "Ja"

            # 1. VERZAUBERUNG WEGWERFEN (Höchste Priorität)
            if efsun_yere_at and efsun: 
                self.log_message.emit(LANGUAGES[self.lang].get("log_throwing_enchant", "Verzauberung wird weggeworfen..."))
                surukle_efsun_sola(efsun)  # Verzauberung nach links ziehen
                time.sleep(0.2)
                if efsun_cop:
                    self.log_message.emit(LANGUAGES[self.lang].get("log_throwing_to_trash", "Verzauberung in Mülleimer werfen..."))
                    click(efsun_cop)  # Auf Mülleimer klicken
                    time.sleep(0.2)
                    if evet_2:
                        self.log_message.emit(LANGUAGES[self.lang].get("log_confirming_trash", "Mülleimer bestätigen..."))
                        click(evet_2)  # Bestätigen
                        time.sleep(0.2)
                continue  # Sofort zur nächsten Schleifen-Iteration

            # 2. VERZAUBERUNG ANWENDEN (Hohe Priorität wenn Verzauberung und Waffe vorhanden)
            elif efsun and silah:
                self.log_message.emit(LANGUAGES[self.lang].get("log_applying_enchant", "Verzauberung auf Waffe anwenden..."))
                drag_to(efsun, silah)  # Verzauberung auf Waffe ziehen
                time.sleep(1.7)  # Warten auf Verzauberungs-Animation/Tooltip

                # OCR-Kontrolle direkt aufrufen (prüft selbst Panel-Position)
                if self.ocr_efsun_kontrol():
                    self.log_message.emit(LANGUAGES[self.lang].get("log_security_block_ocr", "Sicherheit (OCR): Gewünschte Verzauberung bereits auf Bildschirm."))
                    self.stop()  # Bot stoppen wenn gewünschte Verzauberung gefunden
                    break  # Schleife verlassen
                else:
                    self.log_message.emit("Gewünschte Verzauberung nicht gefunden, Verzauberung fortsetzen.")
                continue

            # 3. PAKET ÖFFNEN (Mittlere Priorität - nur wenn keine Verzauberung zum Anwenden)
            elif paket_ac and not paket_ac_basilan:
                self.log_message.emit(LANGUAGES[self.lang].get("log_opening_packet", "Paket wird geöffnet..."))
                click(paket_ac)  # Auf Paket-Öffnen klicken
                paket_ac_basilan = True  # Flag setzen um Wiederholung zu verhindern
                time.sleep(1.0)  # Längeres Warten nach Paket-Öffnen
                continue

            # 4. PAKET KAUFEN (Niedrigste Priorität - nur wenn keine Verzauberung und kein Paket zu öffnen)
            elif not efsun and paket_al and bosluk and not islem_yapildi and not paket_ac_basilan:
                self.log_message.emit(LANGUAGES[self.lang].get("log_no_enchant_found", "Kein Verzauberungsobjekt gefunden, vom Markt holen..."))
                drag_to(paket_al, bosluk)  # Paket in leeren Slot ziehen
                time.sleep(0.2)
                yeni_paket = locate(IMAGES.get("paket_al"))  # Prüfen ob neues Paket erschienen ist
                if yeni_paket:
                    right_click(yeni_paket)  # Rechtsklick zum Öffnen wenn es ein neues Paket ist
                    time.sleep(0.2)
                islem_yapildi = True  # Aktion als ausgeführt markieren

            # Flag zurücksetzen wenn paket_ac nicht mehr sichtbar (bedeutet es wurde geöffnet)
            if paket_ac_basilan and not paket_ac:
                paket_ac_basilan = False
                islem_yapildi = False  # islem_yapildi auch für nächsten Zyklus zurücksetzen

            # Wenn keine Aktion ausgeführt wurde, kurz warten um Busy-Looping zu verhindern
            time.sleep(0.1)
            
        # Bot wurde gestoppt
        self.log_message.emit(LANGUAGES[self.lang].get("log_stopping_bot", "Bot wird gestoppt."))
        self.finished.emit()  # Signal senden dass Bot fertig ist

# =================================================================================
# UI ANSICHTEN
# =================================================================================
def get_mac_address():
    """
    Gibt die MAC-Adresse des Computers zurück (erste physische Netzwerkkarte).
    Wird für die Benutzer-Authentifizierung verwendet.
    
    Returns:
        MAC-Adresse als formatierter String (XX:XX:XX:XX:XX:XX)
    """
    mac = uuid.getnode()  # MAC-Adresse als Zahl abrufen
    # MAC-Adresse in hexadezimales Format mit Doppelpunkten konvertieren
    mac_str = ':'.join(['{:02X}'.format((mac >> ele) & 0xff) for ele in range(40, -1, -8)])
    return mac_str

class LoginView(QWidget):
    login_successful = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lang = "tr" # Default language is Turkish
        self.pfp_fetch_timer = QTimer()
        self.pfp_fetch_timer.setSingleShot(True)
        self.pfp_fetch_timer.timeout.connect(self.fetch_profile_pic)
        self.init_ui()
        self.load_user_config()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)

        container = QFrame()
        container.setFixedWidth(400)
        container.setStyleSheet(f"background-color: {ModernColors.BG_CARD}; border-radius: 15px; padding: 20px; box-shadow: 0 8px 16px rgba(0, 0, 0, 0.4);")
        cont_layout = QVBoxLayout(container)
        cont_layout.setContentsMargins(30, 30, 30, 30)
        cont_layout.setSpacing(15)

        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet(f"font-size: 20pt; font-weight: 700; color: {ModernColors.TEXT_PRIMARY}; padding-bottom: 15px; border-bottom: 1px solid {ModernColors.BORDER_DEFAULT}; margin-bottom: 15px;")

        self.pfp_label = QLabel()
        self.pfp_label.setFixedSize(96, 96)
        self.pfp_label.setAlignment(Qt.AlignCenter)
        self.pfp_label.setStyleSheet(f"border-radius: 48px; background-color: {ModernColors.SURFACE_2}; border: 3px solid {ModernColors.BLUE};")

        self.id_input = ModernLineEdit(placeholder=self.t("discord_id"))
        self.id_input.textChanged.connect(lambda: self.pfp_fetch_timer.start(500))

        self.key_input = ModernLineEdit(placeholder=self.t("api_key"))
        self.key_input.setEchoMode(QLineEdit.Password)

        self.remember_me = QCheckBox(self.t("remember_me"))
        self.remember_me.setStyleSheet(ModernStyles.get_checkbox_style())
        self.remember_me.setCursor(Qt.PointingHandCursor)

        self.login_button = ModernButton(self.t("login_button"))
        self.login_button.clicked.connect(self.try_login)

        lang_layout = QHBoxLayout()
        lang_layout.setSpacing(10)
        self.lang_label = QLabel(self.t("select_language"))
        self.lang_label.setStyleSheet(f"color: {ModernColors.TEXT_SECONDARY}; font-size: 10pt; font-weight: 600;")
        
        self.lang_combo = ModernComboBox()
        self.lang_combo.addItems(["Türkçe", "Deutsch"])
        self.lang_combo.currentIndexChanged.connect(self.change_language)
        
        lang_layout.addWidget(self.lang_label)
        lang_layout.addStretch()
        lang_layout.addWidget(self.lang_combo)

        cont_layout.addWidget(self.title)
        cont_layout.addWidget(self.pfp_label, 0, Qt.AlignCenter)
        cont_layout.addWidget(self.id_input)
        cont_layout.addWidget(self.key_input)
        cont_layout.addWidget(self.remember_me)
        cont_layout.addLayout(lang_layout)
        cont_layout.addStretch()
        cont_layout.addWidget(self.login_button)

        layout.addWidget(container)
        self.update_texts()

    def t(self, key):
        """Translation function."""
        return LANGUAGES.get(self.lang, LANGUAGES["tr"]).get(key, key)

    def change_language(self):
        """Changes the application language."""
        self.lang = "de" if self.lang_combo.currentIndex() == 1 else "tr"
        self.update_texts()

    def update_texts(self):
        """Updates UI texts based on the current language."""
        self.title.setText(self.t("login_title"))
        self.id_input.setPlaceholderText(self.t("discord_id"))
        self.key_input.setPlaceholderText(self.t("api_key"))
        self.login_button.setText(self.t("login_button"))
        self.lang_label.setText(self.t("select_language"))
        self.remember_me.setText(self.t("remember_me"))

    def fetch_profile_pic(self):
        """Fetches Discord profile picture based on user ID."""
        user_id = self.id_input.text().strip()
        if not user_id.isdigit() or len(user_id) < 15:
            self.pfp_label.clear()
            self.pfp_label.setStyleSheet(f"border-radius: 48px; background-color: {ModernColors.SURFACE_2}; border: 3px solid {ModernColors.BLUE};")
            return
        
        self.pfp_label.setText(self.t("loading_profile"))
        self.pfp_label.setStyleSheet(f"border-radius: 48px; background-color: {ModernColors.SURFACE_2}; color: {ModernColors.TEXT_MUTED};")

        try:
            data = requests.get(f"https://discord.com/api/v10/users/{user_id}", headers={"User-Agent": "EfsunBot"}, timeout=5).json()
            avatar_hash = data.get('avatar')
            if avatar_hash is not None and avatar_hash != "":
                url = f"https://cdn.discordapp.com/avatars/{user_id}/{data['avatar']}.png?size=128"
            else:
                discriminator = data.get('discriminator', '0000')
                if discriminator == "0": # For new Discord usernames without discriminator
                    url = f"https://cdn.discordapp.com/embed/avatars/{int(user_id) % 5}.png"
                else:
                    url = f"https://cdn.discordapp.com/embed/avatars/{int(discriminator) % 5}.png"

            pixmap = QPixmap()
            pixmap.loadFromData(requests.get(url).content)
            self.pfp_label.setPixmap(pixmap.scaled(96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.pfp_label.setStyleSheet(f"border-radius: 48px; background-color: transparent; border: none;")
        except Exception as e:
            self.pfp_label.clear()
            self.pfp_label.setStyleSheet(f"border-radius: 48px; background-color: {ModernColors.SURFACE_2}; border: 3px solid {ModernColors.BLUE};")
            print(f"Failed to fetch profile picture: {e}")

    def try_login(self):
        """Attempts to log in the user by verifying credentials."""
        user_id = self.id_input.text().strip()
        api_key = self.key_input.text().strip()
        mac_address = get_mac_address()

        if not self.verify_user_from_vds(user_id, api_key, mac_address):
            ModernMessageBox.show_warning(self.t("login_error_title"), self.t("login_error_message"))
            return
        
        if self.remember_me.isChecked():
            self.save_user_config(user_id, api_key, self.lang)
        else:
            self.save_user_config("", "", self.lang)

        self.login_successful.emit(user_id, self.lang)

    def save_user_config(self, user_id, api_key, lang):
        """Saves user configuration to a JSON file."""
        config = {'user_id': user_id, 'api_key': api_key, 'lang': lang}
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            print(f"Failed to save user config: {e}")

    def verify_user_from_vds(self, user_id, api_key, mac_address):
        """Verifies user credentials against a remote VDS server."""
        # VDS-Server-Verbindung temporär deaktiviert - direkter Login ohne Server-Überprüfung
        return True  # Immer erfolgreich für lokale Tests
        
        # ORIGINALER VDS-CODE (TEMPORÄR AUSKOMMENTIERT):
        # try:
        #     url = "http://195.85.207.26:5000/api/verify"
        #     params = {"user_id": user_id, "key": api_key, "mac": mac_address}
        #     response = requests.get(url, params=params, timeout=5)
        #     data = response.json()
        #     return data.get("status") == "ok"
        # except requests.exceptions.RequestException as e:
        #     print(f"VDS verification request failed: {e}")
        #     return False
        # except json.JSONDecodeError as e:
        #     print(f"VDS verification response JSON decode error: {e}")
        #     return False
        # except Exception as e:
        #     print(f"VDS verification error: {e}")
        #     return False

    def load_user_config(self): 
        """Loads user configuration from a JSON file."""
        if os.path.exists(CONFIG_FILE): 
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.id_input.setText(config.get('user_id', ''))
                    self.key_input.setText(config.get('api_key', ''))
                    loaded_lang = config.get('lang', 'tr')
                    self.lang = loaded_lang
                    self.lang_combo.setCurrentIndex(1 if loaded_lang == 'de' else 0)
                if config.get('user_id') and config.get('api_key'):
                    self.remember_me.setChecked(True)
                self.fetch_profile_pic()
            except Exception as e:
                print(f"Failed to load user config: {e}")
                # If config file is corrupted, remove it
                if os.path.exists(CONFIG_FILE):
                    os.remove(CONFIG_FILE)
                print("Corrupted config file removed. Please restart the application.")


class MainView(QWidget):
    def __init__(self, lang, main_window, parent=None):
        super().__init__(parent)
        self.bot_worker = None
        self.bot_thread = None
        self.lang = lang
        self.main_window = main_window
        self.efsun_data_ocr = []
        self.init_ui()
        self.load_efsun_data()
        self.update_texts()

    def init_ui(self):
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

        # Shortcut for OCR Test (Alt+O)
        self.shortcut_ocr = QShortcut(QKeySequence("Alt+O"), self)
        self.shortcut_ocr.activated.connect(self.test_ocr)

        # Left Panel (Controls)
        left_panel = QFrame()
        left_panel.setStyleSheet(f"background-color: {ModernColors.BG_CARD}; border-radius: 15px; padding: 20px; box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3);")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(15)

        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet(f"color: {ModernColors.YELLOW}; font-size: 18pt; font-weight: bold; margin-bottom: 10px;")

        self.weapon_label = QLabel()
        self.weapon_label.setStyleSheet(f"color: {ModernColors.GREEN}; font-size: 11pt; font-weight: 600; margin-bottom: 5px;")
        self.weapon_combo = ModernComboBox()

        self.efsun_label_ocr = QLabel()
        self.efsun_label_ocr.setStyleSheet(f"color: {ModernColors.BLUE}; font-size: 11pt; font-weight: 600; margin-top: 15px; margin-bottom: 5px;")
        self.efsun_list_ocr = QListWidget()
        self.efsun_list_ocr.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.efsun_list_ocr.setStyleSheet(ModernStyles.get_modern_list_style())
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.start_button = ModernButton("")
        self.start_button.clicked.connect(self.start_bot)
        # Check if icon files exist before setting them
        if os.path.exists(os.path.join(IMG_DIR, "play_icon.png")):
            self.start_button.setIcon(QIcon(os.path.join(IMG_DIR, "play_icon.png")))
            self.start_button.setIconSize(QSize(20, 20))

        self.stop_button = ModernButton("", "danger")
        self.stop_button.clicked.connect(self.stop_bot)
        if os.path.exists(os.path.join(IMG_DIR, "stop_icon.png")):
            self.stop_button.setIcon(QIcon(os.path.join(IMG_DIR, "stop_icon.png")))
            self.stop_button.setIconSize(QSize(20, 20))
        self.stop_button.setEnabled(False)

        self.test_ocr_button = ModernButton(self.t("test_ocr_button"))
        self.test_ocr_button.clicked.connect(self.test_ocr)
        if os.path.exists(os.path.join(IMG_DIR, "search_icon.png")):
            self.test_ocr_button.setIcon(QIcon(os.path.join(IMG_DIR, "search_icon.png")))
            self.test_ocr_button.setIconSize(QSize(20, 20))

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.test_ocr_button)
        
        left_layout.addWidget(self.title)
        left_layout.addWidget(self.weapon_label)
        left_layout.addWidget(self.weapon_combo)
        left_layout.addWidget(self.efsun_label_ocr)
        left_layout.addWidget(self.efsun_list_ocr)
        left_layout.addStretch()
        left_layout.addLayout(button_layout)

        # Right Panel (Log Console)
        right_panel = QFrame()
        right_panel.setStyleSheet(f"background-color: {ModernColors.BG_CARD}; border-radius: 15px; padding: 20px; box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3);")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(15)

        self.log_title_label = QLabel()
        self.log_title_label.setAlignment(Qt.AlignCenter)
        self.log_title_label.setStyleSheet(f"color: {ModernColors.TEXT_PRIMARY}; font-size: 16pt; font-weight: 600; margin-bottom: 10px;")
        
        self.log_console = QTextEdit()
        self.log_console.setReadOnly(True)
        self.log_console.setStyleSheet(f"""
            {ModernStyles.get_modern_input_style()}
            background-color: {ModernColors.CRUST};
            border: 1px solid {ModernColors.SURFACE_2};
            padding: 10px;
            font-family: 'Consolas', 'Monospace', 'Courier New';
            font-size: 9pt;
            color: {ModernColors.TEXT_SECONDARY};
        """)
        self.log_console.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.log_console.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        right_layout.addWidget(self.log_title_label)
        right_layout.addWidget(self.log_console)

        self.main_layout.addWidget(left_panel, 2)
        self.main_layout.addWidget(right_panel, 3)

    def t(self, key):
        """Translation function."""
        return LANGUAGES.get(self.lang, LANGUAGES["tr"]).get(key, key)

    def update_texts(self):
        """Updates UI texts based on the current language."""
        self.title.setText(self.t("main_panel_title"))
        self.weapon_label.setText(self.t("weapon_selection"))
        self.efsun_label_ocr.setText(self.t("enchant_selection_ocr"))
        self.start_button.setText(self.t("start_button"))
        self.stop_button.setText(self.t("stop_button"))
        self.test_ocr_button.setText(self.t("test_ocr_button"))
        self.log_title_label.setText(self.t("log_title"))

    def load_efsun_data(self):
        """Loads enchant data from file and finds weapon images."""
        try:
            self.efsun_data_ocr = [line.strip() for line in open(EFSUN_FILE, "r", encoding="utf-8") if line.strip()]
            self.efsun_list_ocr.addItems(self.efsun_data_ocr)
        except FileNotFoundError:
            ModernMessageBox.show_warning("Error", f"{EFSUN_FILE} {self.t('err_file_not_found')}")
        except Exception as e:
            ModernMessageBox.show_warning("Error", f"Failed to load enchant file: {e}")

        weapon_files = [f for f in os.listdir(IMG_DIR) if f.startswith('silah') and f.endswith('.PNG')]
        self.weapon_combo.addItems(weapon_files)

    def start_bot(self):
        """Starts the bot operation."""
        selected_ocr = [item.text() for item in self.efsun_list_ocr.selectedItems()]
        if not selected_ocr:
            ModernMessageBox.show_warning(self.t("warn_no_enchants"), self.t("warn_no_enchants"))
            return
        
        self.log_console.clear()
        self.log_message(self.t("log_bot_starting"))
        
        self.bot_thread = QThread()
        self.bot_worker = BotWorker(self.weapon_combo.currentText(), selected_ocr, self.lang)
        self.bot_worker.moveToThread(self.bot_thread)
        
        self.bot_worker.log_message.connect(self.log_message)
        self.bot_worker.finished.connect(self.on_bot_finished)
        self.bot_worker.request_hide.connect(self.main_window.hide)
        self.bot_worker.request_show.connect(self.main_window.show)
        
        self.bot_thread.started.connect(self.bot_worker.run)
        self.bot_thread.start()
        
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.test_ocr_button.setEnabled(False)

    def stop_bot(self): 
        """Stops the bot operation."""
        if self.bot_worker:
            self.log_message(self.t("log_bot_stopped_manual"))
            self.bot_worker.stop()

    def on_bot_finished(self):
        """Called when the bot thread finishes."""
        self.log_message(self.t("log_thread_finished"))
        if self.bot_thread:
            self.bot_thread.quit()
            self.bot_thread.wait()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.test_ocr_button.setEnabled(True)

    def log_message(self, message):
        """Appends a styled message to the log console."""
        self.log_console.append(f"<span style='color:{ModernColors.TEXT_SECONDARY};'>[{QTime.currentTime().toString('HH:mm:ss')}]</span> <span style='color:{ModernColors.TEXT_PRIMARY};'>{message}</span>")
        self.log_console.verticalScrollBar().setValue(self.log_console.verticalScrollBar().maximum())

    def test_ocr(self):
        """Initiates the OCR test process."""
        self.log_message(self.t("ocr_test_log_start"))
        aciklama_loc = locate(IMAGES.get('silah_aciklama'), confidence=0.8)
        if not aciklama_loc:
            ModernMessageBox.show_warning(self.t("ocr_test_title"), self.t("ocr_test_fail"))
            return
        
        self.main_window.hide()
        time.sleep(0.5)

        try:
            # Define bounding box for OCR capture
            bbox = (aciklama_loc.x - 90, aciklama_loc.y - 100, aciklama_loc.x + 90, aciklama_loc.y + 100)
            img = ImageGrab.grab(bbox=bbox)
            
            processed_img = OCR.preprocess_image_for_ocr(img)
            test_img_path = os.path.join(os.getcwd(), "temp_ocr_capture.png")
            processed_img.save(test_img_path)
            
            best_ocr_text = ""
            # OCR dillerini sadece 'deu' ve 'eng' olarak ayarla
            langs = ['deu', 'eng']
            configs = [
                "--psm 6 --oem 3",
                "--psm 7 --oem 3",
                "--psm 11 --oem 3"
            ]
            for lang in langs:
                for config in configs:
                    try:
                        current_ocr_text = OCR.image_to_string(processed_img, lang=lang, config=config)
                        if len(current_ocr_text) > len(best_ocr_text):
                            best_ocr_text = current_ocr_text
                    except Exception as e:
                        self.log_message(f"{self.t('ocr_test_log_error')} ({lang}, {config}) {e}")
            
            ocr_text = best_ocr_text if best_ocr_text else self.t("ocr_no_text_found")

            dialog = QDialog(self)
            dialog.setWindowTitle(self.t("ocr_test_title"))
            dialog.setStyleSheet(f"""
                QDialog {{
                    background-color: {ModernColors.BG_CARD};
                    border-radius: 10px;
                }}
                QLabel {{
                    color: {ModernColors.TEXT_PRIMARY};
                    font-size: 10pt;
                }}
            """)
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)

            label_text = QLabel(self.t("ocr_test_dialog_text").format(text=ocr_text))
            label_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
            label_text.setWordWrap(True)

            img_label = QLabel()
            pixmap = QPixmap(test_img_path)
            img_label.setPixmap(pixmap.scaled(360, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            img_label.setAlignment(Qt.AlignCenter)

            layout.addWidget(img_label)
            layout.addWidget(label_text)

            ok_button = ModernButton("Tamam")
            ok_button.clicked.connect(dialog.accept)
            layout.addWidget(ok_button)

            dialog.exec_()

        except Exception as e:
            self.log_message(f'{self.t("ocr_test_log_error")} {e}')
        finally:
            self.main_window.show()

# =================================================================================
# HAUPTFENSTER & LAUNCHER
# =================================================================================
class EfsunBotMainWindow(QMainWindow):
    """Hauptfenster der EfsunBot-Anwendung mit modernem rahmenlosen Design"""
    
    def __init__(self):
        """Initialisiert das Hauptfenster mit allen UI-Komponenten"""
        super().__init__()
        # Rahmenloses Fenster mit transparentem Hintergrund für modernes Design
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Fenstertitel und Icon setzen
        self.setWindowTitle(f"EfsunBot v{VERSION}")
        # Anwendungsicon aus dem 'bilder' Verzeichnis setzen
        if os.path.exists(os.path.join(IMG_DIR, "icon.ico")):
            self.setWindowIcon(QIcon(os.path.join(IMG_DIR, "icon.ico")))
        else:
            print(f"Warnung: icon.ico nicht in '{IMG_DIR}' gefunden. Anwendung läuft ohne Icon.")
        
        # Fensterposition und -größe definieren
        self.setGeometry(150, 150, 950, 700)
        
        # Haupt-Container mit Gradient-Hintergrund
        self.container = QFrame(self)
        self.container.setStyleSheet(f"""
            background-color: qlineargradient(
                spread:pad, x1:0, y1:0, x2:1, y2:1,
                stop:0 {ModernColors.CRUST},
                stop:1 {ModernColors.MANTLE}
            );
            border-radius: 15px;
        """)
        
        # Haupt-Layout für Container
        self.main_layout = QVBoxLayout(self.container)
        self.main_layout.setContentsMargins(0, 0, 0, 0)  # Keine Ränder
        self.main_layout.setSpacing(0)  # Kein Abstand zwischen Elementen

        # Moderne Titelleiste mit Fenster-Steuerelementen
        self.title_bar = ModernTitleBar(f"EfsunBot v{VERSION}", self)
        self.title_bar.close_clicked.connect(self.close)           # Schließen-Signal verbinden
        self.title_bar.minimize_clicked.connect(self.showMinimized) # Minimieren-Signal verbinden
        self.title_bar.maximize_clicked.connect(self.toggle_maximize) # Maximieren-Signal verbinden
        
        # Gestapeltes Widget für verschiedene Ansichten (Login, Hauptanwendung)
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(f"background-color: {ModernColors.BG_DARK_END}; border-bottom-left-radius: 15px; border-bottom-right-radius: 15px;")

        # Login-Ansicht als erste Ansicht hinzufügen
        self.login_view = LoginView()
        self.login_view.login_successful.connect(self.show_main_app)  # Signal für erfolgreichen Login
        self.stacked_widget.addWidget(self.login_view)
        
        # Komponenten zum Layout hinzufügen
        self.main_layout.addWidget(self.title_bar)      # Titelleiste oben
        self.main_layout.addWidget(self.stacked_widget) # Hauptinhalt darunter
        
        # Container als zentrales Widget setzen
        self.setCentralWidget(self.container)

    def show_main_app(self, user_id, lang):
        """
        Wechselt zur Hauptanwendungsansicht nach erfolgreichem Login.
        
        Args:
            user_id: Benutzer-ID des angemeldeten Benutzers
            lang: Gewählte Sprache ('tr' oder 'de')
        """
        self.main_view = MainView(lang, self)  # Hauptansicht erstellen
        self.stacked_widget.addWidget(self.main_view)  # Zur Stapel hinzufügen
        self.stacked_widget.setCurrentWidget(self.main_view)  # Als aktuelle Ansicht setzen

    def toggle_maximize(self):
        """Wechselt zwischen maximiertem und normalem Fensterzustand."""
        if not self.isMaximized():
            self.showMaximized()  # Fenster maximieren
        else:
            self.showNormal()     # Fenster in normaler Größe anzeigen

    def closeEvent(self, event): 
        """
        Behandelt das Fenster-Schließen-Ereignis.
        Stoppt den Bot falls er läuft, bevor das Fenster geschlossen wird.
        """
        if hasattr(self, 'main_view') and self.main_view.bot_worker:
            self.main_view.stop_bot()  # Bot stoppen
        super().closeEvent(event)  # Standard-Schließen-Verhalten ausführen

if __name__ == "__main__":
    # Haupteinstiegspunkt der Anwendung
    app = QApplication(sys.argv)  # PyQt5-Anwendung erstellen
    
    # Kritische Tesseract-Prüfung beim Start
    if not TESSERACT_INSTALLED:
        # Wenn Tesseract nicht installiert ist, Fehlermeldung anzeigen und beenden
        msg = ModernMessageBox(QMessageBox.Critical,
                               LANGUAGES["tr"]["err_tesseract_critical"],
                               LANGUAGES["tr"]["err_tesseract_detail"])
        msg.exec_()
        sys.exit(1)  # Anwendung mit Fehlercode beenden
    
    # Optional: Globale Schriftart für die Anwendung setzen
    # font = QFont("Segoe UI", 9)
    # app.setFont(font)
    
    # Hauptfenster erstellen und anzeigen
    window = EfsunBotMainWindow()
    window.show()  # Fenster anzeigen
    
    # Anwendungsschleife starten und beim Beenden Exitcode zurückgeben
    sys.exit(app.exec_())



    # Şimdi Kankam Eğer Ki Fare Sürüklemeleri Fare Tıklamaları Çalışmaz İse @eskikod.py Dosyasında Çalışan Hali Var Orada OCR Hali Çalışıyor Ama Sadece 1 Tane
    # Silah Üzerinde Çalışıyor Başka Silahta Çalışmamakta Yine O Dosyayı İncele Ben Yine Bunu Geliştirmeye Çalışıyor Yine Araştırmalara Devam Ediyorum.
    # Eğer Ki Sorun Olur İse Discord Adresim: Engin.Emiroglu Yazabilirsin Yardımcı Olmaya Çalışırım.
    # Veya Kod Hakkında Tam Bilgi Sahip Olmak İstersen Veya Ben Yine Yapamazsam Birbirimiz İle Bilgilerimizi Paylaşırız. 



    # Falls Maus-Drag-Operationen oder Klicks nicht funktionieren sollten, gibt es in @eskikod.py eine funktionierende Version. Dort läuft OCR, aber nur für eine Waffe.
    # Es funktioniert nur auf einer Waffe, nicht auf anderen Waffen. Untersuche auch diese Datei, ich versuche weiterhin dies zu entwickeln und setze meine Forschungen fort.
    # Falls Probleme auftreten sollten, ist meine Discord-Adresse: Engin.Emiroglu - Du kannst mir schreiben, ich versuche zu helfen.
    # Oder falls Du vollständige Informationen über den Code haben möchtest, oder falls ich es nicht schaffen sollte, teilen wir unser Wissen miteinander. 