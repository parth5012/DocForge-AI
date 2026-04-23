/* ============================================================
   DocForge AI — Frontend Application Logic
   ============================================================ */

const API_BASE = 'http://localhost:5000/api';

// ── State ─────────────────────────────────────────────────────
let currentFileId = null;
let currentTab = 'resume';
let uploadedFile = null;
let extractedDocText = '';
let chatHistory = [];
let expCount = 0;
let eduCount = 0;
let projCount = 0;
let loadingTimer = null;

// ── Init ──────────────────────────────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
  checkApiHealth();
  setTodayDate();
  addExperience();  // Start with one entry
  addEducation();
  addProject();
});

async function checkApiHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    if (!data.gemini_key_configured) {
      document.getElementById('api-banner').classList.remove('hidden');
    }
  } catch {
    // Server not running yet — that's OK
  }
}

function setTodayDate() {
  const d = document.getElementById('p-date');
  if (d) d.valueAsDate = new Date();
}

// ── Tab Switching ─────────────────────────────────────────────
function switchTab(tab) {
  currentTab = tab;
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.getElementById(`tab-${tab}`).classList.add('active');
  document.getElementById(`panel-${tab}`).classList.add('active');
  resetResult();
}

// ── Dynamic Form Entries ──────────────────────────────────────
function addExperience() {
  expCount++;
  const id = `exp-${expCount}`;
  const html = `
    <div class="entry-card" id="${id}">
      <button class="remove-btn" onclick="removeEntry('${id}')">Remove</button>
      <div class="form-row-2">
        <div class="field">
          <label>Job Title</label>
          <input type="text" placeholder="Software Engineer" data-field="title" />
        </div>
        <div class="field">
          <label>Company</label>
          <input type="text" placeholder="Google" data-field="company" />
        </div>
      </div>
      <div class="field">
        <label>Duration</label>
        <input type="text" placeholder="Jan 2022 – Present" data-field="duration" />
      </div>
      <div class="field">
        <label>Description <span class="hint">AI will convert this to bullet points</span></label>
        <textarea rows="2" placeholder="Built RESTful APIs, led a team of 4, improved performance by 40%..." data-field="description"></textarea>
      </div>
    </div>`;
  document.getElementById('experience-list').insertAdjacentHTML('beforeend', html);
}

function addEducation() {
  eduCount++;
  const id = `edu-${eduCount}`;
  const html = `
    <div class="entry-card" id="${id}">
      <button class="remove-btn" onclick="removeEntry('${id}')">Remove</button>
      <div class="form-row-2">
        <div class="field">
          <label>Degree</label>
          <input type="text" placeholder="B.Tech — Computer Science" data-field="degree" />
        </div>
        <div class="field">
          <label>Year</label>
          <input type="text" placeholder="2020 – 2024" data-field="year" />
        </div>
      </div>
      <div class="field">
        <label>Institution</label>
        <input type="text" placeholder="MIT Institute of Technology" data-field="institution" />
      </div>
      <div class="field">
        <label>Details <span class="hint">GPA, honors, coursework (optional)</span></label>
        <input type="text" placeholder="CGPA: 8.9 / 10 · Dean's List" data-field="details" />
      </div>
    </div>`;
  document.getElementById('education-list').insertAdjacentHTML('beforeend', html);
}

function addProject() {
  projCount++;
  const id = `proj-${projCount}`;
  const html = `
    <div class="entry-card" id="${id}">
      <button class="remove-btn" onclick="removeEntry('${id}')">Remove</button>
      <div class="form-row-2">
        <div class="field">
          <label>Project Name</label>
          <input type="text" placeholder="E-Commerce Platform" data-field="name" />
        </div>
        <div class="field">
          <label>Tech Stack</label>
          <input type="text" placeholder="React, Node.js, MongoDB" data-field="tech" />
        </div>
      </div>
      <div class="field">
        <label>Description</label>
        <textarea rows="2" placeholder="Built a full-stack e-commerce app with 10k+ users..." data-field="description"></textarea>
      </div>
    </div>`;
  document.getElementById('projects-list').insertAdjacentHTML('beforeend', html);
}

function removeEntry(id) {
  const el = document.getElementById(id);
  if (el) {
    el.style.transform = 'scale(0.95)';
    el.style.opacity = '0';
    el.style.transition = 'all 0.2s ease';
    setTimeout(() => el.remove(), 200);
  }
}

