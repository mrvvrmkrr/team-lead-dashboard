// ===== DATA & STATE =====
let team=[], tasks=[], notes1on1=[], my1on1=[], leadMtgs=[];
let selMember = "";
let currentRatings = {automation:1, performance:1};

function LS(k,v){
  if(v!==undefined){
    localStorage.setItem(k,JSON.stringify(v));
    syncSave();
  }else{
    return JSON.parse(localStorage.getItem(k))
  }
}
function today(){return new Date().toISOString().split('T')[0]}
function fmtDate(d){return d?new Date(d).toLocaleDateString('tr-TR'):'-'}

// ===== INIT =====
window.addEventListener('load', async ()=>{
  // Theme load
  if(localStorage.getItem('theme')==='light'){
    document.documentElement.classList.add('light-mode');
  }
  document.getElementById('task-due').value=today();
  document.getElementById('n-date').value=today();
  document.getElementById('my-date').value=today();
  document.getElementById('lm-date').value=today();
  if(!LS('team_members'))LS('team_members',[]);
  if(!LS('daily_tasks'))LS('daily_tasks',[]);
  if(!LS('meeting_notes'))LS('meeting_notes',[]);
  if(!LS('my_1on1'))LS('my_1on1',[]);
  if(!LS('lead_meetings'))LS('lead_meetings',[]);
  loadData();
  await syncLoad();
  checkLogin();
  initRatingBtns();
  renderAll();
});

function toggleTheme(){
  const isL=document.documentElement.classList.toggle('light-mode');
  localStorage.setItem('theme',isL?'light':'dark');
}

function loadData(){
  team=LS('team_members')||[];
  let migration=false;
  team.forEach(m=>{
    if(!m.location){
      m.location='IST - Halkalı';
      migration=true;
    }
  });
  if(migration)LS('team_members',team);
  tasks=LS('daily_tasks')||[];
  notes1on1=LS('meeting_notes')||[];
  my1on1=LS('my_1on1')||[];
  leadMtgs=LS('lead_meetings')||[];
}

function renderAll(){
  renderKanban();renderTeamList();populateDropdowns();
  if(team.length>0&&!selMember)selectMember(team[0].name);
  else if(selMember)selectMember(selMember);
  load1on1Notes();renderMy1on1();renderLeadMtgs();
  updateTeamStats();
}

// ===== RATING BUTTONS (1-10) =====
function initRatingBtns(){
  ['automation','performance'].forEach(sk=>{
    const g=document.getElementById('rg-'+sk);g.innerHTML='';
    for(let i=1;i<=10;i++){
      const b=document.createElement('button');b.className='r-btn';b.textContent=i;
      b.onclick=()=>setRating(sk,i);g.appendChild(b);
    }
  });
}
function setRating(sk,v){currentRatings[sk]=v;updRatingUI(sk,v)}
function updRatingUI(sk,v){
  currentRatings[sk]=v;
  document.querySelectorAll(`[data-skill="${sk}"] .r-btn`).forEach((b,i)=>{
    b.classList.toggle('active',i+1<=v);
  });
}

// ===== TAB SWITCHING =====
function switchTab(id,el){
  document.querySelectorAll('.tab-content').forEach(t=>t.classList.add('hidden'));
  document.getElementById(id).classList.remove('hidden');
  document.querySelectorAll('.nav-item').forEach(n=>n.classList.remove('active'));
  el.classList.add('active');
  if(id==='tab-1on1')load1on1Notes();
  if(id==='tab-my1on1')renderMy1on1();
  if(id==='tab-lead')renderLeadMtgs();
  if(id==='tab-team'&&selMember)selectMember(selMember);
}

