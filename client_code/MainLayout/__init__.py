from ._anvil_designer import MainLayoutTemplate
from anvil import *
import anvil.server
from ..TabDailyTasks import TabDailyTasks
from ..TabTeamDevelopment import TabTeamDevelopment
from ..TabMeetingNotes import TabMeetingNotes

class MainLayout(MainLayoutTemplate):
    """
    Ana Arayüz Tasarımı. Sol menü (Sidebar) ile modüller arası geçişi yönetir.
    Anvil IDE'sinde:
    - Sidebar'da 3 adet Button ekleyin: button_tasks, button_team, button_1on1
    - Ana bölmeye 1 adet ColumnPanel ekleyin: content_panel
    """
    def __init__(self, **properties):
        # Set Form properties and Data Binding.
        self.init_components(**properties)
        
        # Dashboard açılışında varsayılan olarak Günlük İş Takibi (Daily Tasks) sekmesini aç
        self.navigate_to(TabDailyTasks(), self.button_tasks)
        
    def navigate_to(self, content_form, active_button):
        """
        Ana içerik panelini temizler ve seçilen yeni Form'u ekler.
        Butonların renklerini aktif/pasif durumuna göre ayarlar.
        """
        # İçerik panelini temizle ve yeni formu yükle
        self.content_panel.clear()
        self.content_panel.add_component(content_form)
        
        # Buton stillerini güncelle (Aktif butona belirgin arka plan/yazı rengi verilir)
        # Anvil Material Design 3 renk temalarına göre uyarlanmıştır.
        buttons = [self.button_tasks, self.button_team, self.button_1on1]
        for btn in buttons:
            if btn == active_button:
                btn.role = 'filled-button' # Koyu/vurgulu stil
                btn.background = '#1E293B' # Slate koyu mavi tonu
                btn.foreground = '#FFFFFF'
            else:
                btn.role = 'button' # Standart/silik stil
                btn.background = 'transparent'
                btn.foreground = '#475569' # Soft gri tonu

    def button_tasks_click(self, **event_args):
        """Günlük İş Takibi butonuna tıklanma olayı"""
        self.navigate_to(TabDailyTasks(), self.button_tasks)

    def button_team_click(self, **event_args):
        """Ekip Gelişim Takibi butonuna tıklanma olayı"""
        self.navigate_to(TabTeamDevelopment(), self.button_team)

    def button_1on1_click(self, **event_args):
        """1on1 Görüşme Notları butonuna tıklanma olayı"""
        self.navigate_to(TabMeetingNotes(), self.button_1on1)