// ── Collect Resume Form Data ──────────────────────────────────
function collectResumeData() {
  const g = id => document.getElementById(id)?.value?.trim() || '';

  // Experience entries
  const experience = [];
  document.querySelectorAll('#experience-list .entry-card').forEach(card => {
    const title = card.querySelector('[data-field="title"]')?.value?.trim();
    const company = card.querySelector('[data-field="company"]')?.value?.trim();
    if (title || company) {
      experience.push({
        title: title || '',
        company: company || '',
        duration: card.querySelector('[data-field="duration"]')?.value?.trim() || '',
        description: card.querySelector('[data-field="description"]')?.value?.trim() || '',
      });
    }
  });

  // Education entries
  const education = [];
  document.querySelectorAll('#education-list .entry-card').forEach(card => {
    const degree = card.querySelector('[data-field="degree"]')?.value?.trim();
    const institution = card.querySelector('[data-field="institution"]')?.value?.trim();
    if (degree || institution) {
      education.push({
        degree: degree || '',
        institution: institution || '',
        year: card.querySelector('[data-field="year"]')?.value?.trim() || '',
        details: card.querySelector('[data-field="details"]')?.value?.trim() || '',
      });
    }
  });

  // Projects
  const projects = [];
  document.querySelectorAll('#projects-list .entry-card').forEach(card => {
    const name = card.querySelector('[data-field="name"]')?.value?.trim();
    if (name) {
      projects.push({
        name,
        tech: card.querySelector('[data-field="tech"]')?.value?.trim() || '',
        description: card.querySelector('[data-field="description"]')?.value?.trim() || '',
      });
    }
  });

  return {
    name: g('r-name'),
    job_title: g('r-title'),
    email: g('r-email'),
    phone: g('r-phone'),
    location: g('r-location'),
    linkedin: g('r-linkedin'),
    github: g('r-github'),
    technical_skills: g('r-tech-skills'),
    soft_skills: g('r-soft-skills'),
    extra_prompt: g('r-extra-prompt'),
    experience,
    education,
    projects,
  };
}

// ── Generate Resume ───────────────────────────────────────────
async function generateResume() {
  const userData = collectResumeData();
  if (!userData.name) {
    showToast('Please enter your full name', 'error');
    document.getElementById('r-name').focus();
    return;
  }

  showLoading('Generating your resume...', 'Creating ATS-friendly content with Gemini');

  try {
    const res = await fetch(`${API_BASE}/generate/resume`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userData }),
    });
    const data = await res.json();

    hideLoading();

    if (!data.success) throw new Error(data.error || 'Generation failed');

    currentFileId = data.fileId;
    const name = userData.name.replace(/\s+/g, '_');
    document.getElementById('download-filename').value = `${name}_Resume.docx`;
    document.getElementById('result-title').textContent = 'Resume Ready! 🎉';
    document.getElementById('result-subtitle').textContent = `Professional resume for ${userData.name}`;

    renderResumePreview(data.preview, userData);
    showResult();
    showToast('Resume generated successfully!', 'success');
  } catch (err) {
    hideLoading();
    showToast(err.message, 'error');
  }
}

function renderResumePreview(preview, userData) {
  const container = document.getElementById('result-preview');
  let html = '';

  if (preview.summary) {
    html += `<div class="preview-section">
      <div class="preview-section-title">📝 Summary</div>
      <div class="preview-section-content">${preview.summary}</div>
    </div>`;
  }

  if (preview.skills?.technical?.length) {
    html += `<div class="preview-section">
      <div class="preview-section-title">⚡ Technical Skills</div>
      <div class="preview-section-content">${preview.skills.technical.join(' • ')}</div>
    </div>`;
  }

  if (preview.experience?.length) {
    html += `<div class="preview-section">
      <div class="preview-section-title">💼 Experience (${preview.experience.length} entries)</div>
      <div class="preview-section-content">${preview.experience.map(e => `${e.title} @ ${e.company}`).join('<br/>')}</div>
    </div>`;
  }

  container.innerHTML = html || '<p style="color:#64748b">Preview not available. Download to view.</p>';
}