// ===== TAB 1: KANBAN =====
function renderKanban(){
  const cT=document.getElementById('col-todo'),cP=document.getElementById('col-prog'),cD=document.getElementById('col-done'),cC=document.getElementById('col-canceled');
  cT.innerHTML='';cP.innerHTML='';cD.innerHTML='';if(cC) cC.innerHTML='';
  let ct={t:0,p:0,d:0,c:0};
  tasks.forEach((t,i)=>{
    let bc=t.priority==='Yüksek'?'badge-high':t.priority==='Orta'?'badge-medium':'badge-low';
    let arrows='';
    if(t.status==='Yapılacak'){
      arrows=`<button class="act-btn" onclick="moveTask(${i},'Yapılıyor')" title="Çalışmaya Başla"><i class="fa-solid fa-arrow-right"></i></button>
              <button class="act-btn" onclick="moveTask(${i},'İptal Edildi')" title="İptal Et"><i class="fa-solid fa-ban"></i></button>`;
      ct.t++;
    }
    else if(t.status==='Yapılıyor'){
      arrows=`<button class="act-btn" onclick="moveTask(${i},'Yapılacak')" title="Yapılacaklara Geri Al"><i class="fa-solid fa-arrow-left"></i></button>
              <button class="act-btn" onclick="moveTask(${i},'Tamamlandı')" title="Tamamla"><i class="fa-solid fa-arrow-right"></i></button>
              <button class="act-btn" onclick="moveTask(${i},'İptal Edildi')" title="İptal Et"><i class="fa-solid fa-ban"></i></button>`;
      ct.p++;
    }
    else if(t.status==='Tamamlandı'){
      arrows=`<button class="act-btn" onclick="moveTask(${i},'Yapılıyor')" title="Çalışmaya Geri Al"><i class="fa-solid fa-arrow-left"></i></button>`;
      ct.d++;
    }
    else if(t.status==='İptal Edildi'){
      arrows=`<button class="act-btn" onclick="moveTask(${i},'Yapılacak')" title="Etkinleştir / Yapılacaklara Al"><i class="fa-solid fa-arrow-rotate-left"></i></button>`;
      ct.c++;
    }
    const c=document.createElement('div');
    c.className='kanban-card' + (t.status==='Tamamlandı'?' completed':'') + (t.status==='İptal Edildi'?' canceled':'');
    
    let dateStr=`<i class="fa-regular fa-calendar"></i> ${fmtDate(t.due_date)}`;
    if(t.status==='Tamamlandı'){
      dateStr=`<i class="fa-regular fa-calendar-check" style="color:var(--ok)"></i> Bitiş: ${fmtDate(t.completed_date||t.due_date)}`;
    }
    
    c.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px"><span class="badge ${bc}">${t.priority}</span><span style="font-size:10px;color:var(--muted);white-space:nowrap">${dateStr}</span></div><div class="kanban-card-desc">${t.description}</div><div class="kanban-card-meta"><div class="kanban-card-actions">${arrows}</div><button class="act-btn del" onclick="delTask(${i})"><i class="fa-solid fa-trash-can"></i></button></div>`;
    if(t.status==='Yapılacak')cT.appendChild(c);
    else if(t.status==='Yapılıyor')cP.appendChild(c);
    else if(t.status==='Tamamlandı')cD.appendChild(c);
    else if(t.status==='İptal Edildi'&&cC)cC.appendChild(c);
  });
  document.getElementById('cnt-todo').textContent=ct.t;
  document.getElementById('cnt-prog').textContent=ct.p;
  document.getElementById('cnt-done').textContent=ct.d;
  if(document.getElementById('cnt-canceled')) document.getElementById('cnt-canceled').textContent=ct.c;
  
  if(!ct.t)cT.innerHTML='<div style="text-align:center;color:var(--muted);font-size:11px;padding:16px;border:1px dashed var(--border);border-radius:6px">İş yok</div>';
  if(!ct.p)cP.innerHTML='<div style="text-align:center;color:var(--muted);font-size:11px;padding:16px;border:1px dashed var(--border);border-radius:6px">Çalışılan iş yok</div>';
  if(!ct.d)cD.innerHTML='<div style="text-align:center;color:var(--muted);font-size:11px;padding:16px;border:1px dashed var(--border);border-radius:6px">Tamamlanan iş yok</div>';
  if(!ct.c&&cC)cC.innerHTML='<div style="text-align:center;color:var(--muted);font-size:11px;padding:16px;border:1px dashed var(--border);border-radius:6px">İptal edilen iş yok</div>';
}
function addTask(){
  const d=document.getElementById('task-desc').value.trim();
  if(!d){alert("İş tanımını boş bırakmayın.");return}
  const stat=document.getElementById('task-stat').value;
  const task={description:d,priority:document.getElementById('task-pri').value,status:stat,due_date:document.getElementById('task-due').value};
  if(stat==='Tamamlandı'){
    task.completed_date=document.getElementById('task-completed-date').value||today();
  }
  tasks.push(task);
  LS('daily_tasks',tasks);
  document.getElementById('task-desc').value='';
  document.getElementById('task-due').value=today();
  if(document.getElementById('task-completed-date')){
    document.getElementById('task-completed-date').value=today();
  }
  document.getElementById('task-stat').value='Yapılacak';
  toggleCompletedDateInput();
  renderKanban();
}
function moveTask(i,s){
  tasks[i].status=s;
  if(s==='Tamamlandı'){
    tasks[i].completed_date=today();
  } else {
    delete tasks[i].completed_date;
  }
  LS('daily_tasks',tasks);
  renderKanban();
}
function delTask(i){if(confirm("Bu görevi silmek istediğinize emin misiniz?")){tasks.splice(i,1);LS('daily_tasks',tasks);renderKanban()}}

