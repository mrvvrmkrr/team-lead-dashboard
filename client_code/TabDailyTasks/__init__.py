from ._anvil_designer import TabDailyTasksTemplate
from anvil import *
import anvil.server
from datetime import date

class TabDailyTasks(TabDailyTasksTemplate):
    """
    Günlük İş Takibi (Daily Tasks) Arayüz Sınıfı.
    Anvil IDE'sinde:
    - textbox_desc: İş tanımı metin kutusu
    - dd_priority: Öncelik derecesi (Yüksek, Orta, Düşük) seçeneği
    - dd_status: Başlangıç durumu (Yapılacak, Yapılıyor, Tamamlandı)
    - dp_due_date: Bitiş tarihi seçici
    - btn_add: Ekle butonu
    - repeating_panel_tasks: İşleri listeleyecek panel (satır şablonu: TaskRowTemplate)
    """
    def __init__(self, **properties):
        self.init_components(**properties)
        
        # Öncelik ve Durum dropdown listelerini doldur
        self.dd_priority.items = ["Düşük", "Orta", "Yüksek"]
        self.dd_priority.selected_value = "Orta"
        
        self.dd_status.items = ["Yapılacak", "Yapılıyor", "Tamamlandı"]
        self.dd_status.selected_value = "Yapılacak"
        
        self.dp_due_date.date = date.today()
        
        # Görevleri listele
        self.refresh_tasks()

    def refresh_tasks(self):
        """Sunucudan güncel görev listesini çeker ve panelde gösterir."""
        tasks = anvil.server.call('get_daily_tasks')
        # Son tarihe göre sıralayıp veya önceliğe göre sıralayabilirsiniz.
        # Repeating panel'in items özelliğine atandığında Anvil her satır için bir TaskRowTemplate oluşturur.
        self.repeating_panel_tasks.items = tasks

    def btn_add_click(self, **event_args):
        """Yeni bir iş/görev ekleme butonunun tıklanma olayı"""
        desc = self.textbox_desc.text.strip() if self.textbox_desc.text else ""
        priority = self.dd_priority.selected_value
        status = self.dd_status.selected_value
        due_date = self.dp_due_date.date
        
        if not desc:
            Notification("Lütfen bir iş açıklaması giriniz!", title="Hata", style="warning").show()
            return
            
        # Sunucuya kaydet
        anvil.server.call('add_daily_task', desc, priority, status, due_date)
        
        # Arayüzü temizle ve listeyi yenile
        self.textbox_desc.text = ""
        self.dp_due_date.date = date.today()
        self.refresh_tasks()
        
        Notification("Görev başarıyla eklendi.", title="Başarılı", style="success").show()
