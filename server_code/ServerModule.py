import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime, date

# =====================================================================
# SERVER MODULE - DATABASE OPERATIONS (SERVER-SIDE)
# =====================================================================

# 15 Kişilik Örnek Ekip Verisi (Veri tabanı boş ise otomatik yüklenir)
INITIAL_TEAM_MEMBERS = [
    {"name": "Ahmet Yılmaz", "role": "Senior Test Automation Engineer", "strengths": "Selenium, Python, CI/CD pipelines", "development_areas": "Kubernetes, Performance Testing", "goals": "OKRs: Otomasyon kapsama oranını %85'e çıkarmak, takım içi mentorluk yapmak.", "skills": {"ui": 5, "api": 4, "performance": 3, "automation": 5, "mobile": 3}},
    {"name": "Elif Demir", "role": "API Test Specialist", "strengths": "Postman, RestAssured, API Security", "development_areas": "UI Automation, Load Testing", "goals": "OKRs: API test otomasyonunu Jenkins'e entegre etmek.", "skills": {"ui": 2, "api": 5, "performance": 2, "automation": 4, "mobile": 1}},
    {"name": "Mehmet Kaya", "role": "QA Automation Engineer", "strengths": "Playwright, TypeScript, Git", "development_areas": "API Testing, Mocking services", "goals": "OKRs: Playwright ile regresyon test süresini %30 azaltmak.", "skills": {"ui": 4, "api": 3, "performance": 2, "automation": 4, "mobile": 2}},
    {"name": "Zeynep Çelik", "role": "Mobile QA Engineer", "strengths": "Appium, Swift, Espresso", "development_areas": "Backend testing, API Contract tests", "goals": "OKRs: Android/iOS mobil test otomasyonunu stabil hale getirmek.", "skills": {"ui": 3, "api": 3, "performance": 1, "automation": 4, "mobile": 5}},
    {"name": "Can Özkan", "role": "Performance & Load Test Engineer", "strengths": "JMeter, K6, Grafana, Linux", "development_areas": "Functional automation, Python coding", "goals": "OKRs: Kritik mikroservislerin yük testlerini tamamlamak.", "skills": {"ui": 1, "api": 4, "performance": 5, "automation": 3, "mobile": 1}},
    {"name": "Buse Şahin", "role": "Manual Test Specialist / Business Analyst", "strengths": "Exploratory Testing, Jira, Test Case Design", "development_areas": "Python coding, API Testing using Postman", "goals": "OKRs: Jira Xray entegrasyonu ve test senaryolarının optimizasyonu.", "skills": {"ui": 5, "api": 2, "performance": 1, "automation": 1, "mobile": 4}},
    {"name": "Gökhan Aydın", "role": "Junior QA Automation Engineer", "strengths": "Java, Selenium, TestNG", "development_areas": "CI/CD, API Testing, Performance Testing", "goals": "OKRs: Java/Selenium yetkinliğini geliştirmek ve API testlerine başlamak.", "skills": {"ui": 3, "api": 2, "performance": 1, "automation": 3, "mobile": 2}},
    {"name": "Merve Kurt", "role": "Senior Quality Assurance Lead", "strengths": "Test Strategy, Quality Metrics, Team coordination", "development_areas": "Hands-on Automation scripting", "goals": "OKRs: Şirket içi test süreç olgunluk seviyesini (TMMi) artırmak.", "skills": {"ui": 4, "api": 4, "performance": 3, "automation": 3, "mobile": 3}},
    {"name": "Deniz Yıldız", "role": "QA Automation Engineer", "strengths": "C#, SpecFlow, Selenium", "development_areas": "Mobile Testing, JMeter Load tests", "goals": "OKRs: SpecFlow ile BDD yapısını oturtmak.", "skills": {"ui": 4, "api": 3, "performance": 2, "automation": 4, "mobile": 2}},
    {"name": "Esra Polat", "role": "API & Integration Tester", "strengths": "SoapUI, Postman, SQL, XML/JSON", "development_areas": "UI Automation (Selenium/Playwright)", "goals": "OKRs: Integration test süitini otomatik hale getirmek.", "skills": {"ui": 2, "api": 5, "performance": 2, "automation": 3, "mobile": 1}},
    {"name": "Onur Öztürk", "role": "Junior Manual Tester", "strengths": "Functional Testing, Bug Reporting, Fast Learner", "development_areas": "Coding, Automation basics", "goals": "OKRs: Python ve temel test otomasyonu öğrenmek.", "skills": {"ui": 4, "api": 1, "performance": 1, "automation": 1, "mobile": 3}},
    {"name": "Selin Bulut", "role": "QA Engineer (Mobile/Web)", "strengths": "Manual Mobile Testing, Charles Proxy, UI/UX Verification", "development_areas": "Appium Automation, Java", "goals": "OKRs: Mobil test otomasyon senaryoları yazmaya başlamak.", "skills": {"ui": 4, "api": 2, "performance": 1, "automation": 2, "mobile": 4}},
    {"name": "Kerem Arslan", "role": "DevOps & QA Engineer", "strengths": "Docker, Jenkins, GitLab CI, Python scripting", "development_areas": "Manual Exploratory testing", "goals": "OKRs: Test ortamlarının Dockerized yapıya dönüştürülmesi.", "skills": {"ui": 2, "api": 4, "performance": 3, "automation": 4, "mobile": 2}},
    {"name": "Derya Yavuz", "role": "QA Automation Specialist", "strengths": "Cypress, JavaScript, Mocha", "development_areas": "Mobile automation (Appium)", "goals": "OKRs: Cypress ile frontend testlerinin CI hattına entegrasyonu.", "skills": {"ui": 5, "api": 3, "performance": 1, "automation": 4, "mobile": 1}},
    {"name": "Barış Güler", "role": "Performance Test Specialist", "strengths": "Locust, Python, Monitoring (Prometheus)", "development_areas": "Security Testing, OWASP", "goals": "OKRs: Locust tabanlı yük test altyapısının kurulması.", "skills": {"ui": 1, "api": 3, "performance": 5, "automation": 4, "mobile": 1}},
]