// ===== TAB 2: TEAM =====
function renderTeamList(){
  const c=document.getElementById('team-list');c.innerHTML='';
  team.forEach(m=>{
    const d=document.createElement('div');d.className=`tm-card ${m.name===selMember?'active':''}`;
    d.innerHTML=`<div><h4>${m.name}</h4><p>${m.role||'—'}</p></div><span class="badge ${m.source_type==='Dış Kaynak'?'badge-high':'badge-low'}" style="font-size:8px">${m.source_type||'İç Kaynak'}</span>`;
    d.onclick=()=>selectMember(m.name);c.appendChild(d);
  });
}
function selectMember(name){
  selMember=name;
  document.querySelectorAll('.tm-card').forEach(c=>{const h=c.querySelector('h4');c.classList.toggle('active',h&&h.textContent===name)});
  const m=team.find(x=>x.name===name);if(!m)return;
  document.getElementById('det-name').textContent=`${m.name} — Gelişim Detayları`;
  document.getElementById('m-role').value=m.role||'';
  document.getElementById('m-start-date').value=m.start_date||'';
  document.getElementById('m-source').value=m.source_type||'İç Kaynak';
  document.getElementById('m-location').value=m.location||'IST - Halkalı';
  document.getElementById('m-products').value=m.products||'';
  document.getElementById('m-str').value=m.strengths||'';
  document.getElementById('m-dev').value=m.development_areas||'';
  document.getElementById('m-goals').value=m.goals||'';
  updRatingUI('automation',m.skill_automation||1);
  updRatingUI('performance',m.skill_performance||1);
  renderTeamMember1on1(name);
}
function saveMember(){
  if(!selMember)return;const i=team.findIndex(x=>x.name===selMember);if(i<0)return;
  team[i].role=document.getElementById('m-role').value;
  team[i].start_date=document.getElementById('m-start-date').value;
  team[i].source_type=document.getElementById('m-source').value;
  team[i].location=document.getElementById('m-location').value;
  team[i].products=document.getElementById('m-products').value;
  team[i].strengths=document.getElementById('m-str').value;
  team[i].development_areas=document.getElementById('m-dev').value;
  team[i].goals=document.getElementById('m-goals').value;
  team[i].skill_automation=currentRatings.automation;
  team[i].skill_performance=currentRatings.performance;
  LS('team_members',team);renderTeamList();populateDropdowns();updateTeamStats();alert(`${selMember} bilgileri güncellendi.`);
}
function showAddMemberModal(){document.getElementById('add-member-modal').classList.remove('hidden')}
function closeModal(){document.getElementById('add-member-modal').classList.add('hidden')}
function addMember(){
  const name=document.getElementById('new-m-name').value.trim();
  if(!name){alert("Ad Soyad zorunludur.");return}
  if(team.find(x=>x.name===name)){alert("Bu isimde bir üye zaten var.");return}
  team.push({name,role:document.getElementById('new-m-role').value,start_date:document.getElementById('new-m-start').value,source_type:document.getElementById('new-m-source').value,location:document.getElementById('new-m-location').value,products:document.getElementById('new-m-products').value,strengths:'',development_areas:'',goals:'',skill_automation:1,skill_performance:1});
  LS('team_members',team);
  document.getElementById('new-m-name').value='';document.getElementById('new-m-role').value='';document.getElementById('new-m-products').value='';
  closeModal();renderTeamList();populateDropdowns();selectMember(name);updateTeamStats();
}
function deleteSelectedMember(){
  if(!selMember)return;
  if(!confirm(`"${selMember}" ekipten çıkarılacak. Emin misiniz?`))return;
  team=team.filter(x=>x.name!==selMember);
  notes1on1=notes1on1.filter(x=>x.member!==selMember);
  LS('team_members',team);LS('meeting_notes',notes1on1);
  selMember=team.length>0?team[0].name:'';
  updateTeamStats();
  renderTeamList();populateDropdowns();
  if(selMember)selectMember(selMember);else{document.getElementById('det-name').textContent='Çalışan Detayları';document.getElementById('team-1on1-hist').innerHTML=''}
}
function renderTeamMember1on1(name){
  const c=document.getElementById('team-1on1-hist');c.innerHTML='';
  const f=notes1on1.filter(n=>n.member===name).sort((a,b)=>new Date(b.date)-new Date(a.date));
  if(!f.length){c.innerHTML='<div style="text-align:center;color:var(--muted);font-size:11px;padding:12px;border:1px dashed var(--border);border-radius:6px">Geçmiş 1-1 görüşme kaydı yok.</div>';return}
  f.forEach(n=>{
    const d=document.createElement('div');d.className='note-card';d.style.padding='10px';d.style.marginBottom='6px';
    d.innerHTML=`<div class="note-header" style="padding-bottom:4px;margin-bottom:4px"><span class="note-date" style="font-size:11px"><i class="fa-regular fa-calendar"></i> ${fmtDate(n.date)}</span></div><div><div class="note-section-title" style="margin-top:4px;font-size:9px">Konuşulanlar</div><div class="note-text" style="font-size:11px">${(n.topics||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title" style="font-size:9px">Aksiyonlar</div><div class="note-text" style="font-size:11px">${(n.action_items||'-').replace(/\n/g,'<br>')}</div></div>`;
    c.appendChild(d);
  });
}

