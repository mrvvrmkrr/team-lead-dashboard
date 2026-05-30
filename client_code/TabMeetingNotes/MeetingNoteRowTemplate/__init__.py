from ._anvil_designer import MeetingNoteRowTemplateTemplate
from anvil import *
import anvil.server

class MeetingNoteRowTemplate(MeetingNoteRowTemplateTemplate):
    """
    Geçmiş 1on1 Görüşme Notları Listesindeki her bir görüşme kartını temsil eden şablon sınıfı.
    Anvil IDE'sinde bu satır formuna şu bileşenleri ekleyin:
    - label_date: Görüşme Tarihi (örn: "Görüşme Tarihi: 29.05.2026")
    - label_topics: Konuşulan Konular
    - label_actions: Alınan Aksiyon Kararları
    - label_next_notes: Bir Sonraki Görüşme İçin Notlar
    """
    def __init__(self, **properties):
        self.init_components(**properties)
        
        # Tarih formatlama
        m_date = self.item['date']
        self.label_date.text = f"📅 Görüşme Tarihi: {m_date.strftime('%d.%m.%Y')}" if m_date else "📅 Tarih Belirtilmemiş"
        
        # Konuşulan Konular, Aksiyonlar ve Bir Sonraki Notlar
        self.label_topics.text = self.item['topics'] or "-"
        self.label_actions.text = self.item['action_items'] or "-"
        self.label_next_notes.text = self.item['next_meeting_notes'] or "-"
        
        # Eğer aksiyon veya sonraki notlar boşsa, arayüzde temiz dursun diye label başlıklarını gizleyebilir
        # veya boş tire (-) gösterebilirsiniz. Burada boş tire yöntemi seçilmiştir.