// ── Generate Practical File ───────────────────────────────────
async function generatePractical() {
  const g = id => document.getElementById(id)?.value?.trim() || '';
  const expName = g('p-exp-name');

  if (!expName) {
    showToast('Please enter the experiment name / topic', 'error');
    document.getElementById('p-exp-name').focus();
    return;
  }

  const userData = {
    college: g('p-college'),
    department: g('p-dept'),
    subject: g('p-subject'),
    student_name: g('p-student-name'),
    roll_no: g('p-roll'),
    semester: g('p-semester'),
    academic_year: g('p-year'),
    exp_no: g('p-exp-no') || '1',
    date: g('p-date'),
    experiment_name: expName,
    language: document.getElementById('p-language').value,
    topic_area: document.getElementById('p-topic-area').value,
    extra_instructions: g('p-extra'),
  };

  showLoading('Generating practical file...', 'Writing theory, code & viva with Gemini');

  try {
    const res = await fetch(`${API_BASE}/generate/practical`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userData }),
    });
    const data = await res.json();

    hideLoading();
    if (!data.success) throw new Error(data.error || 'Generation failed');

    currentFileId = data.fileId;
    const safeExp = expName.replace(/[^a-zA-Z0-9]/g, '_').slice(0, 30);
    document.getElementById('download-filename').value = `Practical_${safeExp}.docx`;
    document.getElementById('result-title').textContent = 'Practical File Ready! 🔬';
    document.getElementById('result-subtitle').textContent = `Experiment: ${expName}`;

    renderPracticalPreview(data.preview);
    showResult();
    showToast('Practical file generated!', 'success');
  } catch (err) {
    hideLoading();
    showToast(err.message, 'error');
  }
}

function renderPracticalPreview(preview) {
  const container = document.getElementById('result-preview');
  let html = '';

  if (preview.aim) {
    html += `<div class="preview-section">
      <div class="preview-section-title">🎯 Aim</div>
      <div class="preview-section-content">${preview.aim}</div>
    </div>`;
  }
  if (preview.result) {
    html += `<div class="preview-section">
      <div class="preview-section-title">✅ Result</div>
      <div class="preview-section-content">${preview.result}</div>
    </div>`;
  }
  if (preview.viva_questions?.length) {
    html += `<div class="preview-section">
      <div class="preview-section-title">❓ Viva (${preview.viva_questions.length} questions)</div>
      <div class="preview-section-content">${preview.viva_questions.map(v => v.question).join('<br/>')}</div>
    </div>`;
  }

  container.innerHTML = html || '<p style="color:#64748b">Preview not available. Download to view.</p>';
}

// ── File Upload (Edit Tab) ────────────────────────────────────
function handleDragOver(e) {
  e.preventDefault();
  document.getElementById('upload-zone').classList.add('drag-over');
}
function handleDragLeave(e) {
  document.getElementById('upload-zone').classList.remove('drag-over');
}
function handleDrop(e) {
  e.preventDefault();
  document.getElementById('upload-zone').classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) processFile(file);
}
function handleFileSelect(e) {
  const file = e.target.files[0];
  if (file) processFile(file);
}