// ===== TAB 3: 1-1 NOTES =====
function populateDropdowns(){
  const sel=document.getElementById('n-member');sel.innerHTML='';
  team.forEach(m=>{const o=document.createElement('option');o.value=m.name;o.textContent=m.name;sel.appendChild(o)});
}
function load1on1Notes(){
  const member=document.getElementById('n-member').value;
  document.getElementById('past-1on1-title').textContent=`${member||'—'} — Geçmiş 1-1 Görüşme Notları`;
  // populate date filter
  const df=document.getElementById('n-date-filter');df.innerHTML='<option value="">Tüm Tarihler</option>';
  const memberNotes=notes1on1.filter(n=>n.member===member).sort((a,b)=>new Date(b.date)-new Date(a.date));
  const dates=[...new Set(memberNotes.map(n=>n.date))];
  dates.forEach(d=>{const o=document.createElement('option');o.value=d;o.textContent=fmtDate(d);df.appendChild(o)});
  render1on1List(memberNotes);
}
function filter1on1ByDate(){
  const member=document.getElementById('n-member').value;
  const dateVal=document.getElementById('n-date-filter').value;
  let f=notes1on1.filter(n=>n.member===member).sort((a,b)=>new Date(b.date)-new Date(a.date));
  if(dateVal)f=f.filter(n=>n.date===dateVal);
  render1on1List(f);
}
function render1on1List(list){
  const c=document.getElementById('past-1on1-list');c.innerHTML='';
  if(!list.length){c.innerHTML='<div style="text-align:center;color:var(--muted);font-size:12px;padding:16px">Kayıt bulunamadı.</div>';return}
  list.forEach(n=>{
    const gi=notes1on1.indexOf(n);
    const d=document.createElement('div');d.className='note-card';
    d.innerHTML=`<div class="note-header"><span class="note-date"><i class="fa-regular fa-calendar"></i> ${fmtDate(n.date)}</span><button class="act-btn del" onclick="del1on1(${gi})"><i class="fa-solid fa-trash-can"></i></button></div><div><div class="note-section-title">Konuşulan Konular</div><div class="note-text">${(n.topics||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title">Alınan Aksiyon Kararları</div><div class="note-text">${(n.action_items||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title">Sonraki Görüşme Notları</div><div class="note-text">${(n.next_meeting_notes||'-').replace(/\n/g,'<br>')}</div></div>`;
    c.appendChild(d);
  });
}
function save1on1(){
  const member=document.getElementById('n-member').value;const topics=document.getElementById('n-topics').value.trim();
  if(!member){alert("Ekip üyesi seçin.");return}if(!topics){alert("Konuşulan konular zorunludur.");return}
  notes1on1.push({member,date:document.getElementById('n-date').value,topics,action_items:document.getElementById('n-actions').value.trim(),next_meeting_notes:document.getElementById('n-next').value.trim()});
  LS('meeting_notes',notes1on1);
  document.getElementById('n-topics').value='';document.getElementById('n-actions').value='';document.getElementById('n-next').value='';document.getElementById('n-date').value=today();
  load1on1Notes();if(selMember===member)renderTeamMember1on1(member);alert("1-1 görüşme notu kaydedildi.");
}
function del1on1(i){if(confirm("Bu görüşme kaydını silmek istediğinize emin misiniz?")){const m=notes1on1[i].member;notes1on1.splice(i,1);LS('meeting_notes',notes1on1);load1on1Notes();if(selMember===m)renderTeamMember1on1(m)}}

