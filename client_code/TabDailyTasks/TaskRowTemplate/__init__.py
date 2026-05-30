from ._anvil_designer import TaskRowTemplateTemplate
from anvil import *
import anvil.server

class TaskRowTemplate(TaskRowTemplateTemplate):
    """
    Günlük İş Takibi tablosunun her bir satırını temsil eden şablon sınıfı.
    Anvil IDE'sinde bu satır formuna şu bileşenleri ekleyin:
    - label_desc: Görev açıklaması
    - label_priority: Öncelik derecesi etiketi
    - dd_status_row: Durum güncelleme açılır menüsü
    - label_due_date: Bitiş tarihi etiketi
    - btn_delete_row: Görevi silme butonu
    """
    def __init__(self, **properties):
        self.init_components(**properties)
        
        # self.item, repeating panel tarafından sağlanan Data Table satır nesnesidir (row).
        self.label_desc.text = self.item['description']
        
        # Son gün formatlama
        due = self.item['due_date']
        self.label_due_date.text = due.strftime("%d.%m.%Y") if due else "-"
        
        # Öncelik görselleştirmesi (renklendirme)
        priority = self.item['priority']
        self.label_priority.text = f"● {priority}"
        if priority == "Yüksek":
            self.label_priority.foreground = "#EF4444" # Canlı Kırmızı
        elif priority == "Orta":
            self.label_priority.foreground = "#F59E0B" # Sıcak Amber
        else:
            self.label_priority.foreground = "#10B981" # Zümrüt Yeşili
            
        # Durum ayarları
        self.dd_status_row.items = ["Yapılacak", "Yapılıyor", "Tamamlandı"]
        self.dd_status_row.selected_value = self.item['status']
        
        # Tamamlanan işlerin üzerini çizelim (Görsel kalite için)
        self.style_status(self.item['status'])

    def style_status(self, status):
        """Görev durumuna göre metin stillerini ayarlar."""
        if status == "Tamamlandı":
            self.label_desc.foreground = "#94A3B8" # Slate soluk gri
            # Not: Anvil'de yazı üstünü çizmek için custom css kullanılabilir veya italik yapılabilir.
            self.label_desc.italic = True
        else:
            self.label_desc.foreground = "#1E293B" # Koyu renk
            self.label_desc.italic = False

    def dd_status_row_change(self, **event_args):
        """Satırdaki durum dropdown'ı değiştirildiğinde tetiklenir."""
        new_status = self.dd_status_row.selected_value
        
        # Sunucu tarafında veri tabanını güncelle
        anvil.server.call('update_daily_task', self.item.get_id(), new_status)
        
        self.style_status(new_status)
        Notification(f"Görev durumu '{new_status}' olarak güncellendi.", title="Bilgi", style="info").show()

    def btn_delete_row_click(self, **event_args):
        """Görevi silme butonunun tıklanma olayı"""
        confirm_delete = confirm("Bu görevi silmek istediğinize emin misiniz?")
        if confirm_delete:
            # Sunucudan sil
            anvil.server.call('delete_daily_task', self.item.get_id())
            # Üst panele (TabDailyTasks) listeyi yenilemesi için haber ver
            self.parent.raise_event('x-refresh')
            # Veya satırı arayüzden kaldır
            self.remove_from_parent()
            Notification("Görev silindi.", title="Bilgi", style="warning").show()
