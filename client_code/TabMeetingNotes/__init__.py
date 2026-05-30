from ._anvil_designer import TabMeetingNotesTemplate
from anvil import *
import anvil.server
from datetime import date

class TabMeetingNotes(TabMeetingNotesTemplate):
    """
    1on1 Görüşme Notları (1-on-1 Meeting Notes) Arayüz Sınıfı.
    Anvil IDE'sinde:
    - dd_1on1_member: Ekip üyesini seçmek için Dropdown
    - dp_1on1_date: Görüşme Tarihi seçici
    - textarea_1on1_topics: Konuşulan Konular (TextArea)
    - textarea_1on1_actions: Alınan Aksiyon Kararları (TextArea)
    - textarea_1on1_next_notes: Bir Sonraki Görüşme İçin Notlar (TextArea)
    - btn_save_1on1: Görüşmeyi Kaydet Butonu
    - repeating_panel_notes: Geçmiş görüşme notlarını listeleyen panel (satır şablonu: MeetingNoteRowTemplate)
    """
    def __init__(self, **properties):
        self.init_components(**properties)
        
        # Tarihi bugüne ayarla
        self.dp_1on1_date.date = date.today()
        
        # Ekip üyelerini yükle
        self.load_members()
        
    def load_members(self):
        """Dropdown'ı ekip üyeleri ile doldurur."""
        members = anvil.server.call('get_team_members')
        self.dd_1on1_member.items = [(m['name'], m['name']) for m in members]
        
        # Eğer ekip üyesi varsa ilk üyeyi seçip geçmiş notlarını getir
        if len(members) > 0:
            first_member = members[0]['name']
            self.dd_1on1_member.selected_value = first_member
            self.refresh_past_notes(first_member)

    def refresh_past_notes(self, member_name):
        """Seçilen ekip üyesine ait geçmiş 1on1 notlarını çeker ve repeating panelde gösterir."""
        if member_name:
            past_notes = anvil.server.call('get_meeting_notes', member_name)
            self.repeating_panel_notes.items = past_notes
        else:
            self.repeating_panel_notes.items = []

    def dd_1on1_member_change(self, **event_args):
        """Dropdown'dan farklı bir ekip üyesi seçildiğinde geçmiş notları güncelle."""
        selected_name = self.dd_1on1_member.selected_value
        self.refresh_past_notes(selected_name)

    def btn_save_1on1_click(self, **event_args):
        """Görüşme notunu sunucuya kaydeder."""
        selected_name = self.dd_1on1_member.selected_value
        note_date = self.dp_1on1_date.date
        topics = self.textarea_1on1_topics.text.strip() if self.textarea_1on1_topics.text else ""
        actions = self.textarea_1on1_actions.text.strip() if self.textarea_1on1_actions.text else ""
        next_notes = self.textarea_1on1_next_notes.text.strip() if self.textarea_1on1_next_notes.text else ""
        
        if not selected_name:
            Notification("Lütfen bir ekip üyesi seçin!", title="Hata", style="warning").show()
            return
            
        if not topics:
            Notification("Konuşulan konular alanı boş bırakılamaz!", title="Hata", style="warning").show()
            return
            
        # Sunucuya kaydet
        anvil.server.call('add_meeting_note', selected_name, note_date, topics, actions, next_notes)
        
        # Arayüzü temizle
        self.textarea_1on1_topics.text = ""
        self.textarea_1on1_actions.text = ""
        self.textarea_1on1_next_notes.text = ""
        self.dp_1on1_date.date = date.today()
        
        # Geçmiş notları yenile
        self.refresh_past_notes(selected_name)
        
        Notification("Görüşme notu başarıyla kaydedildi.", title="Başarılı", style="success").show()