// ===== TAB 4: MY 1-1 (Manager) =====
function renderMy1on1(){
  const df=document.getElementById('my-date-filter');if(df)df.innerHTML='<option value="">Tüm Tarihler</option>';
  const mf=document.getElementById('my-manager-filter');if(mf)mf.innerHTML='<option value="">Tüm Kişiler</option>';
  const dl=document.getElementById('managers-datalist');if(dl)dl.innerHTML='';
  
  const sorted=my1on1.slice().sort((a,b)=>new Date(b.date)-new Date(a.date));
  
  const dates=[...new Set(sorted.map(n=>n.date))];
  dates.forEach(d=>{const o=document.createElement('option');o.value=d;o.textContent=fmtDate(d);if(df)df.appendChild(o)});
  
  const managers=[...new Set(sorted.map(n=>n.manager).filter(Boolean))];
  managers.forEach(m=>{
    const o=document.createElement('option');o.value=m;o.textContent=m;if(mf)mf.appendChild(o);
    const opt=document.createElement('option');opt.value=m;if(dl)dl.appendChild(opt);
  });
  
  renderMy1on1List(sorted);
}
function filterMy1on1(){
  const dv=document.getElementById('my-date-filter').value;
  const mv=document.getElementById('my-manager-filter').value;
  let f=my1on1.slice().sort((a,b)=>new Date(b.date)-new Date(a.date));
  if(dv)f=f.filter(n=>n.date===dv);
  if(mv)f=f.filter(n=>n.manager===mv);
  renderMy1on1List(f);
}
function renderMy1on1List(list){
  const c=document.getElementById('my-1on1-list');c.innerHTML='';
  if(!list.length){c.innerHTML='<div style="text-align:center;color:var(--muted);font-size:12px;padding:16px">Kayıt bulunamadı.</div>';return}
  list.forEach(n=>{
    const gi=my1on1.indexOf(n);
    const d=document.createElement('div');d.className='note-card';
    const mgrStr=n.manager?`<span style="margin-left:10px;font-weight:600;color:var(--pri)"><i class="fa-solid fa-user-tie"></i> ${n.manager}</span>`:'';
    d.innerHTML=`<div class="note-header"><span class="note-date"><i class="fa-regular fa-calendar"></i> ${fmtDate(n.date)}${mgrStr}</span><button class="act-btn del" onclick="delMy1on1(${gi})"><i class="fa-solid fa-trash-can"></i></button></div><div><div class="note-section-title">Konuşulan Konular</div><div class="note-text">${(n.topics||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title">Alınan Aksiyon Kararları</div><div class="note-text">${(n.action_items||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title">Sonraki Görüşme Notları</div><div class="note-text">${(n.next_meeting_notes||'-').replace(/\n/g,'<br>')}</div></div>`;
    c.appendChild(d);
  });
}
function saveMy1on1(){
  const topics=document.getElementById('my-topics').value.trim();
  if(!topics){alert("Konuşulan konular zorunludur.");return}
  const mgr=document.getElementById('my-manager').value.trim();
  my1on1.push({date:document.getElementById('my-date').value,manager:mgr,topics,action_items:document.getElementById('my-actions').value.trim(),next_meeting_notes:document.getElementById('my-next').value.trim()});
  LS('my_1on1',my1on1);
  document.getElementById('my-manager').value='';document.getElementById('my-topics').value='';document.getElementById('my-actions').value='';document.getElementById('my-next').value='';document.getElementById('my-date').value=today();
  renderMy1on1();alert("Görüşme notu kaydedildi.");
}
function delMy1on1(i){if(confirm("Bu görüşme kaydını silmek istediğinize emin misiniz?")){my1on1.splice(i,1);LS('my_1on1',my1on1);renderMy1on1()}}

