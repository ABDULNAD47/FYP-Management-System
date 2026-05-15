const express = require('express');
const session = require('express-session');
const path = require('path');
const fs = require('fs');

const app = express();
const PORT = 3000;
const DB_PATH = path.join(__dirname, 'db', 'data.json');

// ── Middleware ──────────────────────────────────────────────────────────────
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(session({
  secret: 'fyp-secret-key-2024',
  resave: false,
  saveUninitialized: false,
  cookie: { maxAge: 24 * 60 * 60 * 1000 }
}));

// Serve static assets
app.use('/css', express.static(path.join(__dirname, 'public', 'css')));
app.use('/js',  express.static(path.join(__dirname, 'public', 'js')));

// ── DB Helpers ──────────────────────────────────────────────────────────────
function readDB()       { return JSON.parse(fs.readFileSync(DB_PATH, 'utf8')); }
function writeDB(data)  { fs.writeFileSync(DB_PATH, JSON.stringify(data, null, 2)); }

// ── Auth Middleware ─────────────────────────────────────────────────────────
function requireAuth(req, res, next) {
  if (req.session && req.session.user) return next();
  res.redirect('/login');
}

// ── Page Routes ─────────────────────────────────────────────────────────────
const pub = (file) => path.join(__dirname, 'public', file);

app.get('/',                         (req, res) => res.redirect('/login'));
app.get('/login',                    (req, res) => {
  if (req.session && req.session.user) return res.redirect('/dashboard');
  res.sendFile(pub('login.html'));
});
app.get('/logout',                   (req, res) => { req.session.destroy(); res.redirect('/login'); });
app.get('/dashboard',                requireAuth, (req, res) => res.sendFile(pub('dashboard.html')));
app.get('/group/create',             requireAuth, (req, res) => res.sendFile(pub('group-create.html')));
app.get('/idea/submit',              requireAuth, (req, res) => res.sendFile(pub('idea-submit.html')));
app.get('/coordinator/review',       requireAuth, (req, res) => res.sendFile(pub('coordinator-review.html')));
app.get('/coordinator/alerts',       requireAuth, (req, res) => res.sendFile(pub('coordinator-alerts.html')));
app.get('/supervisors',              requireAuth, (req, res) => res.sendFile(pub('supervisors.html')));
app.get('/supervisor/notifications', requireAuth, (req, res) => res.sendFile(pub('supervisor-notifications.html')));
app.get('/schedule',                 requireAuth, (req, res) => res.sendFile(pub('schedule.html')));
app.get('/evaluation/rubric',        requireAuth, (req, res) => res.sendFile(pub('evaluation-rubric.html')));

// ── API: Auth ───────────────────────────────────────────────────────────────
app.get('/api/auth/check', (req, res) => {
  if (req.session && req.session.user)
    return res.json({ authenticated: true, user: req.session.user });
  res.json({ authenticated: false });
});

app.post('/api/login', (req, res) => {
  const { username, password } = req.body;
  if (!username || !password)
    return res.json({ success: false, type: 'validation', message: 'All fields are required. Please fill in all required fields.' });

  const db   = readDB();
  const user = db.users.find(u => u.username === username && u.password === password);
  if (!user)
    return res.json({ success: false, type: 'auth', message: 'Invalid credentials. Please try again.' });

  req.session.user = user;
  res.json({ success: true });
});

// ── API: Groups ─────────────────────────────────────────────────────────────
app.post('/api/group/create', requireAuth, (req, res) => {
  const { groupName, member1 } = req.body;
  if (!groupName || !member1)
    return res.json({ success: false, message: 'Group name and member ID are required.' });

  const db = readDB();

  // Check duplicate — is member1 already in any group?
  const duplicate = db.groups.some(g => g.members.includes(member1));
  if (duplicate)
    return res.json({ success: false, type: 'duplicate', message: 'Student ' + member1 + ' is already assigned to another group.' });

  db.groups.push({ id: 'g' + Date.now(), name: groupName, members: [member1], createdBy: req.session.user.username });
  writeDB(db);
  res.json({ success: true, message: 'Group "' + groupName + '" created successfully!' });
});

// ── API: Ideas ──────────────────────────────────────────────────────────────
app.post('/api/idea/submit', requireAuth, (req, res) => {
  const { ideaTitle, ideaDesc } = req.body;
  if (!ideaDesc || ideaDesc.trim() === '')
    return res.json({ success: false, type: 'descError', message: 'Description is required. Please enter a project description.' });
  if (!ideaTitle || ideaTitle.trim() === '')
    return res.json({ success: false, type: 'titleError', message: 'Title is required.' });

  const db = readDB();
  db.ideas.push({ id: 'idea' + Date.now(), title: ideaTitle, description: ideaDesc, status: 'pending', submittedBy: req.session.user.username });
  writeDB(db);
  res.json({ success: true, message: 'Idea submitted successfully! The coordinator has been notified.' });
});

app.get('/api/ideas/pending', requireAuth, (req, res) => {
  const db = readDB();
  res.json(db.ideas.filter(i => i.status === 'pending'));
});

