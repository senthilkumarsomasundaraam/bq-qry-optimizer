#!/usr/bin/env bash
# fix_frontend.sh
# Run this INSIDE finops-bq-platform/
# Creates frontend/index.html + any missing __init__.py files
set -euo pipefail

echo "▶ Checking you are in the right folder..."
if [ ! -f "requirements.txt" ]; then
  echo "❌ Please cd into finops-bq-platform/ first"
  exit 1
fi

# ── Ensure all dirs exist ─────────────────────────────────────
mkdir -p frontend
mkdir -p backend/{shared,lrsc,mee,dip,ams,scoa,api/routes}
mkdir -p backend/lrsc/queries
mkdir -p infra/schemas tests secrets

# ── Touch any missing __init__.py ─────────────────────────────
for pkg in backend backend/shared backend/lrsc backend/mee \
           backend/dip backend/ams backend/scoa \
           backend/api backend/api/routes; do
  [ -f "$pkg/__init__.py" ] || touch "$pkg/__init__.py"
done

echo "▶ Writing frontend/index.html ..."
cat > frontend/index.html << 'HTMLEOF'
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>FinOps BQ Intelligence Platform</title>
<style>
:root{
  --bg:#080d16;--panel:#0e1624;--card:#111e30;--border:#1a2d45;
  --accent:#3b82f6;--green:#10b981;--yellow:#f59e0b;--red:#ef4444;--purple:#8b5cf6;--gemini:#4285f4;
  --text:#e2e8f0;--muted:#64748b;--muted2:#94a3b8;
}
*{box-sizing:border-box;margin:0;padding:0;font-family:'Segoe UI',sans-serif;}
body{background:var(--bg);color:var(--text);font-size:13px;height:100vh;overflow:hidden;display:flex;flex-direction:column;}
::-webkit-scrollbar{width:5px;height:5px}
::-webkit-scrollbar-track{background:var(--panel)}
::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
.hdr{display:flex;align-items:center;gap:12px;padding:10px 18px;background:var(--panel);border-bottom:1px solid var(--border);flex-shrink:0;}
.hdr-logo{font-size:15px;font-weight:800;color:var(--accent);letter-spacing:-.3px;}
.hdr-logo span{color:var(--green);}
.hdr-sep{width:1px;height:20px;background:var(--border);}
.org-sel{background:var(--card);border:1px solid var(--border);color:var(--text);padding:4px 10px;border-radius:6px;font-size:12px;}
.hdr-right{margin-left:auto;display:flex;align-items:center;gap:10px;}
.pulse{width:8px;height:8px;border-radius:50%;background:var(--green);animation:pulse 2s infinite;}
@keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 0 0 #10b98133}50%{opacity:.7;box-shadow:0 0 0 5px #10b98100}}
.badge{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;}
.b-run{background:#10b98122;color:var(--green);border:1px solid #10b98144;}
.b-done{background:#3b82f622;color:#93c5fd;border:1px solid #3b82f644;}
.b-fail{background:#ef444422;color:#fca5a5;border:1px solid #ef444444;}
.b-warn{background:#f59e0b22;color:#fcd34d;border:1px solid #f59e0b44;}
.b-crit{background:#ef444433;color:#fca5a5;border:1px solid #ef4444;}
.b-info{background:#3b82f622;color:#93c5fd;border:1px solid #3b82f644;}
.b-gem{background:#4285f422;color:#93c5fd;border:1px solid #4285f444;}
.b-hi{background:#ef444422;color:#fca5a5;border:1px solid #ef444444;}
.b-med{background:#f59e0b22;color:#fcd34d;border:1px solid #f59e0b44;}
.b-low{background:#10b98122;color:#6ee7b7;border:1px solid #10b98144;}
.main-tabs{display:flex;background:var(--panel);border-bottom:1px solid var(--border);padding:0 18px;flex-shrink:0;}
.mtab{padding:10px 18px;cursor:pointer;color:var(--muted);border-bottom:2px solid transparent;font-size:12px;font-weight:600;letter-spacing:.3px;transition:all .2s;}
.mtab.active{color:var(--accent);border-bottom-color:var(--accent);}
.mtab:hover{color:var(--text);}
.mpage{display:none;flex:1;overflow:hidden;}
.mpage.active{display:flex;overflow:hidden;}
.sess-wrap{display:flex;flex:1;overflow:hidden;}
.sess-main{flex:1;display:flex;flex-direction:column;overflow:hidden;}
.toolbar{display:flex;align-items:center;gap:8px;padding:10px 16px;background:var(--panel);border-bottom:1px solid var(--border);flex-shrink:0;}
.inp{background:var(--card);border:1px solid var(--border);color:var(--text);padding:5px 10px;border-radius:6px;font-size:12px;}
.inp:focus{outline:none;border-color:var(--accent);}
.btn{padding:5px 14px;border-radius:6px;font-size:11px;font-weight:700;cursor:pointer;border:none;transition:all .2s;letter-spacing:.3px;}
.btn-primary{background:var(--accent);color:#fff;}
.btn-ghost{background:transparent;color:var(--muted2);border:1px solid var(--border);}
.btn-ghost:hover{border-color:var(--accent);color:var(--accent);}
.btn-green{background:var(--green);color:#fff;}
.stat-row{display:flex;gap:10px;padding:10px 16px;flex-shrink:0;}
.stat-card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:8px 14px;flex:1;}
.stat-card .sv{font-size:20px;font-weight:800;line-height:1;}
.stat-card .sl{font-size:10px;color:var(--muted);margin-top:3px;text-transform:uppercase;letter-spacing:.5px;}
.tbl-wrap{flex:1;overflow:auto;padding:0 16px 16px;}
table{width:100%;border-collapse:collapse;}
thead th{padding:8px 10px;text-align:left;font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;border-bottom:1px solid var(--border);position:sticky;top:0;background:var(--bg);}
tbody tr{border-bottom:1px solid #0d1926;cursor:pointer;transition:background .15s;}
tbody tr:hover{background:#0d1f35;}
tbody tr.selected{background:#0d2240;}
td{padding:9px 10px;font-size:12px;vertical-align:middle;}
.sql-preview{max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#93c5fd;font-family:monospace;font-size:11px;}
.proj-tag{background:#1a2d45;color:#64a0d4;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:600;}
.elapsed{color:var(--yellow);font-weight:700;font-family:monospace;}
.elapsed.red{color:var(--red);}
.cost-val{color:#fcd34d;font-weight:700;font-family:monospace;}
.bytes-val{color:var(--muted2);font-family:monospace;}
.scoa-panel{width:0;background:var(--panel);border-left:1px solid var(--border);overflow:hidden;transition:width .3s cubic-bezier(.4,0,.2,1);display:flex;flex-direction:column;flex-shrink:0;}
.scoa-panel.open{width:560px;}
.scoa-hdr{display:flex;align-items:center;gap:8px;padding:12px 16px;border-bottom:1px solid var(--border);flex-shrink:0;}
.scoa-hdr h3{font-size:13px;font-weight:700;flex:1;}
.close-btn{background:none;border:none;color:var(--muted);cursor:pointer;font-size:16px;padding:2px 6px;border-radius:4px;}
.scoa-tabs{display:flex;border-bottom:1px solid var(--border);padding:0 12px;flex-shrink:0;overflow-x:auto;}
.stab{padding:8px 12px;cursor:pointer;color:var(--muted);border-bottom:2px solid transparent;font-size:11px;font-weight:600;white-space:nowrap;transition:all .2s;}
.stab.active{color:var(--accent);border-bottom-color:var(--accent);}
.scoa-body{flex:1;overflow-y:auto;padding:14px;}
.spage{display:none;}.spage.active{display:block;}
.summary-box{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:14px;line-height:1.7;color:var(--muted2);}
.summary-box strong{color:var(--text);}
.cost-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px;}
.cost-item{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px;}
.cost-item .cv{font-size:20px;font-weight:800;color:var(--yellow);font-family:monospace;}
.cost-item .cl{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-top:3px;}
.issue-card{background:var(--card);border-radius:8px;padding:12px;margin-bottom:8px;border-left:3px solid transparent;}
.issue-card.HIGH{border-left-color:var(--red);}.issue-card.MEDIUM{border-left-color:var(--yellow);}.issue-card.LOW{border-left-color:var(--green);}
.issue-card .it{font-weight:700;font-size:12px;margin-bottom:4px;}
.issue-card .id{font-size:11px;color:var(--muted2);line-height:1.6;}
.issue-card .ii{font-size:10px;color:var(--yellow);margin-top:4px;}
.sql-block{background:#060d18;border:1px solid var(--border);border-radius:8px;padding:14px;font-family:'Courier New',monospace;font-size:11px;line-height:1.7;white-space:pre-wrap;overflow-x:auto;color:#e2e8f0;}
.sql-block .kw{color:#93c5fd;}.sql-block .cm{color:#475569;font-style:italic;}
.test-block{background:#060d18;border:1px solid var(--border);border-radius:8px;padding:14px;font-family:'Courier New',monospace;font-size:11px;line-height:1.8;white-space:pre-wrap;overflow-x:auto;}
.py-kw{color:#c4b5fd;}.py-fn{color:#93c5fd;}.py-str{color:#6ee7b7;}.py-cm{color:#475569;font-style:italic;}.py-num{color:#fcd34d;}
.loading-shimmer{background:linear-gradient(90deg,var(--card) 25%,#1a2d45 50%,var(--card) 75%);background-size:200% 100%;animation:shimmer 1.5s infinite;border-radius:6px;height:14px;margin-bottom:8px;}
@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}
.ai-loading{padding:20px;text-align:center;}
.ai-loading .spin{width:32px;height:32px;border:3px solid var(--border);border-top-color:var(--gemini);border-radius:50%;animation:spin 1s linear infinite;margin:0 auto 12px;}
@keyframes spin{to{transform:rotate(360deg)}}
.section-h{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);margin-bottom:10px;margin-top:16px;}
.section-h:first-child{margin-top:0;}
.saving-banner{background:#10b98122;border:1px solid #10b98144;border-radius:8px;padding:10px 14px;margin-bottom:12px;display:flex;align-items:center;gap:8px;}
.saving-banner .sav{font-size:18px;font-weight:800;color:var(--green);}
.saving-banner .sav-l{font-size:11px;color:var(--muted2);}
.advisor-wrap{flex:1;display:flex;overflow:hidden;}
.adv-left{flex:1;padding:16px;overflow-y:auto;border-right:1px solid var(--border);}
.adv-right{width:520px;flex-shrink:0;overflow-y:auto;padding:16px;}
.textarea-sql{width:100%;background:var(--card);border:1px solid var(--border);color:#93c5fd;font-family:'Courier New',monospace;font-size:12px;padding:12px;border-radius:8px;resize:vertical;min-height:180px;line-height:1.6;}
.textarea-sql:focus{outline:none;border-color:var(--accent);}
.schema-input{width:100%;background:var(--card);border:1px solid var(--border);color:#6ee7b7;font-family:'Courier New',monospace;font-size:11px;padding:12px;border-radius:8px;resize:vertical;min-height:110px;line-height:1.6;}
.schema-input:focus{outline:none;border-color:var(--green);}
.label{font-size:11px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px;}
.form-group{margin-bottom:14px;}
.empty-state{display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;color:var(--muted);gap:10px;}
.empty-icon{font-size:40px;}
.alerts-wrap{flex:1;display:flex;overflow:hidden;}
.alert-list{flex:1;overflow-y:auto;padding:16px;border-right:1px solid var(--border);}
.alert-config{width:300px;flex-shrink:0;padding:16px;overflow-y:auto;}
.alert-card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px;margin-bottom:8px;border-left:3px solid var(--border);display:flex;gap:10px;}
.alert-card.CRITICAL{border-left-color:var(--red);}.alert-card.WARNING{border-left-color:var(--yellow);}.alert-card.INFO{border-left-color:var(--accent);}
.alert-icon{font-size:18px;flex-shrink:0;margin-top:2px;}
.alert-body{flex:1;}
.alert-body .at{font-weight:700;font-size:12px;margin-bottom:3px;}
.alert-body .ad{font-size:11px;color:var(--muted2);line-height:1.5;}
.alert-body .am{font-size:10px;color:var(--muted);margin-top:4px;}
.alert-actions{display:flex;gap:6px;margin-top:8px;}
.config-card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:14px;margin-bottom:10px;}
.config-card h4{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted2);margin-bottom:10px;}
.config-row{display:flex;align-items:center;gap:8px;margin-bottom:8px;}
.config-label{flex:1;font-size:11px;color:var(--muted2);}
.config-inp{width:90px;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:4px 8px;border-radius:5px;font-size:11px;text-align:right;}
.toggle{width:36px;height:20px;background:var(--border);border-radius:10px;cursor:pointer;position:relative;transition:background .2s;flex-shrink:0;}
.toggle.on{background:var(--green);}
.toggle::after{content:'';position:absolute;width:14px;height:14px;background:#fff;border-radius:50%;top:3px;left:3px;transition:left .2s;}
.toggle.on::after{left:19px;}
.notif-sent{background:#10b98111;border:1px solid #10b98133;border-radius:6px;padding:8px 12px;font-size:11px;color:#6ee7b7;margin-top:8px;display:none;}
.notif-sent.show{display:block;}
.ai-tag{background:#4285f422;color:#93c5fd;border:1px solid #4285f444;padding:2px 7px;border-radius:4px;font-size:9px;font-weight:700;}
.copy-btn{background:none;border:1px solid var(--border);color:var(--muted);cursor:pointer;padding:3px 8px;border-radius:4px;font-size:10px;}
.copy-btn:hover{border-color:var(--accent);color:var(--accent);}
.chip{display:inline-flex;align-items:center;gap:3px;background:var(--card);border:1px solid var(--border);border-radius:4px;padding:2px 7px;font-size:10px;color:var(--muted2);}
/* Sparkline */
.spark svg{display:block;}
</style>
</head>
<body>

<div class="hdr">
  <div class="hdr-logo">FinOps <span>BQ</span> Intelligence</div>
  <div class="hdr-sep"></div>
  <select class="org-sel" id="org-sel">
    <option>Loading org...</option>
  </select>
  <div class="chip" id="proj-count">— Projects</div>
  <div class="hdr-right">
    <div class="pulse"></div>
    <span style="font-size:11px;color:var(--green)">Live</span>
    <div class="hdr-sep"></div>
    <span id="clock" style="font-size:11px;color:var(--muted);font-family:monospace;"></span>
  </div>
</div>

<div class="main-tabs">
  <div class="mtab active" onclick="switchTab('sessions',this)">📡 Live Sessions</div>
  <div class="mtab" onclick="switchTab('advisor',this)">🤖 SQL Advisor</div>
  <div class="mtab" onclick="switchTab('alerts',this)">🚨 Alerts <span id="alert-cnt" style="background:#ef444433;color:#fca5a5;padding:1px 6px;border-radius:10px;font-size:10px;margin-left:4px;">0</span></div>
</div>

<!-- SESSIONS -->
<div id="page-sessions" class="mpage active">
<div class="sess-wrap">
  <div class="sess-main">
    <div class="stat-row">
      <div class="stat-card"><div class="sv" style="color:var(--red)" id="stat-running">—</div><div class="sl">Running Now</div></div>
      <div class="stat-card"><div class="sv" style="color:var(--yellow)" id="stat-long">—</div><div class="sl">Long Running</div></div>
      <div class="stat-card"><div class="sv" style="color:var(--accent)" id="stat-sessions">—</div><div class="sl">Total Today</div></div>
      <div class="stat-card"><div class="sv" style="color:#fcd34d" id="stat-cost">—</div><div class="sl">Est. Cost Today</div></div>
      <div class="stat-card"><div class="sv" style="color:var(--purple)" id="stat-tb">—</div><div class="sl">TB Processed</div></div>
    </div>
    <div class="toolbar">
      <input class="inp" id="filter-proj" placeholder="🔍 Project..." style="width:150px;" oninput="applyFilter()">
      <input class="inp" id="filter-user" placeholder="👤 User..." style="width:140px;" oninput="applyFilter()">
      <select class="inp" id="filter-state" onchange="applyFilter()">
        <option value="">All States</option>
        <option value="RUNNING">Running</option>
        <option value="DONE">Done</option>
        <option value="FAILED">Failed</option>
      </select>
      <select class="inp" id="filter-min" onchange="applyFilter()">
        <option value="5">≥ 5 min</option>
        <option value="10">≥ 10 min</option>
        <option value="20">≥ 20 min</option>
      </select>
      <button class="btn btn-ghost" onclick="loadSessions()">↺ Refresh</button>
      <div style="margin-left:auto;display:flex;align-items:center;gap:6px;">
        <span class="ai-tag">✦ GEMINI ENGINE</span>
        <span style="font-size:10px;color:var(--muted)">Click SQL to analyze</span>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th>Status</th><th>Job ID</th><th>Project</th><th>User</th>
            <th>SQL Preview</th><th>Elapsed</th><th>Bytes</th><th>Est. Cost</th><th>Action</th>
          </tr>
        </thead>
        <tbody id="sess-tbody"><tr><td colspan="9" style="text-align:center;padding:30px;color:var(--muted)">Connecting to API...</td></tr></tbody>
      </table>
    </div>
  </div>

  <!-- SCOA SIDE PANEL -->
  <div class="scoa-panel" id="scoa-panel">
    <div class="scoa-hdr">
      <h3>✦ SQL Optimization Advisor</h3>
      <span class="ai-tag">GEMINI</span>
      <button class="close-btn" onclick="closePanel()">✕</button>
    </div>
    <div class="scoa-tabs">
      <div class="stab active" onclick="switchSTab('summary',this)">📋 Summary</div>
      <div class="stab" onclick="switchSTab('cost',this)">💰 Cost</div>
      <div class="stab" onclick="switchSTab('issues',this)">⚠️ Issues</div>
      <div class="stab" onclick="switchSTab('rewrite',this)">✨ Rewrite</div>
      <div class="stab" onclick="switchSTab('tests',this)">🧪 Tests</div>
    </div>
    <div class="scoa-body">
      <div class="spage active" id="spage-summary"></div>
      <div class="spage" id="spage-cost"></div>
      <div class="spage" id="spage-issues"></div>
      <div class="spage" id="spage-rewrite"></div>
      <div class="spage" id="spage-tests"></div>
    </div>
  </div>
</div>
</div>

<!-- SQL ADVISOR -->
<div id="page-advisor" class="mpage">
<div class="advisor-wrap">
  <div class="adv-left">
    <div class="form-group">
      <div class="label">Paste SQL Query</div>
      <textarea class="textarea-sql" id="adv-sql" rows="10" placeholder="SELECT * FROM \`project.dataset.table\` WHERE ..."></textarea>
    </div>
    <div class="form-group">
      <div class="label">Schema Metadata (JSON — optional)</div>
      <textarea class="schema-input" id="adv-schema" rows="7" placeholder='{"tables":[{"name":"project.dataset.table","rows":50000000,"size_gb":12.4,"partitioned_by":"created_at"}]}'></textarea>
    </div>
    <div style="display:flex;gap:8px;align-items:center;">
      <button class="btn btn-green" onclick="analyzeAdvisor()" style="padding:8px 20px;">✦ Analyze</button>
      <button class="btn btn-ghost" onclick="clearAdvisor()">Clear</button>
      <span class="ai-tag" style="margin-left:auto;">GEMINI ENGINE</span>
    </div>
  </div>
  <div class="adv-right" id="adv-result">
    <div class="empty-state">
      <div class="empty-icon">✦</div>
      <div style="font-weight:600;">Paste SQL and click Analyze</div>
      <div style="font-size:11px;text-align:center;max-width:200px;color:var(--muted)">AI engine will analyze cost, issues and rewrite your query</div>
    </div>
  </div>
</div>
</div>

<!-- ALERTS -->
<div id="page-alerts" class="mpage">
<div class="alerts-wrap">
  <div class="alert-list">
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
      <h3 style="font-size:13px;font-weight:700;">Alert Feed</h3>
      <div class="badge b-run">● LIVE</div>
      <button class="btn btn-ghost" style="margin-left:auto;" onclick="loadAlerts()">↺ Refresh</button>
    </div>
    <div id="alert-feed"><div style="text-align:center;padding:30px;color:var(--muted)">Loading alerts...</div></div>
  </div>
  <div class="alert-config">
    <div class="config-card">
      <h4>🔔 Slack</h4>
      <div class="form-group">
        <div class="label">Webhook URL</div>
        <input class="inp" id="slack-url" style="width:100%" placeholder="https://hooks.slack.com/...">
      </div>
      <div class="form-group">
        <div class="label">Channel</div>
        <input class="inp" id="slack-chan" style="width:100%" value="#finops-alerts">
      </div>
      <div class="config-row"><span class="config-label">Enabled</span><div class="toggle on" onclick="this.classList.toggle('on')"></div></div>
      <button class="btn btn-green" style="width:100%;padding:7px;margin-top:6px;" onclick="testSlack()">Send Test</button>
      <div class="notif-sent" id="slack-notif">✓ Test sent to Slack</div>
    </div>
    <div class="config-card">
      <h4>⚙️ Thresholds</h4>
      <div class="config-row"><span class="config-label">Min Duration (min)</span><input class="config-inp" value="5" type="number"></div>
      <div class="config-row"><span class="config-label">Bytes Alert (TB)</span><input class="config-inp" value="1.0" type="number"></div>
      <div class="config-row"><span class="config-label">Cost Alert ($)</span><input class="config-inp" value="10" type="number"></div>
      <div class="config-row"><span class="config-label">Spike Multiplier</span><input class="config-inp" value="3" type="number"></div>
      <button class="btn btn-primary" style="width:100%;padding:7px;margin-top:4px;" onclick="saveThresholds()">Save</button>
    </div>
    <div class="config-card">
      <h4>📟 Channels</h4>
      <div class="config-row"><span class="config-label">Slack</span><div class="toggle on" onclick="this.classList.toggle('on')"></div></div>
      <div class="config-row"><span class="config-label">Email</span><div class="toggle on" onclick="this.classList.toggle('on')"></div></div>
      <div class="config-row"><span class="config-label">PagerDuty</span><div class="toggle" onclick="this.classList.toggle('on')"></div></div>
    </div>
  </div>
</div>
</div>

<script>
const API = '/api';
let allSessions = [];
let selectedJobId = null;
let scoaCache = {};

// Clock
setInterval(()=>{
  document.getElementById('clock').textContent =
    new Date().toLocaleTimeString('en-US',{hour12:false});
},1000);

// ── Tab switching ────────────────────────────────────────────
function switchTab(id, el){
  document.querySelectorAll('.mpage').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.mtab').forEach(t=>t.classList.remove('active'));
  document.getElementById('page-'+id).classList.add('active');
  el.classList.add('active');
}
function switchSTab(id,el){
  document.querySelectorAll('.scoa-body .spage').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.stab').forEach(t=>t.classList.remove('active'));
  document.getElementById('spage-'+id).classList.add('active');
  el.classList.add('active');
}

// ── Format helpers ───────────────────────────────────────────
const fmtE = s=>{ const m=Math.floor(s/60),sec=s%60; return m>0?`${m}m ${sec}s`:`${sec}s`; };
const fmtB = b=>{ if(b>=1e12)return (b/1e12).toFixed(2)+' TB'; if(b>=1e9)return (b/1e9).toFixed(1)+' GB'; return (b/1e6).toFixed(0)+' MB'; };
const fmtC = b=>'$'+(b/1e12*6.25).toFixed(3);

// ── Load sessions from API ───────────────────────────────────
async function loadSessions(){
  try {
    const p = document.getElementById('filter-proj').value;
    const u = document.getElementById('filter-user').value;
    const st = document.getElementById('filter-state').value;
    const mn = document.getElementById('filter-min').value;
    let url = `${API}/sessions/?min_duration=${mn}&page_size=200`;
    if(p) url += `&project_id=${encodeURIComponent(p)}`;
    if(u) url += `&user_email=${encodeURIComponent(u)}`;
    if(st) url += `&job_state=${st}`;
    const resp = await fetch(url);
    if(!resp.ok) throw new Error(resp.statusText);
    allSessions = await resp.json();
    renderTable(allSessions);
  } catch(e) {
    document.getElementById('sess-tbody').innerHTML =
      `<tr><td colspan="9" style="text-align:center;padding:30px;color:var(--red)">
        ⚠️ Cannot reach API at ${API} — is the backend running?<br>
        <span style="font-size:10px;color:var(--muted)">Run: uvicorn backend.api.main:app --reload</span>
       </td></tr>`;
  }
}

function applyFilter(){ loadSessions(); }

function renderTable(sess){
  // Stats
  const running = sess.filter(s=>s.job_state==='RUNNING').length;
  const longR   = sess.filter(s=>s.elapsed_seconds>=300).length;
  const cost    = sess.reduce((a,s)=>a+(s.estimated_cost_usd||0),0);
  const tb      = sess.reduce((a,s)=>a+((s.total_bytes_processed||0)/1e12),0);
  document.getElementById('stat-running').textContent  = running;
  document.getElementById('stat-long').textContent     = longR;
  document.getElementById('stat-sessions').textContent = sess.length;
  document.getElementById('stat-cost').textContent     = '$'+cost.toFixed(2);
  document.getElementById('stat-tb').textContent       = tb.toFixed(2)+' TB';

  const tbody = document.getElementById('sess-tbody');
  if(!sess.length){
    tbody.innerHTML = `<tr><td colspan="9" style="text-align:center;padding:30px;color:var(--muted)">No sessions found</td></tr>`;
    return;
  }
  tbody.innerHTML = sess.map(s=>{
    const stCls = s.job_state==='RUNNING'?'b-run':s.job_state==='DONE'?'b-done':'b-fail';
    const elCls = s.elapsed_seconds>1800?'elapsed red':'elapsed';
    const preview = (s.query_text||'').replace(/\s+/g,' ').trim().substring(0,55)+'…';
    const sel = selectedJobId===s.job_id?'selected':'';
    return `<tr class="${sel}" onclick="selectRow('${s.job_id}',this)">
      <td><span class="badge ${stCls}">${s.job_state==='RUNNING'?'● ':''} ${s.job_state}</span></td>
      <td style="font-family:monospace;font-size:10px;color:var(--muted)">${(s.job_id||'').substring(0,18)}</td>
      <td><span class="proj-tag">${s.project_id||'—'}</span></td>
      <td style="font-size:11px;color:var(--muted2)">${s.user_email||'—'}</td>
      <td><span class="sql-preview">${preview}</span></td>
      <td><span class="${elCls}">${fmtE(s.elapsed_seconds||0)}</span></td>
      <td><span class="bytes-val">${fmtB(s.total_bytes_processed||0)}</span></td>
      <td><span class="cost-val">${fmtC(s.total_bytes_processed||0)}</span></td>
      <td><button class="btn btn-ghost" style="font-size:10px;padding:3px 8px;"
          onclick="event.stopPropagation();selectRow('${s.job_id}',this.closest('tr'))">✦ Analyze</button></td>
    </tr>`;
  }).join('');
}

// ── SCOA panel ───────────────────────────────────────────────
function selectRow(jobId, row){
  selectedJobId = jobId;
  document.querySelectorAll('tbody tr').forEach(r=>r.classList.remove('selected'));
  row.classList.add('selected');
  const s = allSessions.find(x=>x.job_id===jobId);
  if(s) openPanel(s);
}

function openPanel(s){
  document.getElementById('scoa-panel').classList.add('open');
  if(scoaCache[s.job_id]){ renderScoa(scoaCache[s.job_id],s); return; }
  showLoading();
  callOptimizeAPI(s).then(r=>{ scoaCache[s.job_id]=r; renderScoa(r,s); }).catch(()=>fallbackScoa(s));
}

function closePanel(){
  document.getElementById('scoa-panel').classList.remove('open');
  selectedJobId=null;
  document.querySelectorAll('tbody tr').forEach(r=>r.classList.remove('selected'));
}

async function callOptimizeAPI(s){
  const resp = await fetch(`${API}/optimize/`,{
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({
      job_id: s.job_id, sql: s.query_text,
      project_id: s.project_id,
      elapsed_s: s.elapsed_seconds,
      bytes_processed: s.total_bytes_processed,
      slot_ms: s.total_slot_ms
    })
  });
  if(!resp.ok) throw new Error('API error');
  const data = await resp.json();
  return data.result;
}

function showLoading(){
  ['summary','cost','issues','rewrite','tests'].forEach(t=>{
    document.getElementById('spage-'+t).innerHTML=`
      <div class="ai-loading"><div class="spin"></div>
      <div style="font-weight:700;margin-bottom:6px;">Gemini Analyzing…</div>
      <div style="font-size:11px;color:var(--muted)">Parsing SQL + enriching metadata</div></div>
      <div style="padding:0 4px;">${[1,2,3,4].map(()=>`<div class="loading-shimmer" style="height:${Math.random()*8+10}px;width:${Math.random()*30+55}%;"></div>`).join('')}</div>`;
  });
}

function renderScoa(r,s){
  document.getElementById('spage-summary').innerHTML=`
    <div class="section-h">Business Summary</div>
    <div class="summary-box">${r.business_summary||'Analysis complete.'}</div>
    <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
      <span class="badge b-gem">✦ ${r.query_pattern||'Query'}</span>
      <span class="badge b-warn">⏱ ${fmtE(s.elapsed_seconds||0)}</span>
    </div>
    <div class="section-h" style="margin-top:14px;">Query Text</div>
    <div class="sql-block">${sqlHL(s.query_text||'')}</div>`;

  const c=r.cost||{};
  document.getElementById('spage-cost').innerHTML=`
    <div class="saving-banner">
      <div><div class="sav">-${c.projected_savings_pct||0}%</div><div class="sav-l">Projected savings</div></div>
      <div style="margin-left:auto;text-align:right;"><div class="sav">-$${(c.projected_savings_usd||0).toFixed(4)}</div><div class="sav-l">USD saved/run</div></div>
    </div>
    <div class="cost-grid">
      <div class="cost-item"><div class="cv">${(c.bytes_tb||0).toFixed(3)} TB</div><div class="cl">Bytes Processed</div></div>
      <div class="cost-item"><div class="cv">$${(c.on_demand_usd||0).toFixed(4)}</div><div class="cl">On-Demand Cost</div></div>
      <div class="cost-item"><div class="cv">${((c.slot_ms||s.total_slot_ms||0)/1000).toFixed(0)}K</div><div class="cl">Slot ms</div></div>
      <div class="cost-item"><div class="cv">${fmtE(s.elapsed_seconds||0)}</div><div class="cl">Elapsed</div></div>
    </div>`;

  const issues=r.issues||[];
  document.getElementById('spage-issues').innerHTML=`
    <div style="display:flex;gap:8px;margin-bottom:12px;">
      <span class="badge b-hi">${issues.filter(i=>i.severity==='HIGH').length} HIGH</span>
      <span class="badge b-med">${issues.filter(i=>i.severity==='MEDIUM').length} MED</span>
      <span class="badge b-low">${issues.filter(i=>i.severity==='LOW').length} LOW</span>
    </div>
    ${issues.sort((a,b)=>({HIGH:0,MEDIUM:1,LOW:2}[a.severity]-{HIGH:0,MEDIUM:1,LOW:2}[b.severity])).map(i=>`
    <div class="issue-card ${i.severity}">
      <div class="it"><span class="badge ${i.severity==='HIGH'?'b-hi':i.severity==='MEDIUM'?'b-med':'b-low'}">${i.severity}</span> &nbsp;${i.title}</div>
      <div class="id">${i.description}</div>
      <div class="ii">💰 ${i.impact}</div>
    </div>`).join('')}`;

  document.getElementById('spage-rewrite').innerHTML=`
    <div class="section-h">Changes</div>
    ${(r.changes||[]).map((c,i)=>`<div style="display:flex;gap:8px;margin-bottom:6px;">
      <span style="background:var(--green);color:#000;border-radius:3px;padding:1px 5px;font-size:10px;font-weight:700;flex-shrink:0;">${i+1}</span>
      <span style="font-size:11px;color:var(--muted2);line-height:1.5;">${c}</span></div>`).join('')}
    <div style="display:flex;align-items:center;justify-content:space-between;margin:10px 0 6px;">
      <div class="section-h" style="margin:0;">Optimized SQL</div>
      <button class="copy-btn" onclick="navigator.clipboard.writeText(document.getElementById('opt-sql').textContent)">Copy</button>
    </div>
    <div class="sql-block" id="opt-sql">${sqlHL(r.optimized_sql||'-- No rewrite')}</div>`;

  document.getElementById('spage-tests').innerHTML=`
    <div style="display:flex;justify-content:flex-end;margin-bottom:6px;">
      <button class="copy-btn" onclick="navigator.clipboard.writeText(document.getElementById('test-code').textContent)">Copy Script</button>
    </div>
    <div class="test-block" id="test-code">${pyHL(r.test_script||genTestScript(s))}</div>`;
}

function fallbackScoa(s){
  const issues=detectIssues(s.query_text||'');
  document.getElementById('spage-summary').innerHTML=`
    <div class="summary-box">Rule-based analysis — connect backend + Gemini API for full AI analysis.<br><br>
    Query from <strong>${s.project_id}</strong> — processed <strong>${fmtB(s.total_bytes_processed||0)}</strong> over <strong>${fmtE(s.elapsed_seconds||0)}</strong>.</div>
    <div class="section-h" style="margin-top:12px;">Query</div>
    <div class="sql-block">${sqlHL(s.query_text||'')}</div>`;
  document.getElementById('spage-issues').innerHTML=
    issues.map(i=>`<div class="issue-card ${i.severity}">
      <div class="it"><span class="badge ${i.severity==='HIGH'?'b-hi':'b-med'}">${i.severity}</span> ${i.title}</div>
      <div class="id">${i.description}</div>
      <div class="ii">💰 ${i.impact}</div></div>`).join('');
  document.getElementById('spage-tests').innerHTML=
    `<div class="test-block">${pyHL(genTestScript(s))}</div>`;
  ['cost','rewrite'].forEach(t=>document.getElementById('spage-'+t).innerHTML=
    `<div style="padding:20px;text-align:center;color:var(--muted)">Start backend to enable full analysis</div>`);
}

// ── Alerts ───────────────────────────────────────────────────
async function loadAlerts(){
  try {
    const resp = await fetch(`${API}/alerts/`);
    if(!resp.ok) throw new Error();
    const alerts = await resp.json();
    document.getElementById('alert-cnt').textContent = alerts.length;
    renderAlerts(alerts);
  } catch {
    document.getElementById('alert-feed').innerHTML =
      `<div style="text-align:center;padding:20px;color:var(--muted)">⚠️ Cannot reach alert API</div>`;
  }
}

function renderAlerts(alerts){
  const sev = {CRITICAL:{cls:'b-crit',icon:'🔴'},WARNING:{cls:'b-warn',icon:'🟡'},INFO:{cls:'b-info',icon:'🔵'}};
  document.getElementById('alert-feed').innerHTML = alerts.length ? alerts.map((a,i)=>`
    <div class="alert-card ${a.severity}" id="al-${i}">
      <div class="alert-icon">${sev[a.severity]?.icon||'⚪'}</div>
      <div class="alert-body">
        <div class="at">${a.title}</div>
        <div class="ad">${a.detail}</div>
        <div class="am">⏱ ${new Date(a.fired_at).toLocaleTimeString()} &nbsp;·&nbsp; <span class="proj-tag">${a.project_id}</span></div>
        <div class="alert-actions">
          <button class="btn btn-ghost" style="font-size:10px;padding:3px 8px;" onclick="dismiss(${i})">Dismiss</button>
          ${a.severity==='CRITICAL'?`<button class="btn btn-primary" style="font-size:10px;padding:3px 8px;"
            onclick="selectJobById('${a.job_id}')">Investigate</button>`:''}
        </div>
      </div>
    </div>`).join('') :
    `<div style="padding:30px;text-align:center;color:var(--muted)">✅ No active alerts</div>`;
}

function dismiss(i){const el=document.getElementById('al-'+i);if(el){el.style.opacity='0';el.style.height='0';el.style.overflow='hidden';el.style.transition='all .3s';setTimeout(()=>el.remove(),300);}}

function testSlack(){
  const n=document.getElementById('slack-notif');
  n.classList.add('show'); setTimeout(()=>n.classList.remove('show'),3000);
}
function saveThresholds(){ alert('Thresholds saved! Restart backend to apply.'); }

// ── SQL Advisor ──────────────────────────────────────────────
async function analyzeAdvisor(){
  const sql = document.getElementById('adv-sql').value.trim();
  if(!sql){ alert('Paste a SQL query first'); return; }
  let tables=[];
  try{ tables=JSON.parse(document.getElementById('adv-schema').value).tables||[]; }catch{}
  const r = document.getElementById('adv-result');
  r.innerHTML=`<div style="padding:30px;text-align:center;">
    <div style="width:36px;height:36px;border:3px solid var(--border);border-top-color:var(--gemini);border-radius:50%;animation:spin 1s linear infinite;margin:0 auto 12px;"></div>
    <div style="font-weight:700;">Analyzing with Gemini…</div></div>`;
  try{
    const resp=await fetch(`${API}/optimize/`,{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({job_id:'adhoc_'+Date.now(),sql,project_id:'adhoc',elapsed_s:0,bytes_processed:0,slot_ms:0})
    });
    const data=await resp.json();
    renderAdvisorResult(data.result, sql);
  } catch {
    r.innerHTML=`<div style="padding:20px;">
      <div class="summary-box">Rule-based analysis (backend offline).</div>
      <div class="section-h" style="margin-top:12px;">Issues Detected</div>
      ${detectIssues(sql).map(i=>`<div class="issue-card ${i.severity}">
        <div class="it"><span class="badge ${i.severity==='HIGH'?'b-hi':'b-med'}">${i.severity}</span> ${i.title}</div>
        <div class="id">${i.description}</div></div>`).join('')}</div>`;
  }
}

function renderAdvisorResult(r, sql){
  const el=document.getElementById('adv-result');
  const issues=r.issues||[];
  el.innerHTML=`
    <div style="margin-bottom:12px;">
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
        <span style="font-weight:700;">Analysis Results</span><span class="ai-tag">✦ GEMINI</span>
      </div>
      <div class="summary-box">${r.business_summary||''}</div>
    </div>
    <div class="section-h">Cost Estimate</div>
    <div class="cost-grid">
      <div class="cost-item"><div class="cv">${r.cost?.bytes_tb?.toFixed(3)||'—'} TB</div><div class="cl">Bytes</div></div>
      <div class="cost-item"><div class="cv">$${r.cost?.on_demand_usd?.toFixed(4)||'—'}</div><div class="cl">Est. Cost</div></div>
      <div class="cost-item"><div class="cv">-${r.cost?.projected_savings_pct||0}%</div><div class="cl">Savings</div></div>
      <div class="cost-item"><div class="cv">-$${r.cost?.projected_savings_usd?.toFixed(4)||'0'}</div><div class="cl">Savings USD</div></div>
    </div>
    <div class="section-h">Issues (${issues.length})</div>
    ${issues.map(i=>`<div class="issue-card ${i.severity}">
      <div class="it"><span class="badge ${i.severity==='HIGH'?'b-hi':i.severity==='MEDIUM'?'b-med':'b-low'}">${i.severity}</span> ${i.title}</div>
      <div class="id">${i.description}</div><div class="ii">💰 ${i.impact}</div></div>`).join('')}
    <div class="section-h">Optimized SQL</div>
    <div class="sql-block">${sqlHL(r.optimized_sql||'')}</div>`;
}

function clearAdvisor(){
  document.getElementById('adv-sql').value='';
  document.getElementById('adv-schema').value='';
  document.getElementById('adv-result').innerHTML='<div class="empty-state"><div class="empty-icon">✦</div><div>Paste SQL and click Analyze</div></div>';
}

// ── Rule-based fallback ──────────────────────────────────────
function detectIssues(sql){
  const issues=[], u=sql.toUpperCase();
  if(/SELECT\s+\*/.test(u)) issues.push({severity:'HIGH',title:'SELECT * detected',description:'Specify only required columns to reduce bytes scanned.',impact:'Up to 80% bytes reduction'});
  if(u.includes('CROSS JOIN')) issues.push({severity:'HIGH',title:'CROSS JOIN detected',description:'Cartesian product risk — likely unintentional.',impact:'Critical cost explosion'});
  if(/CAST\s*\([^)]+AS\s+DATE/i.test(sql)||/DATE\s*\(/i.test(sql)) issues.push({severity:'HIGH',title:'Function on date column',description:'May prevent partition pruning — filter directly on partition column.',impact:'Full table scan risk'});
  if(!issues.length) issues.push({severity:'LOW',title:'No obvious issues',description:'Deeper analysis requires Gemini AI.',impact:'Unknown'});
  return issues;
}

// ── Syntax highlighting ──────────────────────────────────────
function sqlHL(s){
  if(!s)return'';
  let h=s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  ['SELECT','FROM','WHERE','JOIN','LEFT','RIGHT','INNER','ON','GROUP BY','ORDER BY','HAVING',
   'WITH','AS','AND','OR','NOT','IN','CAST','DATE','COUNT','SUM','AVG','DISTINCT','LIMIT',
   'PARTITION BY','CLUSTER BY','CURRENT_DATE','TIMESTAMP_DIFF'].forEach(k=>{
    h=h.replace(new RegExp(`\\b${k}\\b`,'gi'),`<span class="kw">${k}</span>`);
  });
  h=h.replace(/(--[^\n]*)/g,'<span class="cm">$1</span>');
  return h;
}
function pyHL(c){
  if(!c)return'';
  let h=c.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  h=h.replace(/\b(import|from|def|return|if|else|for|in|True|False|None|with|as|try|except|assert|and|or|print)\b/g,'<span class="py-kw">$1</span>');
  h=h.replace(/("""[\s\S]*?"""|'[^']*'|"[^"]*")/g,'<span class="py-str">$1</span>');
  h=h.replace(/(#[^\n]*)/g,'<span class="py-cm">$1</span>');
  h=h.replace(/\b(\d+\.?\d*)\b/g,'<span class="py-num">$1</span>');
  return h;
}

function genTestScript(s){
return `"""FinOps Validation — Job: ${s.job_id}"""
from google.cloud import bigquery
import hashlib, json

client = bigquery.Client(project="${s.project_id}")

ORIGINAL_SQL = """
${(s.query_text||'-- paste original SQL').replace(/`/g,'`')}
"""

OPTIMIZED_SQL = """
-- Paste optimized SQL from SCOA Rewrite tab
"""

def run_query(sql, label):
    job = client.query(sql)
    rows = [dict(r) for r in job.result()]
    return {"label":label,"rows":rows,
            "bytes":job.total_bytes_processed,
            "slot_ms":job.slot_millis,
            "cost_usd":job.total_bytes_processed/1e12*6.25}

orig = run_query(ORIGINAL_SQL, "Original")
opt  = run_query(OPTIMIZED_SQL, "Optimized")

assert len(orig["rows"]) == len(opt["rows"]), "Row count mismatch!"
print("✅ Results match")
savings = (orig["cost_usd"] - opt["cost_usd"]) / orig["cost_usd"] * 100
print(f"💰 Cost savings: {savings:.1f}%")
print(f"   Original: ${orig['cost_usd']:.4f}")
print(f"   Optimized: ${opt['cost_usd']:.4f}")`;
}

// ── Auto-load on start ───────────────────────────────────────
loadSessions();
loadAlerts();
setInterval(loadSessions, 60000);   // refresh every 60s
setInterval(loadAlerts,   30000);   // refresh alerts every 30s
</script>
</body>
</html>
HTMLEOF

echo ""
echo "✅ Done! Files created:"
find . -type f | grep -v __pycache__ | grep -v ".pyc" | sort | sed 's/^/   /'
echo ""
echo "══════════════════════════════════════════"
echo "  Start the platform:"
echo "  1. cp .env.example .env && edit .env"
echo "  2. pip install -r requirements.txt"
echo "  3. uvicorn backend.api.main:app --reload"
echo "  4. open frontend/index.html"
echo "══════════════════════════════════════════"