// ===== TAB 5: LEAD MEETINGS =====
function renderLeadMtgs(){
  const df=document.getElementById('lm-date-filter');df.innerHTML='<option value="">Tüm Tarihler</option>';
  const sorted=leadMtgs.slice().sort((a,b)=>new Date(b.date)-new Date(a.date));
  const dates=[...new Set(sorted.map(n=>n.date))];
  dates.forEach(d=>{const o=document.createElement('option');o.value=d;o.textContent=fmtDate(d);df.appendChild(o)});
  renderLeadList(sorted);
}
function filterLeadByDate(){
  const dv=document.getElementById('lm-date-filter').value;
  let f=leadMtgs.slice().sort((a,b)=>new Date(b.date)-new Date(a.date));
  if(dv)f=f.filter(n=>n.date===dv);
  renderLeadList(f);
}
function renderLeadList(list){
  const c=document.getElementById('lead-list');c.innerHTML='';
  if(!list.length){c.innerHTML='<div style="text-align:center;color:var(--muted);font-size:12px;padding:16px">Kayıt bulunamadı.</div>';return}
  list.forEach(n=>{
    const gi=leadMtgs.indexOf(n);
    const d=document.createElement('div');d.className='lead-meeting-card';
    d.innerHTML=`<div class="lead-meeting-header"><span class="lm-badge"><i class="fa-solid fa-calendar-day"></i> ${fmtDate(n.date)}</span><button class="act-btn del" onclick="delLead(${gi})"><i class="fa-solid fa-trash-can"></i></button></div><div><div class="note-section-title" style="color:var(--pri)"><i class="fa-solid fa-comments"></i> Alınan Kararlar</div><div class="note-text" style="margin-bottom:10px;background:var(--card-inner);padding:8px;border-radius:5px;border:1px solid var(--border)">${(n.notes||'-').replace(/\n/g,'<br>')}</div><div class="note-section-title" style="color:var(--warn)"><i class="fa-solid fa-clipboard-list"></i> Koordinasyon Hazırlığı</div><div class="note-text" style="background:var(--card-inner);padding:8px;border-radius:5px;border:1px solid var(--border)">${(n.prep||'-').replace(/\n/g,'<br>')}</div></div>`;
    c.appendChild(d);
  });
}
function saveLeadMeeting(){
  const notes=document.getElementById('lm-notes').value.trim();
  if(!notes){alert("Toplantı notları zorunludur.");return}
  leadMtgs.push({date:document.getElementById('lm-date').value,notes,prep:document.getElementById('lm-prep').value.trim()});
  LS('lead_meetings',leadMtgs);
  document.getElementById('lm-notes').value='';document.getElementById('lm-prep').value='';document.getElementById('lm-date').value=today();
  renderLeadMtgs();alert("Liderler toplantı notu kaydedildi.");
}
function delLead(i){if(confirm("Bu toplantı notunu silmek istediğinize emin misiniz?")){leadMtgs.splice(i,1);LS('lead_meetings',leadMtgs);renderLeadMtgs()}}

// ===== ADDITIONAL HELPERS =====
function toggleCompletedDateInput(){
  const stat=document.getElementById('task-stat').value;
  const grp=document.getElementById('task-comp-group');
  if(stat==='Tamamlandı'){
    grp.classList.remove('hidden');
    document.getElementById('task-completed-date').value=today();
  } else {
    grp.classList.add('hidden');
  }
}

