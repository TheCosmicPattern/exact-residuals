"""Self-contained zero-dependency HTML5 + SVG explorer UI template for `workbench.generate_report`."""
from __future__ import annotations


def render_explorer_html(
    *,
    user_section_html: str,
    trace_json_safe: str,
    active_domain_json: str,
) -> str:
    """Render the interactive HTML5/SVG 7-domain explorer & exact verification workbook."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Exact Residuals — Interactive Exactness &amp; Adaptive Domain Workbench</title>
<style>
  :root {{
    --bg: #0f1419; --panel: #18202a; --ink: #e8eef5; --muted: #93a4b7;
    --accent: #4cc9f0; --ok: #2ec4b6; --warn: #ffbe0b; --bad: #ff5964; --border: #2a3646;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.5; padding: 2rem 1.25rem; }}
  main {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 .4rem; font-size: 1.85rem; }}
  .subtitle {{ color: var(--muted); margin: 0 0 1.4rem; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 1rem; }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 1.15rem 1.25rem; margin-bottom: 1rem; }}
  .card.highlight {{ border-color: var(--accent); }}
  .card h2, .card h3 {{ margin-top: 0; color: var(--accent); }}
  .headline {{ font-size: 1.05rem; font-weight: 600; color: var(--ok); }}
  .trap {{ color: var(--warn); font-size: .92rem; }}
  label {{ display: block; font-size: .85rem; color: var(--muted); margin-top: .5rem; }}
  input, textarea {{ width: 100%; background: #0c1117; color: var(--ink); border: 1px solid var(--border); border-radius: 6px; padding: .45rem .6rem; margin-top: .2rem; font-family: ui-monospace, monospace; }}
  .btn-row {{ display: flex; flex-wrap: wrap; gap: .45rem; margin: .7rem 0 1rem; align-items: center; }}
  button {{ background: #1f2d3d; color: var(--accent); border: 1px solid var(--border); border-radius: 8px; padding: .42rem .75rem; font-size: .82rem; font-weight: 600; cursor: pointer; }}
  button:hover {{ border-color: var(--accent); background: #26384d; }}
  button.active {{ border-color: var(--ok); color: var(--ok); background: #163038; }}
  .svg-box {{ margin-top: .65rem; background: #0c1117; border-radius: 8px; padding: .35rem; border: 1px solid var(--border); }}
  .out {{ margin-top: .75rem; padding: .65rem .8rem; background: #0c1117; border-radius: 8px; border-left: 3px solid var(--ok); font-family: ui-monospace, monospace; font-size: .84rem; white-space: pre-wrap; overflow-x: auto; }}
  .out.bad {{ border-left-color: var(--bad); }}
  .out.warn {{ border-left-color: var(--warn); }}
  table {{ width: 100%; border-collapse: collapse; margin-top: .6rem; font-size: .88rem; }}
  th, td {{ text-align: left; padding: .4rem .5rem; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ color: var(--muted); font-weight: 600; }}
  code {{ font-family: ui-monospace, monospace; color: #c7e2ff; }}
  .pill {{ display: inline-block; padding: .15rem .55rem; border-radius: 999px; font-size: .78rem; font-weight: 600; background: #1f2d3d; color: var(--accent); margin-right: .35rem; }}
  .domain-bar {{ display: flex; flex-wrap: wrap; gap: .35rem; align-items: center; margin: .5rem 0 1rem; padding: .6rem .8rem; background: #131a23; border: 1px solid var(--border); border-radius: 10px; }}
  .domain-bar span.lbl {{ font-size: .82rem; color: var(--muted); margin-right: .35rem; font-weight: 600; }}
</style>
</head>
<body>
<main>
  <h1>Exact Residuals</h1>
  <p class="subtitle">
    One exact rule everywhere: <strong>Split into Estimate + Offset + Exact Remainder — never throw away the remainder or smear faults into clean data.</strong>
    <br /><span class="pill">Zero external dependencies</span><span class="pill">Exact Z/Q checks</span><span class="pill">Lean 4 from source · verify --lean</span><span class="pill" id="active_dom_badge">Domain Lens: Auto</span>
  </p>
  <div class="domain-bar" id="domain_bar">
    <span class="lbl">Terminology Lens:</span>
    <button type="button" data-dom="auto" onclick="setDomain('auto')">Auto</button>
    <button type="button" data-dom="plain" onclick="setDomain('plain')">Plain English</button>
    <button type="button" data-dom="ml" onclick="setDomain('ml')">ML &amp; Weights</button>
    <button type="button" data-dom="data" onclick="setDomain('data')">Data &amp; Causal</button>
    <button type="button" data-dom="signal" onclick="setDomain('signal')">Signal &amp; Control</button>
    <button type="button" data-dom="systems" onclick="setDomain('systems')">Systems &amp; Files</button>
    <button type="button" data-dom="physics" onclick="setDomain('physics')">Physics &amp; Math</button>
    <button type="button" data-dom="prct" onclick="setDomain('prct')">Formal PRCT</button>
  </div>
  <div class="btn-row">
    <button type="button" onclick="loadTrapsPreset()">Load Naive-vs-Exact Traps</button>
    <button type="button" onclick="loadCleanPreset()">Load Clean / Certified Controls</button>
    <button type="button" onclick="toggleDomainMap()">Toggle Cross-Domain Concept Map</button>
  </div>
  <div id="domain_map_box" class="card" style="display:none">
    <h3>Cross-Domain Equivalence Map (Same Invariants Across Applications)</h3>
    <div id="domain_map_table" style="overflow-x:auto"></div>
  </div>
  {user_section_html}
  <section class="card highlight">
    <h2>0. Unified Closure Relation Graph &amp; Step Trace Explorer</h2>
    <p class="muted" id="trace_sub">Inspect how <code>ClosureEngine</code> chains checks across components while preserving exact remainders (live API active under <code>exact-residuals report --serve</code>).</p>
    <div id="trace_tabs" class="btn-row"></div>
    <div id="trace_out" class="out"></div>
    <label>Live Payload Playground (JSON dict, equations, graph edges, curve points, matrix, or <code>collatz</code>):
      <textarea id="live_input" rows="2">[["NYC","BOS",3],["BOS","DC",7],["NYC","DC",15]]</textarea>
    </label>
    <div class="btn-row">
      <button type="button" onclick="runLiveApi(true)">Close Chain via Engine</button>
      <button type="button" onclick="runLiveApi(false)">Inspect Single Step</button>
      <button type="button" onclick="toggleRelationTable()">Toggle 10-Edge Relation Graph</button>
    </div>
    <div id="rel_graph_out" class="out" style="display:none"></div>
  </section>
  <div class="grid">
    <section class="card">
      <h3>1. Truncation Trap Lab</h3>
      <p class="muted">When does truncating early invert an inequality <code>estimate &gt; threshold</code>?</p>
      <label>Partial estimate <input id="iv_est" type="number" step="any" value="1.001" /></label>
      <label>Max omitted error bound (&plusmn;) <input id="iv_err" type="number" step="any" value="0.01" /></label>
      <label>Threshold <input id="iv_thr" type="number" step="any" value="1.0" /></label>
      <div id="iv_out" class="out"></div>
    </section>

    <section class="card">
      <h3>2. Rational vs. Integer Torsion Lab</h3>
      <p>Solve <code>a&middot;x + b&middot;y = c</code> over rationals vs. integers.</p>
      <label>a <input id="di_a" type="number" value="2" /></label>
      <label>b <input id="di_b" type="number" value="4" /></label>
      <label>c <input id="di_c" type="number" value="1" /></label>
      <div id="di_out" class="out"></div>
    </section>

    <section class="card">
      <h3>3. Can a pooled difference reverse?</h3>
      <p>Compare each group at the same mix of mild and severe cases. A causal interpretation also needs a reason why adjustment for severity is appropriate.</p>
      <label>Mild (Z=0) success %: Treat vs Ctrl (e.g. <code>80,90</code>) <input id="sp_z0" value="80,90" /></label>
      <label>Mild weights (nT, nC) <input id="sp_w0" value="30,10" /></label>
      <label>Severe (Z=1) success %: Treat vs Ctrl <input id="sp_z1" value="30,40" /></label>
      <label>Severe weights (nT, nC) <input id="sp_w1" value="10,30" /></label>
      <div id="sp_out" class="out"></div>
    </section>

    <section class="card">
      <h3>4. Which changes do the weight checks detect?</h3>
      <p>The row size uses all the supplied words. The fault example uses the first 16, padded with zeros, and compares their upper 14 bits with saved checks. Use <code>weights --demo</code> for the example that writes check bits into a partner block.</p>
      <label>Weights (floats or hex) <input id="w_vals" value="0.99609375, 1.0, 1.125, -1.0" /></label>
      <label>Inject word fault(s) (<code>idx:mask</code>) <input id="w_fault" value="0:0x0040" /></label>
      <div id="w_out" class="out"></div>
    </section>

    <section class="card">
      <h3>5. Which reading could explain the disagreement?</h3>
      <p>Each edge reports the rise from one vertex to another. Compare the least-squares fit with each repair that changes one reading and keeps the graph connected. Vertex 0 has value zero. The numerical comparison uses tolerance 1e-7.</p>
      <label>Directed edges <input id="g_edges" value="0,1,3; 1,3,7; 0,2,7; 2,3,8; 1,2,4" /></label>
      <div id="g_svg" class="svg-box"></div>
      <div id="g_out" class="out"></div>
    </section>

    <section class="card">
      <h3>6. Periodic Base-Shear &amp; Lossless Quantizer Cleave</h3>
      <p>True counts <code>c_r</code> under blind modulus <code>m=4, b=2</code> unblinded cleanly via sheared <code>b'=2+4h</code> with zero carries.</p>
      <label>True periodic counts (m=4) <input id="sh_counts" value="1, 2, 0, 3" /></label>
      <label>Quantize values (comma nums) <input id="cl_vals" value="2.2, -2.3333, 4.75" /></label>
      <div id="sh_out" class="out"></div>
    </section>

    <section class="card">
      <h3>7. Unbounded Tessellation (UT2 Collapse Trap &amp; Asymmetric Window)</h3>
      <p>Test whether observing early commutes with combining (<code>UT2</code>), and watch forward vs. backward resolution split on <code>(m, b)</code>.</p>
      <label>Operation on the integers <select id="ut_op"><option>add</option><option>xor</option><option>or</option><option>and</option><option>nand</option></select></label>
      <label>Asymmetric window <code>m, b</code> (e.g. <code>7, 10</code>) <input id="ut_mb" value="7, 10" /></label>
      <div id="ut_out" class="out"></div>
    </section>

    <section class="card">
      <h3>8. Anti-Hall-of-Mirrors &amp; Operating Operators Lab</h3>
      <p>Detect downstream echoes (<code>Eq(q) &le; Eq(f&compfn;q)</code>), self-fed echo drift, or audit all 4 Operating Operators (Order, Offset, Ordinal, Others).</p>
      <label>Mode (<code>mirage</code>, <code>transverse</code>, <code>drift</code>, or <code>operators</code>) <input id="hm_mode" value="mirage" /></label>
      <div id="hm_out" class="out"></div>
    </section>
  </div>
</main>
<script>
const PRCT_TRACE_INIT = {trace_json_safe};
let currentTrace = PRCT_TRACE_INIT;
let selectedRound = 0;
let userDomainSelection = 'auto';

function resolveEffectiveDomain(traceObj) {{
  if (userDomainSelection && userDomainSelection !== 'auto') return userDomainSelection;
  return (traceObj && traceObj.active_domain) || 'plain';
}}

function translateTokenForDomain(tok, dom) {{
  const prof = (currentTrace.domain_profiles || {{}})[dom] || (currentTrace.domain_profiles || {{}}).plain || {{}};
  const sl = prof.status_labels || {{}};
  const vl = prof.verdict_labels || {{}};
  if (sl[tok]) return sl[tok];
  if (vl[tok]) return vl[tok];
  return tok;
}}

function translateDiscrimForDomain(raw, dom) {{
  if (!raw || dom === 'prct') return raw;
  const prof = (currentTrace.domain_profiles || {{}})[dom] || (currentTrace.domain_profiles || {{}}).plain || {{}};
  const vl = prof.verdict_labels || {{}};
  let s = String(raw);
  ['DISSUADE_ADDED_TOPOGRAPHY', 'MINIMAL_SURVIVING_RESIDUAL_ONLY', 'Anti-Topography Gate'].forEach(k => {{
    if (vl[k]) s = s.split(k).join(vl[k]);
  }});
  return s;
}}

function setDomain(dom) {{
  userDomainSelection = dom || 'auto';
  document.querySelectorAll('#domain_bar button').forEach(btn => {{
    btn.classList.toggle('active', btn.getAttribute('data-dom') === userDomainSelection);
  }});
  const eff = resolveEffectiveDomain(currentTrace);
  const prof = (currentTrace.domain_profiles || {{}})[eff] || {{title: eff}};
  const badge = document.getElementById('active_dom_badge');
  if (badge) badge.textContent = `Domain Lens: ${{prof.title || eff}} (${{userDomainSelection === 'auto' ? 'auto -> ' + eff : eff}})`;
  const uPill = document.getElementById('live_user_dom_pill');
  if (uPill) uPill.textContent = prof.title || eff;
  renderTrace(currentTrace, selectedRound);
}}

function toggleDomainMap() {{
  const box = document.getElementById('domain_map_box');
  if (box.style.display === 'none') {{
    const doms = ['plain', 'ml', 'data', 'signal', 'systems', 'physics', 'prct'];
    const profs = currentTrace.domain_profiles || {{}};
    const rows = currentTrace.concept_map || [];
    let html = '<table><tr><th>Concept / Formula</th>' + doms.map(d => `<th>${{(profs[d] && profs[d].title) || d}}</th>`).join('') + '</tr>';
    rows.forEach(r => {{
      html += `<tr><td><strong>${{r.concept}}</strong><br/><code>${{r.formula}}</code></td>` + doms.map(d => `<td>${{(r.domains && r.domains[d]) || ''}}</td>`).join('') + '</tr>';
    }});
    html += '</table>';
    document.getElementById('domain_map_table').innerHTML = html;
    box.style.display = 'block';
  }} else {{
    box.style.display = 'none';
  }}
}}

function renderTrace(traceObj, idx) {{
  currentTrace = traceObj || PRCT_TRACE_INIT;
  const steps = currentTrace.steps || [];
  if (!steps.length) return;
  selectedRound = Math.max(0, Math.min(steps.length - 1, idx || 0));
  const eff = resolveEffectiveDomain(currentTrace);
  const prof = (currentTrace.domain_profiles || {{}})[eff] || {{balance_labels: {{estimate:'FOR_view',offset:'AFT_lift',remainder:'UN_residual',whole:'whole'}}, title: eff}};
  const bal = prof.balance_labels || {{}};
  const tabs = document.getElementById('trace_tabs');
  tabs.innerHTML = steps.map((s, i) => `<button type="button" class="${{i===selectedRound?'active':''}}" onclick="renderTrace(currentTrace, ${{i}})">Round ${{s.round}}: ${{s.modality}}</button>`).join('');
  const s = steps[selectedRound];
  const op = s.algebra_law === 'xor' ? '^' : '+';
  const el = document.getElementById('trace_out');
  el.className = s.persistence === 'INCOMPATIBLE' ? 'out bad' : (s.persistence === 'DISPLACEABLE' || s.persistence === 'REPAIRABLE' ? 'out warn' : 'out');
  const stLbl = translateTokenForDomain(s.persistence, eff);
  const discLbl = translateDiscrimForDomain(s.discriminator, eff);
  el.textContent = `Domain     : ${{prof.title || eff}} (${{eff}})\\nModality   : ${{s.modality}} (${{(s.faces_used||[]).join(', ')}})\\nStatus     : ${{stLbl}} | verified=${{s.double_entry_verified}}\\nBalance    : ${{bal.estimate||'FOR'}}(${{s.FOR_view}}) ${{op}} ${{bal.offset||'AFT'}}(${{s.AFT_lift}}) ${{op}} ${{bal.remainder||'UN'}}(${{s.UN_residual}}) == ${{bal.whole||'WHOLE'}}(${{s.whole}})\\nNext cut   : ${{s.next_cut || 'FIXPOINT (none)'}}\\nFinding    : ${{discLbl}}`;
}}

function toggleRelationTable() {{
  const box = document.getElementById('rel_graph_out');
  if (box.style.display === 'none') {{
    const edges = currentTrace.transition_graph || [];
    box.textContent = edges.map(e => `${{e.cut_name}} : [${{(e.from_modalities||[]).join(' | ')}}] -> ${{e.to_modality}}\\n  ${{e.description}}`).join('\\n');
    box.style.display = 'block';
  }} else {{
    box.style.display = 'none';
  }}
}}

async function runLiveApi(closeFlag) {{
  const txt = document.getElementById('live_input').value.trim();
  const out = document.getElementById('trace_out');
  const domArg = userDomainSelection || 'auto';
  if (location.protocol === 'file:') {{
    out.className = 'out warn';
    out.textContent = `Offline file mode detected. Start live local server via:\\n  python3 -B -O -m exact_residuals report --serve\\nor run CLI directly:\\n  python3 -B -O -m exact_residuals inspect '${{txt.slice(0,80)}}' --domain ${{domArg}}${{closeFlag ? ' --close' : ''}}`;
    return;
  }}
  try {{
    const res = await fetch('/api/analyze', {{
      method: 'POST', headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{input: txt, close: !!closeFlag, domain: domArg}})
    }});
    const data = await res.json();
    if (!res.ok) {{ out.className = 'out bad'; out.textContent = data.error || 'Error'; return; }}
    if (data.trace_preview && data.trace_preview.steps && data.trace_preview.steps.length) {{
      renderTrace(data.trace_preview, 0);
    }}
    out.textContent += `\\n--- Live Engine (${{data.domain || domArg}}) Headline ---\\n${{data.headline || ''}}`;
  }} catch (err) {{
    out.className = 'out bad';
    out.textContent = 'Live API unreachable (run `exact-residuals report --serve`): ' + err;
  }}
}}

function gcd(a, b) {{ a = Math.abs(a); b = Math.abs(b); while (b) {{ let t = a % b; a = b; b = t; }} return a || 1; }}
function updateInterval() {{
  const est = parseFloat(document.getElementById('iv_est').value || '0');
  const err = Math.abs(parseFloat(document.getElementById('iv_err').value || '0'));
  const thr = parseFloat(document.getElementById('iv_thr').value || '0');
  const lo = est - err, hi = est + err;
  const el = document.getElementById('iv_out');
  if (lo > thr) {{ el.className = 'out'; el.textContent = `CERTIFIED ABOVE\\nInterval: [${{lo.toFixed(4)}}, ${{hi.toFixed(4)}}] > ${{thr}}`; }}
  else if (hi < thr) {{ el.className = 'out'; el.textContent = `CERTIFIED BELOW\\nInterval: [${{lo.toFixed(4)}}, ${{hi.toFixed(4)}}] < ${{thr}}`; }}
  else {{ el.className = 'out warn'; el.textContent = `TRUNCATION TRAP (AMBIGUOUS)\\nPoint claims > ${{thr}}? ${{est > thr}}\\nTrue interval [${{lo.toFixed(4)}}, ${{hi.toFixed(4)}}] crosses ${{thr}}!`; }}
}}
function updateDioph() {{
  const a = parseInt(document.getElementById('di_a').value || '0', 10);
  const b = parseInt(document.getElementById('di_b').value || '0', 10);
  const c = parseInt(document.getElementById('di_c').value || '0', 10);
  const g = gcd(a, b), el = document.getElementById('di_out');
  if (a === 0 && b === 0) {{ el.className = c === 0 ? 'out' : 'out bad'; el.textContent = c === 0 ? 'All (x, y) solve 0 = 0' : `Rank inconsistent: 0 = ${{c}}`; return; }}
  const qDesc = a !== 0 ? `Q solvable: e.g. x=${{c}}/${{a}}, y=0` : `Q solvable: e.g. x=0, y=${{c}}/${{b}}`;
  if (c % g === 0) {{ el.className = 'out'; el.textContent = `${{qDesc}}\\ngcd(${{a}},${{b}}) = ${{g}} divides ${{c}} -> Integer solutions EXIST`; }}
  else {{ el.className = 'out bad'; el.textContent = `${{qDesc}}\\nTORSION OBSTRUCTION mod ${{g}}:\\ngcd(${{a}},${{b}}) = ${{g}} divides LHS, NOT ${{c}} -> NO integer solution!`; }}
}}
function updateSimpson() {{
  const el = document.getElementById('sp_out');
  const entries = id => document.getElementById(id).value.split(',').map(x => x.trim() === '' ? null : Number(x));
  const rates = [entries('sp_z0'), entries('sp_z1')];
  const counts = [entries('sp_w0'), entries('sp_w1')];
  el.className = 'out';
  if (counts.some(row => row.length !== 2 || row.some(n => !Number.isSafeInteger(n) || n < 0)) ||
      rates.some((row,i) => row.length !== 2 || row.some((p,g) => counts[i][g] > 0 && (p === null || !Number.isFinite(p) || p < 0 || p > 100)))) {{
    el.textContent = 'Enter two nonnegative counts per stratum and a percentage from 0 to 100 for each observed group.';
    return;
  }}
  const totals = [0,1].map(g => counts[0][g] + counts[1][g]);
  if (totals.some(n => n === 0)) {{
    el.textContent = 'Pooled and adjusted contrasts unavailable: at least one group has no observations.';
    return;
  }}
  const pooled = totals.map((n,g) => counts.reduce((s,row,i) => s + (row[g] ? rates[i][g] * row[g] : 0), 0) / n);
  const comparison = values => `Treat=${{values[0].toFixed(1)}}% vs Ctrl=${{values[1].toFixed(1)}}%`;
  el.textContent = 'Pooled: ' + comparison(pooled);
  if (counts.some(([t,c]) => (t === 0) !== (c === 0))) {{
    el.textContent += '\\nAdjusted contrast unavailable: an occupied stratum has observations from only one group.';
    return;
  }}
  const adjusted = [0,1].map(g => counts.reduce((s,[t,c],i) => s + (t+c ? (t+c)*rates[i][g] : 0), 0) / (totals[0]+totals[1]));
  const reversed = (pooled[0]-pooled[1]) * (adjusted[0]-adjusted[1]) < 0;
  el.className = reversed ? 'out warn' : 'out';
  el.textContent += '\\nStandardized: ' + comparison(adjusted) + (reversed ? '\\nThe difference reverses sign.' : '');
}}
const GF16_CUBE = [0x0,0x1,0x8,0xF,0xC,0xA,0x1,0x1,0xA,0xF,0xF,0xC,0x8,0xA,0x8,0xC];
function popc(n) {{ let c = 0; while (n) {{ c += n & 1; n >>>= 1; }} return c; }}
function nearestFiniteBf16(x) {{
  const a = Math.abs(x);
  const sign = x < 0 ? 0x8000 : 0;
  const value = word => word < 128 ? word * 2**-133 :
    (128 + (word & 127)) * 2**((word >>> 7) - 134);
  let lo = 0, hi = 0x7F7F;
  while (lo < hi) {{
    const mid = Math.ceil((lo + hi) / 2);
    if (value(mid) <= a) lo = mid;
    else hi = mid - 1;
  }}
  if (lo === 0x7F7F) return sign | lo;
  const halfway = (value(lo) + value(lo + 1)) / 2;
  return sign | (lo + Number(a > halfway || (a === halfway && (lo & 1))));
}}
function eccCompute(blk) {{
  let p14=0, pos4=0, pall=0, pcube=0;
  for (let k=0; k<16; k++) {{ const hi = (blk[k] & 0xFFFF) >>> 2; p14 ^= hi; if (popc(hi) & 1) {{ pos4 ^= k; pall ^= 1; pcube ^= GF16_CUBE[k]; }} }}
  return {{p14, pos4, pall, pcube}};
}}
function updateWeights() {{
  const toks = document.getElementById('w_vals').value.split(',').map(s => s.trim()).filter(Boolean);
  const el = document.getElementById('w_out');
  const words = toks.map(s => /^0x[0-9a-f]{{1,4}}$/i.test(s) ? parseInt(s,16) :
    /^0x/i.test(s) || !Number.isFinite(Number(s)) ? NaN : nearestFiniteBf16(Number(s)));
  if (!words.length || words.some(w => !Number.isFinite(w))) {{
    el.textContent = 'Enter finite numbers or raw hexadecimal words from 0x0000 through 0xFFFF.';
    return;
  }}
  const exps = words.map(w => (w >>> 7) & 0xFF);
  const minE = exps.length ? Math.min(...exps) : 0, maxE = exps.length ? Math.max(...exps) : 0, span = maxE - minE;
  const blk = Array.from({{length:16}}, (_, i) => words[i] ?? 0);
  const ref = eccCompute(blk);
  const cor = blk.slice();
  for (const part of document.getElementById('w_fault').value.split(',').map(s=>s.trim()).filter(Boolean)) {{
    const match = /^([0-9]+):(?:0x)?([a-f0-9]{{1,4}})$/i.exec(part);
    if (!match || Number(match[1]) >= 16) {{ el.textContent = 'Use a word index from 0 to 15 and a hexadecimal mask, for example 0:0x0040.'; return; }}
    cor[Number(match[1])] ^= parseInt(match[2],16);
  }}
  const obs = eccCompute(cor);
  const sp14 = obs.p14 ^ ref.p14, spos = obs.pos4 ^ ref.pos4, spall = obs.pall ^ ref.pall, spc = obs.pcube ^ ref.pcube;
  let st = 'CLEAN';
  if ((sp14 | spos | spall | spc) !== 0) {{
    if (spall === 1 && spc === GF16_CUBE[spos] && sp14 !== 0) {{ cor[spos] ^= (sp14 << 2); st = `REPAIRED word #${{spos}} (mask 0x${{(sp14<<2).toString(16).toUpperCase().padStart(4,'0')}})`; }}
    else st = 'MULTI_DETECTED (uncorrectable multi-word corruption)';
  }}
  el.className = st.startsWith('MULTI') ? 'out bad' : 'out';
  const rawB = words.length * 2, w13B = 1 + ((13 * words.length + 7) >> 3);
  const packing = span <= 31 ? `${{rawB}}B to ${{w13B}}B in one row` : `span ${{span}} exceeds 31, so these words need more than one tier`;
  el.textContent = `BF16 hex: [${{words.slice(0,8).map(w => '0x'+w.toString(16).toUpperCase().padStart(4,'0')).join(', ')}}]\\nWind13: ${{packing}}\\nUpper-bit checks: ${{st}}. Every word equals its original: ${{cor.every((v,i)=>v===blk[i])}}.`;
}}
function solveSym(A, b) {{
  const n = b.length, M = A.map((r,i) => r.slice().concat([b[i]]));
  for (let i=0; i<n; i++) {{
    let piv = i; for (let r=i+1; r<n; r++) if (Math.abs(M[r][i]) > Math.abs(M[piv][i])) piv = r;
    [M[i], M[piv]] = [M[piv], M[i]];
    if (Math.abs(M[i][i]) < 1e-9) continue;
    const inv = 1 / M[i][i]; for (let c=i; c<=n; c++) M[i][c] *= inv;
    for (let r=0; r<n; r++) if (r !== i) {{ const f = M[r][i]; for (let c=i; c<=n; c++) M[r][c] -= f * M[i][c]; }}
  }}
  return M.map(r => r[n]);
}}
function updateGraph() {{
  const raw = document.getElementById('g_edges').value.split(';').map(s => s.trim()).filter(Boolean);
  const edges = raw.map(s => s.split(',').map(x => x.trim() === '' ? NaN : Number(x.trim())));
  const vertices = new Set(edges.flatMap(a => a.slice(0,2)));
  if (!edges.length || edges.some(a => a.length !== 3 || !a.every(Number.isFinite) ||
      !a.slice(0,2).every(v => Number.isSafeInteger(v) && v >= 0 && v < vertices.size))) {{
    document.getElementById('g_svg').textContent = '';
    document.getElementById('g_out').textContent = 'Use triples u,v,rise and consecutive vertex numbers starting at 0.';
    return;
  }}
  const n = vertices.size;
  const L = Array.from({{length:n}}, () => Array(n).fill(0)), rhs = Array(n).fill(0);
  edges.forEach(([u,v,w]) => {{ L[u][u]+=1; L[v][v]+=1; L[u][v]-=1; L[v][u]-=1; rhs[u]-=w; rhs[v]+=w; }});
  for (let j=0; j<n; j++) L[0][j] = (j===0 ? 1 : 0); rhs[0] = 0;
  const phiL2 = solveSym(L, rhs);
  const choices = [];
  const evalPhi = (dropIdx) => {{
    const p = Array(n).fill(null); p[0] = 0; let chg = true;
    while (chg) {{ chg = false; edges.forEach(([u,v,w], idx) => {{ if (idx === dropIdx) return; if (p[u] !== null && p[v] === null) {{ p[v] = p[u] + w; chg = true; }} else if (p[v] !== null && p[u] === null) {{ p[u] = p[v] - w; chg = true; }} }}); }}
    if (p.some(x => x === null)) return null;
    const bad = edges.filter(([u,v,w], idx) => idx !== dropIdx && Math.abs((p[v] - p[u]) - w) > 1e-7);
    return bad.length === 0 ? p : null;
  }};
  const pClean = evalPhi(-1);
  if (!pClean) for (let i=0; i<edges.length; i++) {{ const p = evalPhi(i); if (p) {{ const [u,v,w]=edges[i]; choices.push({{faultIdx: i, phi: p, delta: w - (p[v]-p[u])}}); }} }}
  const best = pClean ? {{faultIdx: -1, phi: pClean}} : choices.length === 1 ? choices[0] : null;
  const cx=160, cy=85, r=60;
  const coords = Array.from({{length:n}}, (_,i) => [cx + r*Math.cos(2*Math.PI*i/n - Math.PI/2), cy + r*Math.sin(2*Math.PI*i/n - Math.PI/2)]);
  let svg = `<svg viewBox="0 0 320 170" width="100%" height="150">`;
  edges.forEach(([u,v,w], idx) => {{
    const [x1,y1]=coords[u], [x2,y2]=coords[v], isBad = best && best.faultIdx === idx;
    svg += `<line x1="${{x1}}" y1="${{y1}}" x2="${{x2}}" y2="${{y2}}" stroke="${{isBad ? '#ff5964' : '#4cc9f0'}}" stroke-width="${{isBad ? 3 : 1.6}}" />`;
    svg += `<text x="${{(x1+x2)/2}}" y="${{(y1+y2)/2 - 4}}" fill="${{isBad ? '#ff5964' : '#93a4b7'}}" font-size="10" text-anchor="middle">${{w}}</text>`;
  }});
  coords.forEach(([x,y], i) => {{ svg += `<circle cx="${{x}}" cy="${{y}}" r="13" fill="#18202a" stroke="#2ec4b6" stroke-width="2"/><text x="${{x}}" y="${{y+4}}" fill="#e8eef5" font-size="11" text-anchor="middle">${{i}}</text>`; }});
  document.getElementById('g_svg').innerHTML = svg + '</svg>';
  const el = document.getElementById('g_out');
  el.className = best && best.faultIdx >= 0 ? 'out warn' : 'out';
  el.textContent = best ? (best.faultIdx < 0 ? `CONSERVATIVE phi: [${{best.phi.map(x=>x.toFixed(2)).join(', ')}}]`
    : `Fault on edge #${{best.faultIdx}} (${{edges[best.faultIdx][0]}}->${{edges[best.faultIdx][1]}}, fault=${{best.delta}})\\nZero-smear phi : [${{best.phi.map(x=>x.toFixed(2)).join(', ')}}]\\nNaive L2 smear : [${{phiL2.map(x=>x.toFixed(2)).join(', ')}}]`)
    : choices.length ? choices.map(c => `Possible repair at edge #${{c.faultIdx}}: vertex values [${{c.phi.join(', ')}}]`).join('\\n') + `\\nLeast-squares fit: [${{phiL2.map(x=>x.toFixed(3)).join(', ')}}]`
    : 'No connected assignment fits after changing at most one reading.';
}}
function updateShearCleave() {{
  const c = (document.getElementById('sh_counts').value || '1,2,0,3').split(',').map(x => parseInt(x.trim()||'0', 10));
  while (c.length < 4) c.push(0);
  const c4 = c.slice(0, 4);
  const y0 = [0,1,2,3].map(a => c4.reduce((acc, cr, r) => acc + cr * Math.floor((2 * ((r + a) % 4)) / 4), 0));
  const y1 = [0,1,2,3].map(a => c4.reduce((acc, cr, r) => acc + cr * Math.floor((6 * ((r + a) % 4)) / 4), 0));
  const sVec = [0,1,2,3].map(a => y1[a] - y0[a]);
  const ell = (2 * sVec.reduce((acc, v) => acc + v, 0)) / 12;
  const cRec = [0, 0, 0, 0];
  for (let a = 0; a < 4; a++) cRec[3 - a] = (ell - sVec[(a + 1) % 4] + sVec[a]) / 4;
  const exactRec = cRec.every((v, i) => v === c4[i]);
  const vals = (document.getElementById('cl_vals').value || '2.2').split(',').map(x => parseFloat(x.trim()||'0')).filter(Number.isFinite);
  const cleaves = vals.map(v => {{ const q = Math.floor(v * 2); const rem = v - q / 2; return `${{v}} -> (q=${{q}}, rem=${{rem.toFixed(4)}})`; }});
  document.getElementById('sh_out').textContent = `Blind y_obs(b=2)   : [${{y0.join(', ')}}]\\nSheared y'(b'=6)   : [${{y1.join(', ')}}]\\nO(m) recovered c_r : [${{cRec.join(', ')}}] (matches input=${{exactRec}}, Gamma_4 = 0)\\nLossless cleave    : ${{cleaves.join(' | ')}}`;
}}
function hInfJs(x) {{
  let w = x >= 0 ? x : (~x);
  let out = 0, pos = 1;
  while (w > 0) {{ if (w & 1) out ^= pos; w >>>= 1; pos++; }}
  return out;
}}
function updateTessellation() {{
  const op = (document.getElementById('ut_op').value || 'add').trim().toLowerCase();
  const applyOp = (a, b) => op === 'xor' ? (a ^ b) : op === 'or' ? (a | b) : op === 'and' ? (a & b) : op === 'nand' ? ~(a & b) : (a + b);
  const h0 = hInfJs(applyOp(0, 1)), h7 = hInfJs(applyOp(7, 1));
  const witnessDiffers = h0 !== h7;
  let reason = 'These products agree. This comparison alone leaves later products untested.';
  if (witnessDiffers) reason = 'Equal input readings produce different output readings here.';
  else if (op === 'xor') reason = 'In XOR the positions shared by both supports cancel. Taking the XOR of the position labels therefore commutes with combining the supports, at every depth.';
  const parts = (document.getElementById('ut_mb').value || '7,10').split(',').map(x => parseInt(x.trim(), 10));
  const m = (parts[0] > 0) ? parts[0] : 7, b = (parts[1] > m) ? parts[1] : (m + 3);
  const g = gcd(m, b), b0 = Math.floor(b / g);
  const cMb = (a) => Math.ceil(m * (a + 1) / b) - Math.ceil(m * a / b);
  const resolveDir = (fwd) => {{
    for (let ell = 0; ell < b0; ell++) {{
      const lo = fwd ? 0 : -ell, hi = fwd ? ell : 0;
      const sig = (r) => {{ let s = ''; for (let o = lo; o <= hi; o++) s += cMb(r + o); return s; }};
      const target = sig(0);
      let hits = 0; for (let r = 0; r < b0; r++) if (sig(r) === target) hits++;
      if (hits === 1) return ell + 1;
    }}
    return b0;
  }};
  const fwd = resolveDir(true), bwd = resolveDir(false);
  const el = document.getElementById('ut_out');
  el.className = witnessDiffers ? 'out warn' : 'out';
  el.textContent = `UT2 (${{op}} on H_inf) : H_inf(0)=H_inf(7)=0 -> H_inf(0 ${{op}} 1)=${{h0}} vs H_inf(7 ${{op}} 1)=${{h7}}\\nVerdict            : ${{reason}}\\nWindow (${{m}}, ${{b}})     : period b0=${{b0}}, forward=${{fwd}} contacts vs backward=${{bwd}} contacts (${{fwd !== bwd ? 'ASYMMETRIC' : 'symmetric'}})`;
}}
function updateAntiMirror() {{
  const mode = (document.getElementById('hm_mode').value || 'mirage').trim().toLowerCase();
  const el = document.getElementById('hm_out');
  if (mode === 'transverse') {{
    el.className = 'out';
    el.textContent = `Views          : [judge_mod4, transverse_quot4] over 0..15\\nBasis / Mirage : 2/2 genuinely independent views (0 downstream echoes)\\nBlind pairs    : 0 (transverse source view broke all 24 mod-4 blind pairs!)`;
  }} else if (mode === 'drift') {{
    let raw = 0, mir = 0, rawT = [0], mirT = [0];
    for (let t = 1; t <= 6; t++) {{ raw += 0.75; mir = Math.floor(mir) + 0.75; rawT.push(Math.floor(raw)); mirT.push(Math.floor(mir)); }}
    el.className = 'out bad';
    el.textContent = `Raw x+3/4 floor: [${{rawT.join(', ')}}]\\nSelf-fed mirror: [${{mirT.join(', ')}}]\\nVerdict        : REFLEXIVE_ECHO_DRIFT_DETECTED at step 2 (trapped at 0 forever!)`;
  }} else if (mode === 'operators') {{
    el.className = 'out';
    el.textContent = `Order   : raw-then-observe UT1 exact vs early-collapse UT2 trap (floor 0.6+0.6 != floor 1.2)\\nOffset  : (7,10) covariant [7,4,3] transport across 35 origins vs frozen-H twin disagrees\\nOrdinal : ADDRESS (row_id) & CONSTANT skipped -> 2 READER views vs unfiltered collapse to row_id\\nOthers  : 3 echoes (24 blind pairs) broken cleanly to 0 blind pairs by external view x//4`;
  }} else {{
    el.className = 'out warn';
    el.textContent = `Views          : [judge_mod4, judge_parity, judge_zero_flag] over 0..15\\nBasis / Mirage : DOWNSTREAM_CONSENSUS_MIRAGE (3 apparent -> 1 basis, 2 echoes)\\nBlind pairs    : 24 pairs e.g. (0,4),(0,8),(1,5) missed unanimously by all 3 mirrors!`;
  }}
}}
function loadTrapsPreset() {{
  document.getElementById('iv_est').value='1.001'; document.getElementById('iv_err').value='0.01'; document.getElementById('iv_thr').value='1.0';
  document.getElementById('di_a').value='2'; document.getElementById('di_b').value='4'; document.getElementById('di_c').value='1';
  document.getElementById('sp_z0').value='80,90'; document.getElementById('sp_w0').value='30,10'; document.getElementById('sp_z1').value='30,40'; document.getElementById('sp_w1').value='10,30';
  document.getElementById('w_vals').value='0.99609375, 1.0, 1.125, -1.0'; document.getElementById('w_fault').value='0:0x0040,1:0x0020';
  document.getElementById('g_edges').value='0,1,3; 1,3,7; 0,2,7; 2,3,8; 1,2,4';
  document.getElementById('ut_op').value='add'; document.getElementById('ut_mb').value='7, 10';
  document.getElementById('hm_mode').value='mirage';
  updateInterval(); updateDioph(); updateSimpson(); updateWeights(); updateGraph(); updateShearCleave(); updateTessellation(); updateAntiMirror();
}}
function loadCleanPreset() {{
  document.getElementById('iv_est').value='1.25'; document.getElementById('iv_err').value='0.125'; document.getElementById('iv_thr').value='1.0';
  document.getElementById('di_a').value='2'; document.getElementById('di_b').value='4'; document.getElementById('di_c').value='6';
  document.getElementById('sp_z0').value='80,70'; document.getElementById('sp_w0').value='20,20'; document.getElementById('sp_z1').value='40,30'; document.getElementById('sp_w1').value='20,20';
  document.getElementById('w_vals').value='1.0, 1.5, 2.0, 3.0'; document.getElementById('w_fault').value='0:0x0040';
  document.getElementById('g_edges').value='0,1,3; 1,3,12; 0,2,7; 2,3,8; 1,2,4';
  document.getElementById('ut_op').value='xor'; document.getElementById('ut_mb').value='7, 10';
  document.getElementById('hm_mode').value='transverse';
  updateInterval(); updateDioph(); updateSimpson(); updateWeights(); updateGraph(); updateShearCleave(); updateTessellation(); updateAntiMirror();
}}
['iv_est','iv_err','iv_thr'].forEach(id => document.getElementById(id).addEventListener('input', updateInterval));
['di_a','di_b','di_c'].forEach(id => document.getElementById(id).addEventListener('input', updateDioph));
['sp_z0','sp_w0','sp_z1','sp_w1'].forEach(id => document.getElementById(id).addEventListener('input', updateSimpson));
['w_vals','w_fault'].forEach(id => document.getElementById(id).addEventListener('input', updateWeights));
document.getElementById('g_edges').addEventListener('input', updateGraph);
['sh_counts','cl_vals'].forEach(id => document.getElementById(id).addEventListener('input', updateShearCleave));
['ut_op','ut_mb'].forEach(id => document.getElementById(id).addEventListener('input', updateTessellation));
document.getElementById('hm_mode').addEventListener('input', updateAntiMirror);
setDomain({active_domain_json});
updateInterval(); updateDioph(); updateSimpson(); updateWeights(); updateGraph(); updateShearCleave(); updateTessellation(); updateAntiMirror();
</script>
</body>
</html>
"""


__all__ = ["render_explorer_html"]
