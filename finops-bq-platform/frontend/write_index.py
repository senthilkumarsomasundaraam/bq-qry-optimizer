"""
Run this from:
~/PycharmProjects/finopsdemo/finops-bq-platform/frontend/

python3 write_index.py
"""

html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>FinOps BQ Intelligence</title>
<style>
:root{--bg:#080d16;--panel:#0e1624;--card:#111e30;--border:#1a2d45;--accent:#3b82f6;--green:#10b981;--yellow:#f59e0b;--red:#ef4444;--purple:#8b5cf6;--text:#e2e8f0;--muted:#64748b;--muted2:#94a3b8;}
*{box-sizing:border-box;margin:0;padding:0;font-family:'Segoe UI',sans-serif;}
body{background:var(--bg);color:var(--text);font-size:13px;height:100vh;display:flex;flex-direction:column;overflow:hidden;}
::-webkit-scrollbar{width:5px}::-webkit-scrollbar-track{background:var(--panel)}::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
.hdr{display:flex;align-items:center;gap:10px;padding:9px 16px;background:var(--panel);border-bottom:1px solid var(--border);flex-shrink:0;}
.logo{font-size:14px;font-weight:800;color:var(--accent);}.logo span{color:var(--green);}
.sep{width:1px;height:18px;background:var(--border);}
.hdr-right{margin-left:auto;display:flex;align-items:center;gap:8px;}
.pulse{width:7px;height:7px;border-radius:50%;background:var(--green);animation:pulse 2s infinite;}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 #10b98133}50%{box-shadow:0 0 0 5px #10b98100}}
.tabs{display:flex;background:var(--panel);border-bottom:1px solid var(--border);padding:0 16px;flex-shrink:0;}
.tab{padding:9px 16px;cursor:pointer;color:var(--muted);border-bottom:2px solid transparent;font-size:12px;font-weight:600;transition:all .2s;}
.tab.active{color:var(--accent);border-bottom-color:var(--accent);}
.page{display:none;flex:1;flex-direction:column;overflow:hidden;}
.page.active{display:flex;}
.stats{display:flex;gap:8px;padding:10px 14px;flex-shrink:0;}
.stat{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:8px 14px;flex:1;}
.stat .v{font-size:22px;font-weight:800;line-height:1;}
.stat .l{font-size:10px;color:var(--muted);margin-top:3px;text-transform:uppercase;letter-spacing:.5px;}
.toolbar{display:flex;align-items:center;gap:6px;padding:8px 14px;background:var(--panel);border-bottom:1px solid var(--border);flex-shrink:0;flex-wrap:wrap;}
.inp{background:var(--card);border:1px solid var(--border);color:var(--text);padding:5px 10px;border-radius:6px;font-size:12px;}
.inp:focus{outline:none;border-color:var(--accent);}
.btn{padding:5px 12px;border-radius:6px;font-size:11px;font-weight:700;cursor:pointer;border:none;transition:all .2s;}
.btn-ghost{background:transparent;color:var(--muted2);border:1px solid var(--border);}
.btn-ghost:hover{border-color:var(--accent);color:var(--accent);}
.btn-green{background:var(--green);color:#fff;}
.btn-primary{background:var(--accent);color:#fff;}
.ai-tag{background:#4285f422;color:#93c5fd;border:1px solid #4285f444;padding:2px 7px;border-radius:4px;font-size:9px;font-weight:700;margin-left:auto;}
.split{display:flex;flex:1;overflow:hidden;}
.main{flex:1;display:flex;flex-direction:column;overflow:hidden;}
.tbl-wrap{flex:1;overflow:auto;padding:0 14px 14px;}
table{width:100%;border-collapse:collapse;}
thead th{padding:8px 10px;text-align:left;font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase;border-bottom:1px solid var(--border);position:sticky;top:0;background:var(--bg);}
tbody tr{border-bottom:1px solid #0d1926;cursor:pointer;transition:background .15s;}
tbody tr:hover{background:#0d1f35;}
tbody tr.sel{background:#0d2240;}
td{padding:8px 10px;font-size:12px;vertical-align:middle;}
.badge{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;}
.b-run{background:#10b98122;color:var(--green);border:1px solid #10b98144;}
.b-done{background:#3b82f622;color:#93c5fd;border:1px solid #3b82f644;}
.b-fail{background:#ef444422;color:#fca5a5;border:1px solid #ef444444;}
.b-hi{background:#ef444422;color:#fca5a5;border:1px solid #ef444444;}
.b-med{background:#f59e0b22;color:#fcd34d;border:1px solid #f59e0b44;}
.b-low{background:#10b98122;color:#6ee7b7;border:1px solid #10b98144;}
.proj{background:#1a2d45;color:#64a0d4;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:600;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:inline-block;}
.sql-prev{max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#93c5fd;font-family:monospace;font-size:11px;}
.elapsed{color:var(--yellow);font-weight:700;font-family:monospace;}
.cost{color:#fcd34d;font-weight:700;font-family:monospace;}
.bytes{color:var(--muted2);font-family:monospace;}
.empty{text-align:center;padding:40px;color:var(--muted);}
.side{width:0;background:var(--panel);border-left:1px solid var(--border);overflow:hidden;transition:width .3s;display:flex;flex-direction:column;flex-shrink:0;}
.side.open{width:560px;}
.side-hdr{display:flex;align-items:center;gap:8px;padding:11px 14px;border-bottom:1px solid var(--border);flex-shrink:0;}
.side-hdr h3{font-size:12px;font-weight:700;flex:1;}
.xbtn{background:none;border:none;color:var(--muted);cursor:pointer;font-size:16px;}
.stabs{display:flex;border-bottom:1px solid var(--border);padding:0 10px;flex-shrink:0;overflow-x:auto;}
.stab{padding:7px 11px;cursor:pointer;color:var(--muted);border-bottom:2px solid transparent;font-size:11px;font-weight:600;white-space:nowrap;transition:all .2s;}
.stab.active{color:var(--accent);border-bottom-color:var(--accent);}
.sbody{flex:1;overflow-y:auto;padding:14px;}
.sp{display:none;}.sp.active{display:block;}
.sbox{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px;line-height:1.7;color:var(--muted2);font-size:12px;}
.cgrid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;}
.ci{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:10px;}
.ci .cv{font-size:18px;font-weight:800;color:var(--yellow);font-family:monospace;}
.ci .cl{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-top:2px;}
.ic{background:var(--card);border-radius:8px;padding:10px;margin-bottom:7px;border-left:3px solid transparent;}
.ic.HIGH{border-left-color:var(--red);}.ic.MEDIUM{border-left-color:var(--yellow);}.ic.LOW{border-left-color:var(--green);}
.ic .it{font-weight:700;font-size:12px;margin-bottom:3px;}
.ic .id{font-size:11px;color:var(--muted2);line-height:1.5;}
.ic .ii{font-size:10px;color:var(--yellow);margin-top:3px;}
.sqlb{background:#060d18;border:1px solid var(--border);border-radius:8px;padding:12px;font-family:'Courier New',monospace;font-size:11px;line-height:1.7;white-space:pre-wrap;overflow-x:auto;color:#e2e8f0;}
.kw{color:#93c5fd;}
.tb{background:#060d18;border:1px solid var(--border);border-radius:8px;padding:12px;font-family:'Courier New',monospace;font-size:11px;line-height:1.7;white-space:pre-wrap;overflow-x:auto;}
.sh{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);margin-bottom:8px;margin-top:14px;}
.sh:first-child{margin-top:0;}
.spin{width:28px;height:28px;border:3px solid var(--border);border-top-color:var(--accent);border-radius:50%;animation:spin 1s linear infinite;margin:0 auto 10px;}
@keyframes spin{to{transform:rotate(360deg)}}
.sav{background:#10b98122;border:1px solid #10b98144;border-radius:8px;padding:10px 12px;margin-bottom:10px;display:flex;align-items:center;gap:8px;}
.sav .sv{font-size:18px;font-weight:800;color:var(--green);}
.cpbtn{background:none;border:1px solid var(--border);color:var(--muted);cursor:pointer;padding:2px 8px;border-radius:4px;font-size:10px;}
.adv{display:flex;flex:1;overflow:hidden;}
.adv-l{flex:1;padding:14px;overflow-y:auto;border-right:1px solid var(--border);}
.adv-r{width:500px;flex-shrink:0;overflow-y:auto;padding:14px;}
.sqta{width:100%;background:var(--card);border:1px solid var(--border);color:#93c5fd;font-family:'Courier New',monospace;font-size:12px;padding:10px;border-radius:8px;resize:vertical;min-height:180px;line-height:1.6;}
.sqta:focus{outline:none;border-color:var(--accent);}
.lbl{font-size:11px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-bottom:5px;}
.fg{margin-bottom:12px;}
.es{display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;color:var(--muted);gap:8px;}
.alw{display:flex;flex:1;overflow:hidden;}
.all{flex:1;overflow-y:auto;padding:14px;border-right:1px solid var(--border);}
.alc{width:290px;flex-shrink:0;padding:14px;overflow-y:auto;}
.ac{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:11px;margin-bottom:7px;border-left:3px solid var(--border);display:flex;gap:10px;}
.ac.CRITICAL{border-left-color:var(--red);}.ac.WARNING{border-left-color:var(--yellow);}.ac.INFO{border-left-color:var(--accent);}
.cc{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px;margin-bottom:8px;}
.cc h4{font-size:11px;font-weight:700;text-transform:uppercase;color:var(--muted2);margin-bottom:8px;}
.cr{display:flex;align-items:center;gap:8px;margin-bottom:7px;}
.cl2{flex:1;font-size:11px;color:var(--muted2);}
.ci2{width:80px;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:4px 8px;border-radius:5px;font-size:11px;text-align:right;}
.tgl{width:34px;height:18px;background:var(--border);border-radius:10px;cursor:pointer;position:relative;transition:background .2s;flex-shrink:0;}
.tgl.on{background:var(--green);}
.tgl::after{content:'';position:absolute;width:12px;height:12px;background:#fff;border-radius:50%;top:3px;left:3px;transition:left .2s;}
.tgl.on::after{left:19px;}
.ntf{background:#10b98111;border:1px solid #10b98133;border-radius:5px;padding:7px 10px;font-size:11px;color:#6ee7b7;margin-top:7px;display:none;}
.ntf.show{display:block;}
</style>
</head>
<body>

<div class="hdr">
  <div class="logo">FinOps <span>BQ</span></div>
  <div class="sep"></div>
  <span style="font-size:11px;color:var(--muted2);">fy23-asc-addg-dataverse</span>
  <div class="hdr-right">
    <div class="pulse"></div>
    <span style="font-size:11px;color:var(--green)">Live</span>
    <div class="sep"></div>
    <span id="clock" style="font-size:11px;color:var(--muted);font-family:monospace;"></span>
  </div>
</div>

<div class="tabs">
  <div class="tab active" onclick="switchTab('sessions',this)">&#128225; Live Sessions</div>
  <div class="tab" onclick="switchTab('advisor',this)">&#129302; SQL Advisor</div>
  <div class="tab" onclick="switchTab('alerts',this)">&#128680; Alerts <span id="acnt" style="background:#ef444433;color:#fca5a5;padding:1px 6px;border-radius:10px;font-size:10px;margin-left:4px;">0</span></div>
</div>

<!-- SESSIONS -->
<div id="page-sessions" class="page active">
  <div class="stats">
    <div class="stat"><div class="v" style="color:var(--red)" id="s1">-</div><div class="l">Running Now</div></div>
    <div class="stat"><div class="v" style="color:var(--yellow)" id="s2">-</div><div class="l">Long Running</div></div>
    <div class="stat"><div class="v" style="color:var(--accent)" id="s3">-</div><div class="l">Total Sessions</div></div>
    <div class="stat"><div class="v" style="color:#fcd34d" id="s4">-</div><div class="l">Est. Cost</div></div>
    <div class="stat"><div class="v" style="color:var(--purple)" id="s5">-</div><div class="l">TB Processed</div></div>
  </div>
  <div class="toolbar">
    <select class="inp" id="f-hours" onchange="load()">
      <option value="1">Last 1 Hour</option>
      <option value="6">Last 6 Hours</option>
      <option value="24" selected>Last 24 Hours</option>
      <option value="168">Last 7 Days</option>
      <option value="0">All History</option>
    </select>
    <select class="inp" id="f-dur" onchange="load()">
      <option value="0" selected>All Durations</option>
      <option value="1">1+ min</option>
      <option value="5">5+ min</option>
      <option value="10">10+ min</option>
    </select>
    <select class="inp" id="f-state" onchange="load()">
      <option value="">All States</option>
      <option value="RUNNING">Running</option>
      <option value="DONE">Done</option>
      <option value="FAILED">Failed</option>
    </select>
    <input class="inp" id="f-proj" placeholder="Project..." style="width:140px;" oninput="debounce()">
    <input class="inp" id="f-user" placeholder="User..." style="width:130px;" oninput="debounce()">
    <button class="btn btn-ghost" onclick="load()">Refresh</button>
    <span class="ai-tag">GEMINI ENGINE - Click SQL to analyze</span>
  </div>
  <div class="split">
    <div class="main">
      <div class="tbl-wrap">
        <table>
          <thead><tr>
            <th>Status</th><th>Job ID</th><th>Project</th><th>User</th>
            <th>SQL Preview</th><th>Elapsed</th><th>Bytes</th><th>Est. Cost</th><th>Action</th>
          </tr></thead>
          <tbody id="tbody"><tr><td colspan="9" class="empty">Loading sessions...</td></tr></tbody>
        </table>
      </div>
    </div>
    <div class="side" id="side">
      <div class="side-hdr">
        <h3>SQL Optimization Advisor</h3>
        <span class="ai-tag">GEMINI</span>
        <button class="xbtn" onclick="closePanel()">X</button>
      </div>
      <div class="stabs">
        <div class="stab active" onclick="switchSTab('summary',this)">Summary</div>
        <div class="stab" onclick="switchSTab('cost',this)">Cost</div>
        <div class="stab" onclick="switchSTab('issues',this)">Issues</div>
        <div class="stab" onclick="switchSTab('rewrite',this)">Rewrite</div>
        <div class="stab" onclick="switchSTab('tests',this)">Tests</div>
      </div>
      <div class="sbody">
        <div class="sp active" id="sp-summary"></div>
        <div class="sp" id="sp-cost"></div>
        <div class="sp" id="sp-issues"></div>
        <div class="sp" id="sp-rewrite"></div>
        <div class="sp" id="sp-tests"></div>
      </div>
    </div>
  </div>
</div>

<!-- ADVISOR -->
<div id="page-advisor" class="page">
  <div class="adv">
    <div class="adv-l">
      <div class="fg"><div class="lbl">SQL Query</div>
        <textarea class="sqta" id="adv-sql" rows="12" placeholder="SELECT * FROM project.dataset.table WHERE ..."></textarea></div>
      <div style="display:flex;gap:8px;">
        <button class="btn btn-green" onclick="analyzeAdvisor()" style="padding:8px 18px;">Analyze</button>
        <button class="btn btn-ghost" onclick="clearAdv()">Clear</button>
      </div>
    </div>
    <div class="adv-r" id="adv-result">
      <div class="es"><div style="font-size:36px;">*</div><div style="font-weight:600;">Paste SQL and click Analyze</div></div>
    </div>
  </div>
</div>

<!-- ALERTS -->
<div id="page-alerts" class="page">
  <div class="alw">
    <div class="all">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;">
        <h3 style="font-size:13px;font-weight:700;">Alert Feed</h3>
        <button class="btn btn-ghost" style="margin-left:auto;" onclick="loadAlerts()">Refresh</button>
      </div>
      <div id="afeed"><div class="empty">Loading...</div></div>
    </div>
    <div class="alc">
      <div class="cc"><h4>Slack</h4>
        <div class="fg"><div class="lbl">Webhook</div>
          <input class="inp" id="swh" style="width:100%" placeholder="https://hooks.slack.com/..."></div>
        <div class="cr"><span class="cl2">Enabled</span><div class="tgl on" onclick="this.classList.toggle('on')"></div></div>
        <button class="btn btn-green" style="width:100%;padding:6px;" onclick="testSlack()">Test</button>
        <div class="ntf" id="sntf">Sent!</div>
      </div>
      <div class="cc"><h4>Thresholds</h4>
        <div class="cr"><span class="cl2">Duration (min)</span><input class="ci2" value="5" type="number"></div>
        <div class="cr"><span class="cl2">Cost ($)</span><input class="ci2" value="10" type="number"></div>
        <div class="cr"><span class="cl2">Bytes (TB)</span><input class="ci2" value="1.0" type="number"></div>
        <button class="btn btn-primary" style="width:100%;padding:6px;margin-top:4px;">Save</button>
      </div>
    </div>
  </div>
</div>

<script>
const API = '/api';
let sessions = [], selId = null, cache = {}, debT = null;

setInterval(function(){
  document.getElementById('clock').textContent =
    new Date().toLocaleTimeString('en-US',{hour12:false});
}, 1000);

function switchTab(id, el){
  document.querySelectorAll('.page').forEach(function(p){p.classList.remove('active');});
  document.querySelectorAll('.tab').forEach(function(t){t.classList.remove('active');});
  document.getElementById('page-'+id).classList.add('active');
  el.classList.add('active');
  if(id === 'alerts') loadAlerts();
}

function switchSTab(id, el){
  document.querySelectorAll('.sbody .sp').forEach(function(p){p.classList.remove('active');});
  document.querySelectorAll('.stab').forEach(function(t){t.classList.remove('active');});
  document.getElementById('sp-'+id).classList.add('active');
  el.classList.add('active');
}

function debounce(){ clearTimeout(debT); debT = setTimeout(load, 600); }

function fmtE(s){
  if(!s && s!==0) return '-';
  var m = Math.floor(s/60), sec = s%60;
  return m > 0 ? m+'m '+sec+'s' : sec+'s';
}
function fmtB(b){
  if(!b) return '0';
  if(b >= 1e12) return (b/1e12).toFixed(2)+' TB';
  if(b >= 1e9)  return (b/1e9).toFixed(1)+' GB';
  if(b >= 1e6)  return (b/1e6).toFixed(0)+' MB';
  return b+' B';
}
function fmtC(b){ return '$'+((b||0)/1e12*6.25).toFixed(5); }

function load(){
  var hours = document.getElementById('f-hours').value;
  var dur   = document.getElementById('f-dur').value;
  var state = document.getElementById('f-state').value;
  var proj  = document.getElementById('f-proj').value.trim();
  var user  = document.getElementById('f-user').value.trim();

  var url = API + '/sessions/?hours=' + hours + '&min_duration=' + dur + '&page_size=200';
  if(state) url += '&job_state=' + encodeURIComponent(state);
  if(proj)  url += '&project_id=' + encodeURIComponent(proj);
  if(user)  url += '&user_email=' + encodeURIComponent(user);

  document.getElementById('tbody').innerHTML =
    '<tr><td colspan="9" class="empty">Loading...</td></tr>';

  fetch(url)
    .then(function(r){ return r.json(); })
    .then(function(data){ sessions = data; render(data); })
    .catch(function(e){
      document.getElementById('tbody').innerHTML =
        '<tr><td colspan="9" class="empty" style="color:var(--red)">Error: ' + e.message + '</td></tr>';
    });
}

function render(sess){
  var run  = sess.filter(function(s){ return s.job_state === 'RUNNING'; }).length;
  var long = sess.filter(function(s){ return (s.elapsed_seconds||0) >= 300; }).length;
  var cost = sess.reduce(function(a,s){ return a + (s.estimated_cost_usd||0); }, 0);
  var tb   = sess.reduce(function(a,s){ return a + ((s.total_bytes_processed||0)/1e12); }, 0);
  document.getElementById('s1').textContent = run;
  document.getElementById('s2').textContent = long;
  document.getElementById('s3').textContent = sess.length;
  document.getElementById('s4').textContent = '$' + cost.toFixed(4);
  document.getElementById('s5').textContent = tb.toFixed(4) + ' TB';

  if(!sess.length){
    document.getElementById('tbody').innerHTML =
      '<tr><td colspan="9" class="empty">No sessions found. Try "All History".</td></tr>';
    return;
  }

  var rows = '';
  for(var i=0; i<sess.length; i++){
    var s   = sess[i];
    var st  = s.job_state || 'UNKNOWN';
    var cls = st==='RUNNING' ? 'b-run' : st==='DONE' ? 'b-done' : 'b-fail';
    var pre = (s.query_text||'').replace(/\s+/g,' ').trim().substring(0,60) + '...';
    var sel = selId === s.job_id ? 'sel' : '';
    rows += '<tr class="' + sel + '" onclick="selectRow(\'' + s.job_id + '\',this)">'
      + '<td><span class="badge ' + cls + '">' + (st==='RUNNING'?'&#9679; ':'') + st + '</span></td>'
      + '<td style="font-family:monospace;font-size:10px;color:var(--muted)">' + (s.job_id||'').substring(0,20) + '</td>'
      + '<td><span class="proj">' + (s.project_id||'-') + '</span></td>'
      + '<td style="font-size:11px;color:var(--muted2)">' + (s.user_email||'-').split('@')[0] + '</td>'
      + '<td><span class="sql-prev">' + pre + '</span></td>'
      + '<td><span class="elapsed">' + fmtE(s.elapsed_seconds) + '</span></td>'
      + '<td><span class="bytes">' + fmtB(s.total_bytes_processed||0) + '</span></td>'
      + '<td><span class="cost">' + (s.estimated_cost_usd>0 ? '$'+s.estimated_cost_usd.toFixed(5) : fmtC(s.total_bytes_processed||0)) + '</span></td>'
      + '<td><button class="btn btn-ghost" style="font-size:10px;padding:3px 8px;" '
      + 'onclick="event.stopPropagation();selectRow(\'' + s.job_id + '\',this.closest(\'tr\'))">Analyze</button></td>'
      + '</tr>';
  }
  document.getElementById('tbody').innerHTML = rows;
}

function selectRow(id, row){
  selId = id;
  document.querySelectorAll('tbody tr').forEach(function(r){ r.classList.remove('sel'); });
  row.classList.add('sel');
  var s = sessions.find(function(x){ return x.job_id === id; });
  if(s) openPanel(s);
}

function openPanel(s){
  document.getElementById('side').classList.add('open');
  if(cache[s.job_id]){ renderPanel(cache[s.job_id], s); return; }
  showLoading();
  fetch(API+'/optimize/', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({
      job_id: s.job_id,
      sql: s.query_text || '',
      project_id: s.project_id || '',
      elapsed_s: s.elapsed_seconds || 0,
      bytes_processed: s.total_bytes_processed || 0,
      slot_ms: s.total_slot_ms || 0
    })
  })
  .then(function(r){ return r.json(); })
  .then(function(d){ cache[s.job_id] = d.result; renderPanel(d.result, s); })
  .catch(function(){ fallback(s); });
}

function closePanel(){
  document.getElementById('side').classList.remove('open');
  selId = null;
  document.querySelectorAll('tbody tr').forEach(function(r){ r.classList.remove('sel'); });
}

function showLoading(){
  ['summary','cost','issues','rewrite','tests'].forEach(function(id){
    document.getElementById('sp-'+id).innerHTML =
      '<div style="padding:20px;text-align:center;">'
      + '<div class="spin"></div>'
      + '<div>Gemini Analyzing...</div></div>';
  });
}

function renderPanel(r, s){
  r = r || {};
  document.getElementById('sp-summary').innerHTML =
    '<div class="sh">Summary</div>'
    + '<div class="sbox">' + (r.business_summary||'Analysis complete.') + '</div>'
    + '<div class="sh" style="margin-top:12px;">Query</div>'
    + '<div class="sqlb">' + sqlHL(s.query_text||'') + '</div>';

  var c = r.cost || {};
  document.getElementById('sp-cost').innerHTML =
    '<div class="sav"><div><div class="sv">-' + (c.projected_savings_pct||0) + '%</div>'
    + '<div style="font-size:11px;color:var(--muted2);">Savings</div></div>'
    + '<div style="margin-left:auto;text-align:right;">'
    + '<div class="sv">-$' + ((c.projected_savings_usd||0).toFixed(4)) + '</div>'
    + '<div style="font-size:11px;color:var(--muted2);">USD/run</div></div></div>'
    + '<div class="cgrid">'
    + '<div class="ci"><div class="cv">' + ((c.bytes_tb||0).toFixed(4)) + ' TB</div><div class="cl">Bytes</div></div>'
    + '<div class="ci"><div class="cv">$' + ((c.on_demand_usd||0).toFixed(5)) + '</div><div class="cl">Cost</div></div>'
    + '<div class="ci"><div class="cv">' + (((c.slot_ms||s.total_slot_ms||0)/1000).toFixed(0)) + 'K</div><div class="cl">Slot ms</div></div>'
    + '<div class="ci"><div class="cv">' + fmtE(s.elapsed_seconds||0) + '</div><div class="cl">Elapsed</div></div>'
    + '</div>';

  var issues = r.issues || [];
  var issueHtml = '<div style="display:flex;gap:6px;margin-bottom:10px;">'
    + '<span class="badge b-hi">' + issues.filter(function(i){return i.severity==='HIGH';}).length + ' HIGH</span>'
    + '<span class="badge b-med">' + issues.filter(function(i){return i.severity==='MEDIUM';}).length + ' MED</span>'
    + '<span class="badge b-low">' + issues.filter(function(i){return i.severity==='LOW';}).length + ' LOW</span></div>';
  if(issues.length){
    issues.sort(function(a,b){ return ({HIGH:0,MEDIUM:1,LOW:2}[a.severity]||0) - ({HIGH:0,MEDIUM:1,LOW:2}[b.severity]||0); });
    issues.forEach(function(i){
      var bc = i.severity==='HIGH'?'b-hi':i.severity==='MEDIUM'?'b-med':'b-low';
      issueHtml += '<div class="ic ' + i.severity + '">'
        + '<div class="it"><span class="badge ' + bc + '">' + i.severity + '</span> ' + i.title + '</div>'
        + '<div class="id">' + i.description + '</div>'
        + '<div class="ii">Impact: ' + i.impact + '</div></div>';
    });
  } else {
    issueHtml += '<div style="color:var(--muted);padding:20px;text-align:center;">No issues detected</div>';
  }
  document.getElementById('sp-issues').innerHTML = issueHtml;

  document.getElementById('sp-rewrite').innerHTML =
    '<div class="sh">Optimized SQL</div>'
    + '<div style="display:flex;justify-content:flex-end;margin-bottom:6px;">'
    + '<button class="cpbtn" onclick="navigator.clipboard.writeText(document.getElementById(\'opt-sql\').textContent)">Copy</button></div>'
    + '<div class="sqlb" id="opt-sql">' + sqlHL(r.optimized_sql||'-- No rewrite generated') + '</div>';

  document.getElementById('sp-tests').innerHTML =
    '<div style="display:flex;justify-content:flex-end;margin-bottom:6px;">'
    + '<button class="cpbtn" onclick="navigator.clipboard.writeText(document.getElementById(\'tcode\').textContent)">Copy</button></div>'
    + '<div class="tb" id="tcode">' + genTest(s) + '</div>';
}

function fallback(s){
  var issues = detectIssues(s.query_text||'');
  document.getElementById('sp-summary').innerHTML =
    '<div class="sbox">Rule-based analysis. Add Gemini API key for full AI analysis.<br><br>'
    + 'Query from <strong>' + (s.project_id||'unknown') + '</strong> '
    + 'processed <strong>' + fmtB(s.total_bytes_processed||0) + '</strong> '
    + 'in <strong>' + fmtE(s.elapsed_seconds||0) + '</strong>.</div>'
    + '<div class="sh" style="margin-top:12px;">Query</div>'
    + '<div class="sqlb">' + sqlHL(s.query_text||'') + '</div>';
  var ih = '';
  issues.forEach(function(i){
    ih += '<div class="ic ' + i.severity + '"><div class="it"><span class="badge '
      + (i.severity==='HIGH'?'b-hi':'b-med') + '">' + i.severity + '</span> ' + i.title + '</div>'
      + '<div class="id">' + i.description + '</div></div>';
  });
  document.getElementById('sp-issues').innerHTML = ih;
  document.getElementById('sp-cost').innerHTML = '<div style="padding:20px;text-align:center;color:var(--muted)">Add GEMINI_API_KEY to enable</div>';
  document.getElementById('sp-rewrite').innerHTML = '<div class="sqlb">' + sqlHL(s.query_text||'') + '</div>';
  document.getElementById('sp-tests').innerHTML = '<div class="tb">' + genTest(s) + '</div>';
}

function detectIssues(sql){
  var u = sql.toUpperCase(), issues = [];
  if(/SELECT\s+\*/.test(u)) issues.push({severity:'HIGH',title:'SELECT * detected',description:'Specify only required columns to reduce bytes scanned.',impact:'Up to 80% bytes reduction'});
  if(u.indexOf('CROSS JOIN') >= 0) issues.push({severity:'HIGH',title:'CROSS JOIN detected',description:'Cartesian product risk.',impact:'Critical'});
  if(/CAST\s*\([^)]+AS\s+DATE/i.test(sql)) issues.push({severity:'HIGH',title:'Function on partition column',description:'May prevent partition pruning.',impact:'Full scan risk'});
  if(!issues.length) issues.push({severity:'LOW',title:'No obvious issues',description:'Use Gemini for deep analysis.',impact:'Unknown'});
  return issues;
}

function sqlHL(s){
  if(!s) return '';
  var h = s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  var kws = ['SELECT','FROM','WHERE','JOIN','LEFT','RIGHT','ON','GROUP BY','ORDER BY',
    'WITH','AS','AND','OR','NOT','IN','CAST','DATE','COUNT','SUM','AVG','DISTINCT',
    'LIMIT','CURRENT_TIMESTAMP','TIMESTAMP_DIFF','TIMESTAMP_SUB','COALESCE','INTERVAL'];
  kws.forEach(function(k){
    h = h.replace(new RegExp('\\b'+k+'\\b','gi'),'<span class="kw">'+k+'</span>');
  });
  return h.replace(/(--[^\n]*)/g,'<span style="color:#475569;font-style:italic;">$1</span>');
}

function genTest(s){
  return 'from google.cloud import bigquery\n'
    + 'client = bigquery.Client(project="' + (s.project_id||'your-project') + '")\n\n'
    
    + 'OPTIMIZED = """\n-- Paste optimized SQL from Rewrite tab\n"""\n\n'
    + 'orig = list(client.query(ORIGINAL).result())\n'
    + 'opt  = list(client.query(OPTIMIZED).result())\n'
    + 'assert len(orig)==len(opt), "Row count mismatch!"\n'
    + 'print("PASSED")';
}

function analyzeAdvisor(){
  var sql = document.getElementById('adv-sql').value.trim();
  if(!sql){ alert('Paste a SQL query first'); return; }
  document.getElementById('adv-result').innerHTML =
    '<div style="padding:30px;text-align:center;"><div class="spin"></div><div>Analyzing...</div></div>';
  fetch(API+'/optimize/', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({job_id:'adhoc_'+Date.now(),sql:sql,project_id:'adhoc',elapsed_s:0,bytes_processed:0,slot_ms:0})
  })
  .then(function(r){ return r.json(); })
  .then(function(d){
    var res = d.result || {}, issues = res.issues || [];
    var html = '<div style="font-weight:700;margin-bottom:10px;">Analysis Results</div>'
      + '<div class="sbox" style="margin-bottom:10px;">' + (res.business_summary||'') + '</div>'
      + '<div class="sh">Issues</div>';
    issues.forEach(function(i){
      var bc = i.severity==='HIGH'?'b-hi':i.severity==='MEDIUM'?'b-med':'b-low';
      html += '<div class="ic '+i.severity+'"><div class="it"><span class="badge '+bc+'">'+i.severity+'</span> '+i.title+'</div>'
        + '<div class="id">'+i.description+'</div></div>';
    });
    html += '<div class="sh">Optimized SQL</div><div class="sqlb">' + sqlHL(res.optimized_sql||sql) + '</div>';
    document.getElementById('adv-result').innerHTML = html;
  })
  .catch(function(){
    var issues = detectIssues(sql);
    var html = '<div class="sbox" style="margin-bottom:10px;">Rule-based analysis</div>';
    issues.forEach(function(i){
      html += '<div class="ic '+i.severity+'"><div class="it"><span class="badge '+(i.severity==='HIGH'?'b-hi':'b-med')+'">'+i.severity+'</span> '+i.title+'</div>'
        + '<div class="id">'+i.description+'</div></div>';
    });
    document.getElementById('adv-result').innerHTML = html;
  });
}

function clearAdv(){
  document.getElementById('adv-sql').value = '';
  document.getElementById('adv-result').innerHTML = '<div class="es"><div style="font-size:36px;">*</div><div>Paste SQL and click Analyze</div></div>';
}

function loadAlerts(){
  fetch(API+'/alerts/')
    .then(function(r){ return r.json(); })
    .then(function(alerts){
      document.getElementById('acnt').textContent = alerts.length;
      if(!alerts.length){
        document.getElementById('afeed').innerHTML = '<div class="empty">No active alerts</div>';
        return;
      }
      var html = '';
      alerts.forEach(function(a, i){
        var icon = a.severity==='CRITICAL' ? '&#128308;' : a.severity==='WARNING' ? '&#129473;' : '&#128309;';
        html += '<div class="ac ' + a.severity + '" id="al'+i+'">'
          + '<div style="font-size:18px;">' + icon + '</div>'
          + '<div style="flex:1;">'
          + '<div style="font-weight:700;font-size:12px;">' + a.title + '</div>'
          + '<div style="font-size:11px;color:var(--muted2);">' + a.detail + '</div>'
          + '<div style="font-size:10px;color:var(--muted);margin-top:3px;">' + new Date(a.fired_at).toLocaleTimeString() + '</div>'
          + '<div style="margin-top:7px;"><button class="btn btn-ghost" style="font-size:10px;padding:3px 8px;" onclick="dismiss('+i+')">Dismiss</button></div>'
          + '</div></div>';
      });
      document.getElementById('afeed').innerHTML = html;
    })
    .catch(function(){
      document.getElementById('afeed').innerHTML = '<div class="empty">Cannot reach alerts API</div>';
    });
}

function dismiss(i){
  var el = document.getElementById('al'+i);
  if(el){ el.style.opacity='0'; el.style.height='0'; el.style.overflow='hidden'; el.style.transition='all .3s'; setTimeout(function(){el.remove();},300); }
}

function testSlack(){
  var n = document.getElementById('sntf');
  n.classList.add('show'); setTimeout(function(){ n.classList.remove('show'); }, 3000);
}

// Init
load();
loadAlerts();
setInterval(load, 60000);
</script>
</body>
</html>"""

with open('index.html', 'w') as f:
    f.write(html)
print('Done! index.html written successfully.')
print('Now go to: http://127.0.0.1:8000')
print('Press Cmd+Shift+R to hard refresh')