@anvil.server.callable
def get_team_members():
    """
    Tüm ekip üyelerini döner.
    Veri tabanında üye yoksa, varsayılan 15 ekip üyesini otomatik olarak oluşturur (Seed Data).
    """
    members = app_tables.team_members.search()
    if len(members) == 0:
        # Veri tabanını 15 kişilik ekip ile doldur
        for item in INITIAL_TEAM_MEMBERS:
            app_tables.team_members.add_row(
                name=item["name"],
                role=item["role"],
                strengths=item["strengths"],
                development_areas=item["development_areas"],
                goals=item["goals"],
                skill_ui=item["skills"]["ui"],
                skill_api=item["skills"]["api"],
                skill_performance=item["skills"]["performance"],
                skill_automation=item["skills"]["automation"],
                skill_mobile=item["skills"]["mobile"]
            )
        members = app_tables.team_members.search()
    return members

@anvil.server.callable
def update_team_member(name, role, strengths, development_areas, goals, skill_ui, skill_api, skill_performance, skill_automation, skill_mobile):
    """
    Ekip üyesinin detaylarını ve yetkinlik matrisini günceller.
    """
    member_row = app_tables.team_members.get(name=name)
    if member_row:
        member_row.update(
            role=role,
            strengths=strengths,
            development_areas=development_areas,
            goals=goals,
            skill_ui=int(skill_ui),
            skill_api=int(skill_api),
            skill_performance=int(skill_performance),
            skill_automation=int(skill_automation),
            skill_mobile=int(skill_mobile)
        )
        return True
    return False

@anvil.server.callable
def get_daily_tasks():
    """
    Tüm günlük işleri döner.
    """
    return app_tables.daily_tasks.search()

@anvil.server.callable
def add_daily_task(description, priority, status, due_date):
    """
    Yeni bir günlük iş ekler.
    due_date datetime.date tipinde olmalıdır.
    """
    # due_date kontrolü (boş gelebilir)
    if due_date and isinstance(due_date, str):
        try:
            due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        except ValueError:
            due_date = None
            
    new_row = app_tables.daily_tasks.add_row(
        description=description,
        priority=priority,
        status=status,
        due_date=due_date
    )
    return new_row

@anvil.server.callable
def update_daily_task(row_id, status):
    """
    Bir işin durumunu günceller.
    """
    # Anvil'de doğrudan get(id=...) veya app_tables.daily_tasks.get_by_id(id) kullanılabilir.
    # Burada row nesnesini veya id'yi güncelleyebiliriz.
    task_row = app_tables.daily_tasks.get_by_id(row_id)
    if task_row:
        task_row.update(status=status)
        return True
    return False

@anvil.server.callable
def delete_daily_task(row_id):
    """
    Bir işi veri tabanından siler.
    """
    task_row = app_tables.daily_tasks.get_by_id(row_id)
    if task_row:
        task_row.delete()
        return True
    return False

@anvil.server.callable
def get_meeting_notes(member_name):
    """
    Seçilen ekip üyesine ait 1on1 görüşme notlarını kronolojik olarak (en yeni en üstte) döner.
    """
    member_row = app_tables.team_members.get(name=member_name)
    if not member_row:
        return []
    
    # Görüşme notlarını çeker
    notes = app_tables.meeting_notes.search(
        tables.order_by("date", ascending=False),
        member=member_row
    )
    return notes

@anvil.server.callable
def add_meeting_note(member_name, note_date, topics, action_items, next_meeting_notes):
    """
    Seçilen ekip üyesi ile yapılan görüşmeye dair not ekler.
    """
    member_row = app_tables.team_members.get(name=member_name)
    if not member_row:
        raise ValueError(f"Ekip üyesi bulunamadı: {member_name}")
        
    if note_date and isinstance(note_date, str):
        try:
            note_date = datetime.strptime(note_date, "%Y-%m-%d").date()
        except ValueError:
            note_date = date.today()
    elif not note_date:
        note_date = date.today()
        
    new_row = app_tables.meeting_notes.add_row(
        member=member_row,
        date=note_date,
        topics=topics,
        action_items=action_items,
        next_meeting_notes=next_meeting_notes
    )
    return new_row