function updateTeamStats(){
  const total=team.length;
  const internal=team.filter(m=>m.source_type!=='Dış Kaynak').length;
  const external=team.filter(m=>m.source_type==='Dış Kaynak').length;
  
  if (document.getElementById('stat-total')) document.getElementById('stat-total').textContent=total;
  if (document.getElementById('stat-internal')) document.getElementById('stat-internal').textContent=internal;
  if (document.getElementById('stat-external')) document.getElementById('stat-external').textContent=external;
  
  const locs={
    "Ankara":0,
    "İzmir":0,
    "IST - Libadiye":0,
    "IST - Halkalı":0
  };
  team.forEach(m=>{
    const loc=m.location||"IST - Halkalı";
    if(locs[loc]!==undefined){
      locs[loc]++;
    }
  });
  
  const locEl = document.getElementById('stat-locations');
  if (locEl) {
    locEl.innerHTML=`
      <span><i class="fa-solid fa-location-dot"></i> Ankara: <strong>${locs["Ankara"]}</strong></span>
      <span><i class="fa-solid fa-location-dot"></i> İzmir: <strong>${locs["İzmir"]}</strong></span>
      <span><i class="fa-solid fa-location-dot"></i> Libadiye: <strong>${locs["IST - Libadiye"]}</strong></span>
      <span><i class="fa-solid fa-location-dot"></i> Halkalı: <strong>${locs["IST - Halkalı"]}</strong></span>
    `;
  }
}

// ===== SERVER SYNC & LOGIN FUNCTIONS =====
let isConnectedToServer = false;

function updateConnectionStatus(connected) {
  isConnectedToServer = connected;
  const dot = document.querySelector('#conn-status .status-dot');
  const text = document.querySelector('#conn-status .status-text');
  const statusEl = document.getElementById('conn-status');
  if (dot && text && statusEl) {
    const consent = localStorage.getItem('backup_consent');
    if (consent === 'false') {
      dot.style.backgroundColor = 'var(--warn)';
      text.textContent = 'Yerel Kayıt (Yedekleme Kapalı)';
      text.style.color = 'var(--warn)';
      statusEl.title = 'Yedekleme onayını vermediğiniz için veriler sadece tarayıcı önbelleğinde (localStorage) saklanıyor.';
      return;
    }

    if (connected) {
      dot.style.backgroundColor = 'var(--ok)';
      text.textContent = 'Bağlantı Aktif (Sunucu)';
      text.style.color = 'var(--ok)';
      statusEl.title = 'Veriler yerel SQLite veritabanına ve data/backup.zip dosyasına yedekleniyor.';
    } else {
      dot.style.backgroundColor = 'var(--warn)';
      text.textContent = 'Çevrimdışı (Tarayıcı Belleği)';
      text.style.color = 'var(--warn)';
      statusEl.title = 'Sunucuya bağlanılamadı. Veriler sadece tarayıcı önbelleğinde (localStorage) tutuluyor. Klasöre yedeklenmesi için terminalden "python3 server.py" komutunu çalıştırın ve tarayıcıda "http://localhost:8080" adresini açın.';
    }
  }
}

async function syncLoad() {
  const consent = localStorage.getItem('backup_consent');
  if (consent !== 'true') {
    updateConnectionStatus(false);
    return false;
  }

  try {
    const res = await fetch('/api/load');
    if (res.ok) {
      const data = await res.json();
      
      const serverIsEmpty = 
        (!data.team || data.team.length === 0) &&
        (!data.tasks || data.tasks.length === 0) &&
        (!data.notes1on1 || data.notes1on1.length === 0) &&
        (!data.my1on1 || data.my1on1.length === 0) &&
        (!data.leadMtgs || data.leadMtgs.length === 0);
        
      const localIsNotEmpty = 
        (team && team.length > 0) ||
        (tasks && tasks.length > 0) ||
        (notes1on1 && notes1on1.length > 0) ||
        (my1on1 && my1on1.length > 0) ||
        (leadMtgs && leadMtgs.length > 0);

      if (serverIsEmpty && localIsNotEmpty) {
        console.log("Server/backup is empty, but local storage has data. Syncing local data to server...");
        await syncSave();
        updateConnectionStatus(true);
        return true;
      }
      
      team = data.team || [];
      tasks = data.tasks || [];
      notes1on1 = data.notes1on1 || [];
      my1on1 = data.my1on1 || [];
      leadMtgs = data.leadMtgs || [];
      
      // Update local storage cache
      localStorage.setItem('team_members', JSON.stringify(team));
      localStorage.setItem('daily_tasks', JSON.stringify(tasks));
      localStorage.setItem('meeting_notes', JSON.stringify(notes1on1));
      localStorage.setItem('my_1on1', JSON.stringify(my1on1));
      localStorage.setItem('lead_meetings', JSON.stringify(leadMtgs));
      
      updateConnectionStatus(true);
      return true;
    }
  } catch (e) {
    console.error("Local DB sync load failed, using localStorage cache.", e);
    updateConnectionStatus(false);
  }
  updateConnectionStatus(false);
  return false;
}