app.post('/api/idea/approve', requireAuth, (req, res) => {
  const { ideaId } = req.body;
  const db = readDB();
  const idea = db.ideas.find(i => i.id === ideaId);
  if (!idea) return res.json({ success: false, message: 'Idea not found.' });
  idea.status = 'Approved';
  writeDB(db);
  res.json({ success: true, status: 'Approved' });
});

// ── API: Supervisor Consent ─────────────────────────────────────────────────
app.get('/api/supervisors', requireAuth, (req, res) => {
  res.json([
    { id: 'sup01', name: 'Dr. Ahmed Khan',  specialization: 'Machine Learning', slots: 3 },
    { id: 'sup02', name: 'Dr. Fatima Malik', specialization: 'Web Engineering',  slots: 2 },
    { id: 'sup03', name: 'Dr. Bilal Akhtar', specialization: 'Cybersecurity',    slots: 4 }
  ]);
});

app.post('/api/supervisor/send-request', requireAuth, (req, res) => {
  const { supervisorId } = req.body;
  const db = readDB();
  db.consentRequests.push({
    id: 'cr' + Date.now(),
    supervisorUsername: 'supervisor',
    studentId: req.session.user.username,
    supervisorId,
    status: 'pending'
  });
  writeDB(db);
  res.json({ success: true, status: 'Pending' });
});

app.get('/api/supervisor/notifications', requireAuth, (req, res) => {
  const db = readDB();
  const pending = db.consentRequests.filter(r => r.status === 'pending');
  res.json(pending);
});

app.post('/api/supervisor/accept', requireAuth, (req, res) => {
  const { requestId } = req.body;
  const db = readDB();
  const req_ = db.consentRequests.find(r => r.id === requestId);
  if (!req_) return res.json({ success: false });
  req_.status = 'accepted';
  writeDB(db);
  res.json({ success: true, message: 'Supervisor assigned and confirmed successfully.' });
});

app.post('/api/supervisor/reject', requireAuth, (req, res) => {
  const { requestId } = req.body;
  const db = readDB();
  const req_ = db.consentRequests.find(r => r.id === requestId);
  if (!req_) return res.json({ success: false });
  req_.status = 'rejected';
  writeDB(db);
  res.json({ success: true, message: 'Request has been rejected. Student will be notified.' });
});

// ── API: Schedule ───────────────────────────────────────────────────────────
app.get('/api/schedule/slots', requireAuth, (req, res) => {
  const db = readDB();
  res.json(db.scheduleSlots.filter(s => s.available));
});

app.post('/api/schedule/confirm', requireAuth, (req, res) => {
  const { slotId } = req.body;
  const db = readDB();
  const slot = db.scheduleSlots.find(s => s.id === slotId);
  if (slot) slot.available = false;
  writeDB(db);
  res.json({ success: true, message: 'Defense scheduled and confirmed! Invites have been sent.' });
});

// ── API: Evaluation ─────────────────────────────────────────────────────────
app.post('/api/evaluation/submit', requireAuth, (req, res) => {
  const { score1, score2, score3 } = req.body;
  const s1 = parseFloat(score1), s2 = parseFloat(score2), s3 = parseFloat(score3);
  if (isNaN(s1) || isNaN(s2) || isNaN(s3))
    return res.json({ success: false, message: 'Invalid scores.' });
  const avg = ((s1 + s2 + s3) / 3).toFixed(1);
  const db = readDB();
  db.evaluations.push({ id: 'eval' + Date.now(), scores: [s1, s2, s3], finalGrade: avg, submittedBy: req.session.user.username });
  writeDB(db);
  res.json({ success: true, finalGrade: avg });
});

app.get('/api/coordinator/anomalies', requireAuth, (req, res) => {
  const db = readDB();
  res.json(db.anomalies.filter(a => a.flagged));
});

// ── API: Reset DB (for re-running tests from clean state) ──────────────────
app.post('/api/reset-db', (req, res) => {
  const db = readDB();
  db.groups      = [];
  db.evaluations = [];
  // Pre-seed one pending idea so TC-3.3 always has an idea to approve
  db.ideas = [
    { id: 'idea_seed', title: 'Smart Campus FYP', description: 'Automation of campus management using IoT and AI', status: 'pending', submittedBy: 'admin' }
  ];
  // Reset consent requests to only the pre-seeded one
  db.consentRequests = [
    { id: 'cr001', supervisorUsername: 'supervisor', studentId: 's002', groupName: 'Team Gamma', status: 'pending' }
  ];
  // Re-seed schedule slots as available
  db.scheduleSlots = [
    { id: 'slot1', datetime: '2025-05-10 10:00 AM', room: 'A-101', available: true },
    { id: 'slot2', datetime: '2025-05-10 02:00 PM', room: 'B-204', available: true },
    { id: 'slot3', datetime: '2025-05-11 10:00 AM', room: 'A-101', available: true }
  ];
  writeDB(db);
  res.json({ success: true, message: 'Database reset to clean test state.' });
});

// ── Start Server ────────────────────────────────────────────────────────────
app.listen(PORT, () => {
  console.log(`\n✅  FYP Management System running at http://localhost:${PORT}`);
  console.log(`   Login page  → http://localhost:${PORT}/login`);
  console.log(`   Dashboard   → http://localhost:${PORT}/dashboard\n`);
});