async function processFile(file) {
  if (!file.name.endsWith('.docx')) {
    showToast('Only .docx files are supported', 'error');
    return;
  }
  uploadedFile = file;

  // Show file chip
  document.getElementById('file-name-display').textContent = file.name;
  document.getElementById('file-info').classList.remove('hidden');

  // Extract text preview
  try {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/extract`, { method: 'POST', body: formData });
    const data = await res.json();
    if (data.success) {
      extractedDocText = data.data.full_text;
      document.getElementById('file-word-count').textContent = `${data.data.word_count} words`;
      document.getElementById('doc-preview-text').textContent =
        extractedDocText.slice(0, 800) + (extractedDocText.length > 800 ? '...' : '');
      document.getElementById('extracted-preview').classList.remove('hidden');

      // Add initial chat message
      addChatMsg(`Document loaded! "${file.name}" (${data.data.word_count} words). Ask me anything about it or request edits.`, 'bot');
    }
  } catch {
    showToast('Could not read file content', 'error');
  }
}

function removeFile() {
  uploadedFile = null;
  extractedDocText = '';
  document.getElementById('file-name-display').textContent = '';
  document.getElementById('file-info').classList.add('hidden');
  document.getElementById('extracted-preview').classList.add('hidden');
  document.getElementById('file-input').value = '';
}

// ── Apply Preset ──────────────────────────────────────────────
function applyPreset(text) {
  document.getElementById('edit-instruction').value = text;
  document.getElementById('edit-instruction').focus();
}

// ── Edit DOCX ─────────────────────────────────────────────────
async function editDocx() {
  if (!uploadedFile) {
    showToast('Please upload a .docx file first', 'error');
    return;
  }
  const instruction = document.getElementById('edit-instruction').value.trim();
  if (!instruction) {
    showToast('Please enter edit instructions', 'error');
    document.getElementById('edit-instruction').focus();
    return;
  }

  showLoading('Editing your document...', 'AI is applying your instructions');

  try {
    const formData = new FormData();
    formData.append('file', uploadedFile);
    formData.append('instruction', instruction);

    const res = await fetch(`${API_BASE}/edit`, { method: 'POST', body: formData });
    const data = await res.json();

    hideLoading();
    if (!data.success) throw new Error(data.error || 'Edit failed');

    currentFileId = data.fileId;
    const baseName = uploadedFile.name.replace('.docx', '');
    document.getElementById('download-filename').value = `${baseName}_edited.docx`;
    document.getElementById('result-title').textContent = 'Edits Applied! ✏️';
    document.getElementById('result-subtitle').textContent = `"${uploadedFile.name}" has been updated`;

    const container = document.getElementById('result-preview');
    container.innerHTML = `<div class="preview-section">
      <div class="preview-section-title">📄 Edited Content Preview</div>
      <div class="preview-section-content" style="white-space:pre-wrap">${data.preview?.edited_text || 'Edit applied successfully.'}</div>
    </div>`;

    showResult();
    showToast('Document edited successfully!', 'success');
  } catch (err) {
    hideLoading();
    showToast(err.message, 'error');
  }
}

// ── Chat ──────────────────────────────────────────────────────
async function sendChat() {
  const input = document.getElementById('chat-input');
  const msg = input.value.trim();
  if (!msg) return;

  if (!extractedDocText) {
    addChatMsg('Please upload a document first to chat about it!', 'bot');
    return;
  }

  input.value = '';
  addChatMsg(msg, 'user');
  chatHistory.push({ role: 'user', content: msg });

  // typing indicator
  const typingId = 'typing-' + Date.now();
  const chat = document.getElementById('chat-messages');
  chat.insertAdjacentHTML('beforeend', `<div class="chat-msg bot" id="${typingId}" style="opacity:0.6">Thinking...</div>`);
  chat.scrollTop = chat.scrollHeight;

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        documentText: extractedDocText,
        message: msg,
        history: chatHistory,
      }),
    });
    const data = await res.json();
    document.getElementById(typingId)?.remove();

    if (data.success) {
      addChatMsg(data.reply, 'bot');
      chatHistory.push({ role: 'assistant', content: data.reply });
    } else {
      addChatMsg('Sorry, something went wrong.', 'bot');
    }
  } catch {
    document.getElementById(typingId)?.remove();
    addChatMsg('Could not reach the server.', 'bot');
  }
}

function addChatMsg(text, role) {
  const chat = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

// ── Download ──────────────────────────────────────────────────
async function downloadFile() {
  if (!currentFileId) return;
  let filename = document.getElementById('download-filename').value.trim() || 'document.docx';
  if (!filename.endsWith('.docx')) filename += '.docx';

  const url = `${API_BASE}/download/${currentFileId}?name=${encodeURIComponent(filename)}`;

  const btn = document.getElementById('btn-download');
  btn.textContent = 'Downloading...';
  btn.disabled = true;

  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error('Download failed');
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
    showToast(`Downloaded: ${filename}`, 'success');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Download .docx`;
    btn.disabled = false;
  }
}

// ── Result Panel ──────────────────────────────────────────────
function showResult() {
  const panel = document.getElementById('result-panel');
  panel.classList.remove('hidden');
  panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function resetResult() {
  document.getElementById('result-panel').classList.add('hidden');
  currentFileId = null;
}

// ── Loading Overlay ───────────────────────────────────────────
function showLoading(title = 'AI is working...', sub = 'Please wait') {
  document.getElementById('loading-title').textContent = title;
  document.getElementById('loading-sub').textContent = sub;
  document.getElementById('loading-overlay').classList.remove('hidden');

  // Reset steps
  ['step-1','step-2','step-3','step-4'].forEach(id => {
    const el = document.getElementById(id);
    el.classList.remove('active', 'done');
  });
  document.getElementById('step-1').classList.add('active');

  // Animate steps
  const steps = ['step-1','step-2','step-3','step-4'];
  let i = 0;
  loadingTimer = setInterval(() => {
    if (i > 0) {
      document.getElementById(steps[i-1]).classList.remove('active');
      document.getElementById(steps[i-1]).classList.add('done');
    }
    if (i < steps.length) {
      document.getElementById(steps[i]).classList.add('active');
      i++;
    } else {
      clearInterval(loadingTimer);
    }
  }, 1800);
}

function hideLoading() {
  clearInterval(loadingTimer);
  document.getElementById('loading-overlay').classList.add('hidden');
}

// ── Toast Notifications ───────────────────────────────────────
function showToast(message, type = 'info') {
  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'all 0.3s ease';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(30px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}
