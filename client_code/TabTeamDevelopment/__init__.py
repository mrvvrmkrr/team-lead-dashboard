from ._anvil_designer import TabTeamDevelopmentTemplate
from anvil import *
import anvil.server

class TabTeamDevelopment(TabTeamDevelopmentTemplate):
    """
    Ekip Gelişim Takibi (Team Development Tracker) Arayüz Sınıfı.
    Anvil IDE'sinde:
    - dd_member_select: Ekip üyesini seçmek için Dropdown
    - textbox_role: Çalışanın Mevcut Rolü/Kıdemi (TextBox)
    - textarea_strengths: Güçlü Yönleri (TextArea)
    - textarea_dev_areas: Gelişmesi Gereken Alanlar (TextArea)
    - textarea_goals: Hedefleri (OKRs/KPIs) (TextArea)
    - dd_skill_ui: UI Yetkinlik Puanı Dropdown (1,2,3,4,5)
    - dd_skill_api: API Yetkinlik Puanı Dropdown (1,2,3,4,5)
    - dd_skill_performance: Performance Yetkinlik Puanı Dropdown (1,2,3,4,5)
    - dd_skill_automation: Automation Yetkinlik Puanı Dropdown (1,2,3,4,5)
    - dd_skill_mobile: Mobile Yetkinlik Puanı Dropdown (1,2,3,4,5)
    - btn_save_member: Güncellemeleri Kaydetme Butonu
    """
    def __init__(self, **properties):
        self.init_components(**properties)
        
        # Puanlama dropdown'larının seçeneklerini 1-5 arası yap
        skill_scores = [1, 2, 3, 4, 5]
        self.dd_skill_ui.items = skill_scores
        self.dd_skill_api.items = skill_scores
        self.dd_skill_performance.items = skill_scores
        self.dd_skill_automation.items = skill_scores
        self.dd_skill_mobile.items = skill_scores
        
        # Ekip üyelerini yükle
        self.load_members()
        
    def load_members(self):
        """Ekip üyelerini sunucudan yükler ve dropdown'a aktarır."""
        self.members = anvil.server.call('get_team_members')
        # Dropdown'da gösterilecek isimler listesi
        self.dd_member_select.items = [(m['name'], m['name']) for m in self.members]
        
        # Eğer ekipte üye varsa ilk üyeyi otomatik seç
        if len(self.members) > 0:
            first_member_name = self.members[0]['name']
            self.dd_member_select.selected_value = first_member_name
            self.show_member_details(first_member_name)

    def show_member_details(self, member_name):
        """Seçilen çalışanın bilgilerini ve yetkinlik matrisini form alanlarına doldurur."""
        # Filtreleyerek seçilen çalışanın satır nesnesine ulaşalım
        selected_member = next((m for m in self.members if m['name'] == member_name), None)
        
        if selected_member:
            self.textbox_role.text = selected_member['role']
            self.textarea_strengths.text = selected_member['strengths']
            self.textarea_dev_areas.text = selected_member['development_areas']
            self.textarea_goals.text = selected_member['goals']
            
            # Yetkinlik puanlarını doldur (Veri tabanında Yoksa varsayılan 1 yapılır)
            self.dd_skill_ui.selected_value = selected_member['skill_ui'] or 1
            self.dd_skill_api.selected_value = selected_member['skill_api'] or 1
            self.dd_skill_performance.selected_value = selected_member['skill_performance'] or 1
            self.dd_skill_automation.selected_value = selected_member['skill_automation'] or 1
            self.dd_skill_mobile.selected_value = selected_member['skill_mobile'] or 1

    def dd_member_select_change(self, **event_args):
        """Dropdown'dan farklı bir çalışan seçildiğinde detayları güncelle."""
        selected_name = self.dd_member_select.selected_value
        self.show_member_details(selected_name)

    def btn_save_member_click(self, **event_args):
        """Seçilen çalışanın bilgilerini veri tabanına kaydeder."""
        selected_name = self.dd_member_select.selected_value
        
        if not selected_name:
            Notification("Herhangi bir çalışan seçili değil!", title="Hata", style="warning").show()
            return
            
        role = self.textbox_role.text
        strengths = self.textarea_strengths.text
        dev_areas = self.textarea_dev_areas.text
        goals = self.textarea_goals.text
        
        skill_ui = self.dd_skill_ui.selected_value
        skill_api = self.dd_skill_api.selected_value
        skill_performance = self.dd_skill_performance.selected_value
        skill_automation = self.dd_skill_automation.selected_value
        skill_mobile = self.dd_skill_mobile.selected_value
        
        # Sunucu tarafında güncelle
        success = anvil.server.call(
            'update_team_member',
            selected_name, role, strengths, dev_areas, goals,
            skill_ui, skill_api, skill_performance, skill_automation, skill_mobile
        )
        
        if success:
            Notification(f"{selected_name} bilgileri başarıyla güncellendi.", title="Başarılı", style="success").show()
            # Yerel veriyi güncellemek için listeyi arka planda yeniden yükleyelim
            self.members = anvil.server.call('get_team_members')
        else:
            Notification("Güncelleme sırasında bir hata oluştu.", title="Hata", style="danger").show()