async function syncSave() {
  const consent = localStorage.getItem('backup_consent');
  if (consent !== 'true') {
    updateConnectionStatus(false);
    return;
  }

  try {
    const res = await fetch('/api/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ team, tasks, notes1on1, my1on1, leadMtgs })
    });
    if (res.ok) {
      updateConnectionStatus(true);
    } else {
      updateConnectionStatus(false);
    }
  } catch (e) {
    console.error("Local DB sync save failed.", e);
    updateConnectionStatus(false);
  }
}

function checkLogin(){
  const user = localStorage.getItem('current_user');
  const savedUser = localStorage.getItem('saved_user');
  const loginScreen = document.getElementById('login-screen');
  const quickPanel = document.getElementById('quick-login-panel');
  const standardPanel = document.getElementById('standard-login-panel');

  if(user){
    if (loginScreen) loginScreen.classList.add('hidden');
    localStorage.setItem('saved_user', user);
    
    const nameEl = document.getElementById('user-display-name');
    if (nameEl) nameEl.textContent = user;
    
    // Initials for avatar
    const parts = user.split(' ');
    let initials = "";
    if (parts.length > 0 && parts[0]) initials += parts[0][0].toUpperCase();
    if (parts.length > 1 && parts[parts.length-1]) initials += parts[parts.length-1][0].toUpperCase();
    const avatarEl = document.getElementById('user-avatar');
    if (avatarEl) avatarEl.textContent = initials || "TL";

    // Show backup consent modal on first login if consent is not set yet
    const consent = localStorage.getItem('backup_consent');
    if (consent === null) {
      showBackupConsentModal(false);
    } else {
      // If consent is already given, trigger sync check
      if (consent === 'true') {
        syncLoad().then(() => renderAll());
      }
    }
  } else {
    if (loginScreen) loginScreen.classList.remove('hidden');
    
    if (savedUser) {
      if (quickPanel) quickPanel.classList.remove('hidden');
      if (standardPanel) standardPanel.classList.add('hidden');
      const quickNameEl = document.getElementById('quick-login-name');
      if (quickNameEl) quickNameEl.textContent = savedUser;
    } else {
      if (quickPanel) quickPanel.classList.add('hidden');
      if (standardPanel) standardPanel.classList.remove('hidden');
      const input = document.getElementById('login-username');
      if (input) {
        input.value = '';
        input.focus();
      }
    }
  }
}

function showBackupConsentModal(isManual = false) {
  const cancelBtn = document.getElementById('backup-cancel-btn');
  if (cancelBtn) {
    cancelBtn.style.display = isManual ? 'inline-flex' : 'none';
  }
  document.getElementById('backup-consent-modal').classList.remove('hidden');
}

function closeBackupConsentModal() {
  document.getElementById('backup-consent-modal').classList.add('hidden');
}

async function grantBackupConsent(approved) {
  localStorage.setItem('backup_consent', approved ? 'true' : 'false');
  document.getElementById('backup-consent-modal').classList.add('hidden');
  
  if (approved) {
    // Enable connection and save existing local data to server
    await syncSave();
  } else {
    updateConnectionStatus(false);
  }
  renderAll();
}

function login(){
  const input = document.getElementById('login-username');
  if (!input) return;
  const name = input.value.trim();
  if(!name){
    alert("Lütfen adınızı girin.");
    return;
  }
  localStorage.setItem('current_user', name);
  localStorage.setItem('saved_user', name);
  input.value = '';
  checkLogin();
}

function quickLogin() {
  const savedUser = localStorage.getItem('saved_user');
  if (savedUser) {
    localStorage.setItem('current_user', savedUser);
    checkLogin();
  }
}

function switchToNewLogin() {
  localStorage.removeItem('saved_user');
  // Keep backup_consent so that the toggle status is preserved app-wide
  checkLogin();
}

function logout(){
  if(confirm("Çıkış yapmak istediğinize emin misiniz?")){
    localStorage.removeItem('current_user');
    // Keep backup_consent so that the toggle status is preserved app-wide
    checkLogin();
  }
}
