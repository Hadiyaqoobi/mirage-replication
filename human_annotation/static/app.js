/* ═══════════════════════════════════════════════════════════════════
   app.js — Human Annotation Tool with AI Pre-fill & Blind Mode
   ═══════════════════════════════════════════════════════════════════ */

const IS_BLIND = window.BLIND || false;

// ── Configuration ────────────────────────────────────────────────

const MODES = [
    { key: 'death_loops', label: 'Death Loops', color: '#ef4444', shortcut: '1' },
    { key: 'phantom_environment_bugs', label: 'Phantom Env Bugs', color: '#f97316', shortcut: '2' },
    { key: 'silent_regressions', label: 'Silent Regressions', color: '#eab308', shortcut: '3' },
    { key: 'context_amnesia', label: 'Context Amnesia', color: '#3b82f6', shortcut: '4' },
    { key: 'human_bail_out', label: 'Human Bail-Out', color: '#8b5cf6', shortcut: '5' },
];

const QUICK_CONFIRM_DELAY_MS = 10000; // 10 seconds before quick confirm is enabled

// Keyword lists for highlighting
const KEYWORDS = {
    death_loops: {
        tier1: [
            'stuck in a loop', 'same fix over and over', 'kept trying the same',
            'going in circles', 'infinite loop', 'back and forth between'
        ],
        tier2: [
            'loop', 'stuck', 'same error', 'kept trying', 'over and over',
            'cycling', 'repeatedly', '10 rounds', 'repetitive'
        ]
    },
    phantom_environment_bugs: {
        tier1: [
            'restart the server', 'port was occupied', 'API key expired', 'Docker crashed',
            'environment variable', 'stale cache', 'database was down'
        ],
        tier2: [
            'server', 'port', 'docker', 'config', 'environment', 'cache', 'database', 'deploy',
            'api key', 'ssl', 'container', 'restart', 'reboot', 'occupied', 'expired',
            'pip install', 'npm install'
        ]
    },
    silent_regressions: {
        tier1: [
            'broke something else', 'silently broke', 'stopped working', 'regression',
            'introduced a new bug', 'unintended side effect'
        ],
        tier2: [
            'broke', 'broken', 'side effect', 'silently', 'new bug', 'cascading', 'downstream'
        ]
    },
    context_amnesia: {
        tier1: [
            'forgot we were using', 'lost track of', 'deleted what we added', 're-introduced',
            'start from scratch', 'contradicted itself', 'context window'
        ],
        tier2: [
            'forgot', 'forgotten', 'context', 'overwrote', 'deleted', 'token limit', 'amnesia',
            'hallucinated', 'previous'
        ]
    },
    human_bail_out: {
        tier1: [
            "I'll just write it myself", 'gave up on the AI', 'took over manually',
            "can't trust", 'waste of time', 'faster to do it myself'
        ],
        tier2: [
            'manually', 'myself', 'gave up', 'took over', 'bail', 'trust', 'frustrated',
            "can't handle", 'not working', 'abandon'
        ]
    }
};

// Codebook definitions
const CODEBOOK = {
    death_loops: {
        title: 'Death Loops',
        definition: 'The AI coding agent enters a cycle where it repeatedly attempts the same or similar fix for an error, failing each time without meaningful progress or strategy change.',
        include: [
            'The developer describes the AI trying the same approach 3+ times',
            'The AI cycles between two or more failed solutions without converging',
            'The developer explicitly states the AI "got stuck" or "kept trying the same thing"'
        ],
        exclude: [
            'The AI tries 2 different approaches (this is iterative debugging, not a loop)',
            'The developer is the one repeating prompts (this is human iteration, not AI looping)',
            'General slowness without repetition'
        ],
        pos: [
            '"The agent kept trying to fix the import error by changing the module name back and forth"',
            '"It went through 10 rounds of adding and removing the same dependency"',
            '"Codex got stuck in an infinite loop trying to create the project structure"'
        ],
        neg: [
            '"The AI suggested a fix, it didn\'t work, so we tried a different approach" (iteration, not loop)',
            '"The build was slow" (performance, not looping)',
            '"We had to prompt it several times" (human-driven retry, not AI loop)'
        ]
    },
    phantom_environment_bugs: {
        title: 'Phantom Environment Bugs',
        definition: 'The AI attempts to fix the application code when the actual root cause is an environmental issue (server state, port conflict, database corruption, stale cache, wrong config, missing API key, etc.).',
        include: [
            'The real fix required restarting a service, clearing cache, or changing config',
            'The AI modified source code in response to an environment-level error',
            'The developer identifies that the problem was "not in the code"'
        ],
        exclude: [
            'The code genuinely had a bug AND there was also an env issue',
            'The AI correctly identified the environment issue',
            'Config-as-code issues (e.g., Dockerfile bugs are code bugs)'
        ],
        pos: [
            '"The AI kept editing the database query, but we just needed to restart the server"',
            '"It tried to fix the connection code, but the real issue was the port was occupied"',
            '"The model kept changing the API call format, but the API key was just expired"'
        ],
        neg: [
            '"The Docker config was wrong and the AI fixed it" (config IS code)',
            '"The AI identified we needed to restart" (correct diagnosis)',
            '"There was a network timeout" (transient, not misdiagnosis)'
        ]
    },
    silent_regressions: {
        title: 'Silent Regressions',
        definition: 'While attempting to fix one issue, the AI introduces a new bug or breaks existing functionality in a different part of the system, without acknowledging or noticing the breakage.',
        include: [
            'A previously working feature stops working after the AI\'s change',
            'The AI does not mention or test the broken functionality',
            'The developer discovers the regression independently'
        ],
        exclude: [
            'The AI explicitly notes a trade-off or known side effect',
            'The breakage was in the same function/component being edited (that\'s the original bug)',
            'The developer asked the AI to make a breaking change'
        ],
        pos: [
            '"It fixed the login but broke the registration page silently"',
            '"The database migration worked but silently dropped a column used elsewhere"',
            '"After the AI\'s CSS fix, the mobile layout was completely broken"'
        ],
        neg: [
            '"The AI said this change might affect the API" (acknowledged, not silent)',
            '"The fix had a typo" (same component, not regression)',
            '"We decided to remove that feature" (intentional)'
        ]
    },
    context_amnesia: {
        title: 'Context Amnesia',
        definition: 'The AI loses track of previously established context, decisions, code changes, or conversation history during a session, leading to contradictory actions or forgotten requirements.',
        include: [
            'The AI re-introduces code it previously removed',
            'The AI asks about something already discussed',
            'The AI forgets a constraint or requirement stated earlier',
            'The AI silently deletes or overwrites previous work'
        ],
        exclude: [
            'The session naturally moved to a new topic (context switch, not amnesia)',
            'The AI has a genuine new context window (new session)',
            'The developer changed requirements'
        ],
        pos: [
            '"The AI forgot we were using TypeScript and started writing JavaScript"',
            '"It deleted the error handling we added 5 minutes ago"',
            '"The model forgot the context of the user\'s previous interactions"'
        ],
        neg: [
            '"We started a new session" (fresh context, not amnesia)',
            '"The developer changed the requirements" (not AI forgetting)',
            '"Different prompt, different output" (expected behavior)'
        ]
    },
    human_bail_out: {
        title: 'Human Bail-Out',
        definition: 'The developer explicitly stops using the AI agent and writes code manually, due to loss of trust, frustration, or the judgment that it would be faster to do it themselves.',
        include: [
            'The developer explicitly states they\'re "doing it manually" or "writing it myself"',
            'The developer expresses loss of trust in the AI\'s output',
            'The developer takes over after multiple failed AI attempts',
            'The developer says the AI "can\'t handle this"'
        ],
        exclude: [
            'The developer makes a small edit to AI-generated code (collaboration, not bail-out)',
            'The task naturally completed and the developer moved on',
            'The developer is teaching/explaining, not bailing out'
        ],
        pos: [
            '"I\'m just going to write it myself, I don\'t want to spend hours debugging"',
            '"We can\'t keep relying on this AI tool. It\'s just not working for us"',
            '"I had to take over because the agent couldn\'t handle the complexity"'
        ],
        neg: [
            '"I tweaked the output slightly" (normal editing)',
            '"The AI finished and I moved on to manual testing" (task complete)',
            '"I showed the AI how to do it, then it continued" (teaching)'
        ]
    }
};


// ── State ────────────────────────────────────────────────────────

let passages = [];
let currentIndex = 0;
let annotations = {};
let passageStartTime = null;
let selectedText = '';
let saveTimeout = null;
let quickConfirmTimerId = null;
let quickConfirmReady = false;


// ── Init ─────────────────────────────────────────────────────────

async function init() {
    // Load passages (now includes prefill data)
    const pResp = await fetch('/api/passages');
    passages = await pResp.json();

    // Load existing annotations
    const aResp = await fetch('/api/annotations');
    annotations = await aResp.json();

    // Jump to specific passage if requested
    if (window.JUMP_TO) {
        const idx = passages.findIndex(p => p.id === window.JUMP_TO);
        if (idx >= 0) currentIndex = idx;
    } else {
        // Find first unannotated passage
        const firstUnannotated = passages.findIndex(p => !annotations[p.id]);
        if (firstUnannotated >= 0) currentIndex = firstUnannotated;
    }

    buildModeCards();
    buildSelectionButtons();
    bindEvents();
    renderPassage();
}


// ── Build UI ─────────────────────────────────────────────────────

function buildModeCards() {
    const container = document.getElementById('modes-section');
    container.innerHTML = MODES.map(m => {
        // In blind mode: no AI chip row, no status badge, radios start UNSET
        const aiRow = IS_BLIND ? '' : `<div class="ai-prefill-row" id="ai-row-${m.key}"></div>`;
        const statusBadge = IS_BLIND ? '' : `<span class="status-badge" id="status-${m.key}"></span>`;
        const absentChecked = IS_BLIND ? '' : ' checked';
        return `
        <div class="mode-card" data-mode="${m.key}" id="card-${m.key}">
            ${aiRow}
            <div class="mode-top">
                <span class="mode-label">${m.label}</span>
                <div class="radio-group">
                    <label><input type="radio" name="${m.key}" value="0"${absentChecked}> Absent</label>
                    <label><input type="radio" name="${m.key}" value="1"> Present</label>
                </div>
                <button class="codebook-btn" data-mode="${m.key}" title="Show codebook definition">?</button>
                ${statusBadge}
            </div>
            <div class="evidence-row">
                <input type="text" class="evidence-input" id="evidence-${m.key}"
                       placeholder="Evidence text..." data-mode="${m.key}">
                <button class="paste-btn" data-mode="${m.key}" title="Paste selected text">Paste Selected</button>
            </div>
        </div>`;
    }).join('');
}

function buildSelectionButtons() {
    const container = document.getElementById('selection-buttons');
    container.innerHTML = MODES.map(m =>
        `<button class="sel-btn" data-mode="${m.key}">&rarr; ${m.label}</button>`
    ).join('');
}


// ── Prefill Logic ────────────────────────────────────────────────

function getPrefill(passage, modeKey) {
    const pf = passage.prefill || {};
    return pf[modeKey] || { present: 0, reasoning: null };
}

function isAllAbsentPrefill(passage) {
    return MODES.every(m => getPrefill(passage, m.key).present === 0);
}

function suggestConfidence(passage) {
    const anyPresent = MODES.some(m => getPrefill(passage, m.key).present === 1);
    const stratum = passage.stratum || '';

    if (anyPresent) {
        // AI flagged something — needs careful review
        return 1; // Low
    }
    if (stratum === 'negative' && !anyPresent) {
        // Negative stratum + AI says all absent — straightforward
        return 3; // High
    }
    // Borderline or positive_rich with all absent — could go either way
    return 2; // Med
}

function updateAIPrefillChips(passage) {
    for (const m of MODES) {
        const pf = getPrefill(passage, m.key);
        const row = document.getElementById(`ai-row-${m.key}`);
        if (pf.present === 1) {
            const snippet = pf.reasoning
                ? ` &mdash; "${pf.reasoning.length > 60 ? pf.reasoning.slice(0, 60) + '...' : pf.reasoning}"`
                : '';
            row.innerHTML = `<span class="ai-chip ai-present">&#129302; AI: Present${snippet}</span>`;
        } else {
            row.innerHTML = `<span class="ai-chip ai-absent">&#129302; AI: Absent</span>`;
        }
    }
}

function updateStatusBadges() {
    for (const m of MODES) {
        const badge = document.getElementById(`status-${m.key}`);
        const p = passages[currentIndex];
        const pf = getPrefill(p, m.key);
        const checked = document.querySelector(`input[name="${m.key}"]:checked`);
        const currentVal = checked ? parseInt(checked.value) : 0;

        if (currentVal === pf.present) {
            badge.className = 'status-badge confirmed';
            badge.textContent = '\u2713 Confirmed';
        } else {
            badge.className = 'status-badge overridden';
            badge.textContent = '\u21BB OVERRIDDEN';
        }
    }
}

function setupQuickConfirm(passage) {
    const bar = document.getElementById('quick-confirm-bar');
    const btn = document.getElementById('btn-quick-confirm');
    const timer = document.getElementById('quick-confirm-timer');

    // Clear previous timer
    if (quickConfirmTimerId) {
        clearInterval(quickConfirmTimerId);
        quickConfirmTimerId = null;
    }
    quickConfirmReady = false;

    if (isAllAbsentPrefill(passage)) {
        bar.classList.remove('hidden');
        btn.disabled = true;
        btn.classList.add('disabled');

        let remaining = QUICK_CONFIRM_DELAY_MS / 1000;
        timer.textContent = `Read the passage first (${remaining}s)`;

        quickConfirmTimerId = setInterval(() => {
            remaining--;
            if (remaining <= 0) {
                clearInterval(quickConfirmTimerId);
                quickConfirmTimerId = null;
                quickConfirmReady = true;
                btn.disabled = false;
                btn.classList.remove('disabled');
                timer.textContent = '';
            } else {
                timer.textContent = `Read the passage first (${remaining}s)`;
            }
        }, 1000);
    } else {
        bar.classList.add('hidden');
    }
}

function doQuickConfirm() {
    if (!quickConfirmReady) return;
    const p = passages[currentIndex];

    // Set all modes to absent (matching prefill)
    for (const m of MODES) {
        const radios = document.querySelectorAll(`input[name="${m.key}"]`);
        radios.forEach(r => { r.checked = (r.value === '0'); });
    }

    // Set confidence to 2
    document.querySelectorAll('.conf-btn').forEach(b => b.classList.remove('active'));
    document.getElementById('conf-2').classList.add('active');

    // Save and advance
    doSave();
    updateStatusBadges();
    goNext();
}


// ── Keyword Highlighting ─────────────────────────────────────────

function highlightPassage(text) {
    const marks = [];
    const lowerText = text.toLowerCase();

    for (const mode of MODES) {
        const kw = KEYWORDS[mode.key];

        for (const phrase of kw.tier1) {
            let searchFrom = 0;
            while (true) {
                const idx = lowerText.indexOf(phrase.toLowerCase(), searchFrom);
                if (idx === -1) break;
                marks.push({ start: idx, end: idx + phrase.length, cls: `kw-${mode.key}-t1`, priority: 2 });
                searchFrom = idx + 1;
            }
        }
        for (const phrase of kw.tier2) {
            const escaped = phrase.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
            const pattern = phrase.includes(' ')
                ? new RegExp(escaped, 'gi')
                : new RegExp(`\\b${escaped}\\b`, 'gi');
            let match;
            while ((match = pattern.exec(text)) !== null) {
                marks.push({ start: match.index, end: match.index + match[0].length, cls: `kw-${mode.key}-t2`, priority: 1 });
            }
        }
    }

    if (marks.length === 0) return escapeHTML(text);

    marks.sort((a, b) => b.priority - a.priority || a.start - b.start);
    const used = [];
    for (const m of marks) {
        const overlaps = used.some(u => m.start < u.end && m.end > u.start);
        if (!overlaps) used.push(m);
    }
    used.sort((a, b) => a.start - b.start);

    let result = '';
    let pos = 0;
    for (const m of used) {
        if (m.start > pos) result += escapeHTML(text.slice(pos, m.start));
        result += `<span class="${m.cls}">${escapeHTML(text.slice(m.start, m.end))}</span>`;
        pos = m.end;
    }
    if (pos < text.length) result += escapeHTML(text.slice(pos));
    return result;
}

function escapeHTML(str) {
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}


// ── Render ───────────────────────────────────────────────────────

function renderPassage() {
    if (passages.length === 0) return;

    const p = passages[currentIndex];
    const ann = annotations[p.id];
    const hasExistingAnnotation = !!ann;

    // Header
    document.getElementById('passage-counter').textContent = `Passage ${currentIndex + 1} of ${passages.length}`;
    document.getElementById('passage-title').textContent = `"${p.title}"`;

    const stratumEl = document.getElementById('passage-stratum');
    stratumEl.textContent = p.stratum;
    stratumEl.className = 'stratum-badge ' + p.stratum;

    // Progress
    const completed = Object.keys(annotations).length;
    const pct = Math.round(completed / passages.length * 100);
    document.getElementById('progress-fill').style.width = pct + '%';
    document.getElementById('progress-pct').textContent = pct + '%';

    // Passage text with highlighting
    document.getElementById('passage-text').innerHTML = highlightPassage(p.passage_text);

    // AI prefill chips (standard mode only)
    if (!IS_BLIND) {
        updateAIPrefillChips(p);
    }

    // Failure mode cards
    for (const m of MODES) {
        if (hasExistingAnnotation && ann[m.key]) {
            // Restore saved annotation
            const modeData = ann[m.key];
            const radios = document.querySelectorAll(`input[name="${m.key}"]`);
            radios.forEach(r => { r.checked = (parseInt(r.value) === modeData.present); });
            document.getElementById(`evidence-${m.key}`).value = modeData.evidence || '';
        } else if (IS_BLIND) {
            // Blind mode: radios UNSET, evidence empty
            const radios = document.querySelectorAll(`input[name="${m.key}"]`);
            radios.forEach(r => { r.checked = false; });
            document.getElementById(`evidence-${m.key}`).value = '';
        } else {
            // Standard mode: pre-fill from AI
            const pf = getPrefill(p, m.key);
            const radios = document.querySelectorAll(`input[name="${m.key}"]`);
            radios.forEach(r => { r.checked = (parseInt(r.value) === pf.present); });
            if (pf.present === 1 && pf.reasoning) {
                document.getElementById(`evidence-${m.key}`).value = pf.reasoning;
            } else {
                document.getElementById(`evidence-${m.key}`).value = '';
            }
        }

        // Warn if present but no evidence
        const card = document.getElementById(`card-${m.key}`);
        const checked = document.querySelector(`input[name="${m.key}"]:checked`);
        const isPresent = checked && checked.value === '1';
        const evidence = document.getElementById(`evidence-${m.key}`).value;
        card.classList.toggle('warn-evidence', isPresent && !evidence);
    }

    // Status badges (standard mode only)
    if (!IS_BLIND) {
        updateStatusBadges();
        setupQuickConfirm(p);
    }

    // Confidence
    const conf = hasExistingAnnotation ? (ann.confidence || 2)
        : (IS_BLIND ? 2 : suggestConfidence(p));
    document.querySelectorAll('.conf-btn').forEach(btn => {
        btn.classList.toggle('active', parseInt(btn.dataset.conf) === conf);
    });

    // Notes
    document.getElementById('notes-input').value = hasExistingAnnotation ? (ann.notes || '') : '';

    // Start timer
    passageStartTime = Date.now();
}


// ── Collect Current Annotation ───────────────────────────────────

function collectAnnotation() {
    const p = passages[currentIndex];
    const data = {
        passage_id: p.id,
        confidence: 0,
        notes: document.getElementById('notes-input').value,
        time_spent_seconds: 0,
    };

    // Time spent
    if (passageStartTime) {
        const existing = (annotations[p.id] || {}).time_spent_seconds || 0;
        data.time_spent_seconds = existing + Math.round((Date.now() - passageStartTime) / 1000);
    }

    // Failure modes
    for (const m of MODES) {
        const checked = document.querySelector(`input[name="${m.key}"]:checked`);
        const modeData = {
            present: checked ? parseInt(checked.value) : 0,
            evidence: document.getElementById(`evidence-${m.key}`).value,
        };
        if (!IS_BLIND) {
            modeData.prefill_was = getPrefill(p, m.key).present;
        }
        data[m.key] = modeData;
    }

    // Confidence
    const activeConf = document.querySelector('.conf-btn.active');
    data.confidence = activeConf ? parseInt(activeConf.dataset.conf) : 0;

    return data;
}


// ── Save ─────────────────────────────────────────────────────────

function scheduleSave() {
    if (saveTimeout) clearTimeout(saveTimeout);
    saveTimeout = setTimeout(doSave, 300);
    // Update status badges immediately (standard mode only)
    if (!IS_BLIND) updateStatusBadges();
}

async function doSave() {
    const data = collectAnnotation();
    annotations[data.passage_id] = data;

    try {
        const resp = await fetch('/api/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (!resp.ok) {
            const err = await resp.text();
            showSaveError(`Save failed (${resp.status}): ${err}`);
            return;
        }
        const result = await resp.json();
        if (result.ok) {
            showSaveIndicator();
        } else {
            showSaveError('Save failed: server returned error');
        }
    } catch (e) {
        console.error('Save failed:', e);
        showSaveError(`Save failed: ${e.message}. Is the server running?`);
    }

    // Update evidence warning
    for (const m of MODES) {
        const card = document.getElementById(`card-${m.key}`);
        const modeData = data[m.key];
        card.classList.toggle('warn-evidence', modeData.present === 1 && !modeData.evidence);
    }
}

async function doSaveExplicit() {
    await doSave();
}

function showSaveIndicator() {
    const el = document.getElementById('save-indicator');
    el.textContent = 'Saved \u2713';
    el.className = 'save-indicator';
    el.style.animation = 'none';
    el.offsetHeight;
    el.style.animation = '';
    setTimeout(() => el.classList.add('hidden'), 1500);
}

function showSaveError(msg) {
    const el = document.getElementById('save-indicator');
    el.textContent = '\u26A0 ' + msg;
    el.className = 'save-indicator save-error';
    el.style.animation = 'none';
    el.offsetHeight;
    el.style.animation = '';
    // Keep error visible longer
    setTimeout(() => el.classList.add('hidden'), 5000);
    // Also alert so user can't miss it
    alert('SAVE FAILED!\n\n' + msg + '\n\nMake sure the server is running: python app.py');
}


// ── Navigation ───────────────────────────────────────────────────

function checkEvidenceWarnings() {
    const data = collectAnnotation();
    let warnings = [];
    for (const m of MODES) {
        if (data[m.key].present === 1 && !data[m.key].evidence.trim()) {
            warnings.push(m.label);
        }
    }
    return warnings;
}

function goToPassage(index) {
    if (index < 0 || index >= passages.length) return;
    doSave();
    currentIndex = index;
    renderPassage();
    window.scrollTo(0, 0);
}

function goNext() {
    // In blind mode: all 5 modes must be classified before advancing
    if (IS_BLIND) {
        const unset = MODES.filter(m => !document.querySelector(`input[name="${m.key}"]:checked`));
        if (unset.length > 0) {
            alert('Please classify all 5 failure modes before continuing.\n\nUnset: ' + unset.map(m => m.label).join(', '));
            return;
        }
    }
    const warns = checkEvidenceWarnings();
    if (warns.length > 0) {
        console.log('Missing evidence for:', warns.join(', '));
    }
    goToPassage(currentIndex + 1);
}

function goPrev() {
    goToPassage(currentIndex - 1);
}

function goSkip() {
    goToPassage(currentIndex + 1);
}


// ── Text Selection ───────────────────────────────────────────────

function handleTextSelection() {
    const sel = window.getSelection();
    const text = sel.toString().trim();
    const bar = document.getElementById('selection-bar');

    if (text.length > 5) {
        selectedText = text;
        const truncated = text.length > 80 ? text.slice(0, 80) + '...' : text;
        document.getElementById('selection-text').textContent = `"${truncated}"`;
        bar.classList.remove('hidden');
    } else {
        if (!bar.contains(document.activeElement)) {
            setTimeout(() => {
                if (!window.getSelection().toString().trim()) {
                    bar.classList.add('hidden');
                }
            }, 200);
        }
    }
}

function pasteEvidence(modeKey) {
    if (!selectedText) return;
    const input = document.getElementById(`evidence-${modeKey}`);
    const existing = input.value.trim();
    input.value = existing ? existing + '; ' + selectedText : selectedText;
    scheduleSave();
    document.getElementById('selection-bar').classList.add('hidden');
}


// ── Codebook Modal ───────────────────────────────────────────────

function showCodebook(modeKey) {
    const cb = CODEBOOK[modeKey];
    if (!cb) return;

    document.getElementById('modal-title').textContent = cb.title;
    document.getElementById('modal-body').innerHTML = `
        <p><strong>Definition:</strong> ${cb.definition}</p>
        <h4>Inclusion Criteria</h4>
        <ul>${cb.include.map(i => `<li>${i}</li>`).join('')}</ul>
        <h4>Exclusion Criteria</h4>
        <ul>${cb.exclude.map(e => `<li>${e}</li>`).join('')}</ul>
        <h4>Positive Examples (code as PRESENT)</h4>
        <ul>${cb.pos.map(p => `<li class="example-pos">&check; ${p}</li>`).join('')}</ul>
        <h4>Negative Examples (code as ABSENT)</h4>
        <ul>${cb.neg.map(n => `<li class="example-neg">&cross; ${n}</li>`).join('')}</ul>
    `;
    document.getElementById('codebook-modal').classList.remove('hidden');
}

function hideCodebook() {
    document.getElementById('codebook-modal').classList.add('hidden');
}


// ── Event Binding ────────────────────────────────────────────────

function bindEvents() {
    // Navigation buttons
    document.getElementById('btn-prev').addEventListener('click', goPrev);
    document.getElementById('btn-next').addEventListener('click', goNext);
    document.getElementById('btn-prev-bottom').addEventListener('click', goPrev);
    document.getElementById('btn-next-bottom').addEventListener('click', goNext);
    document.getElementById('btn-skip').addEventListener('click', goSkip);

    // Explicit save button
    document.getElementById('btn-save-now').addEventListener('click', doSaveExplicit);

    // Quick confirm (standard mode only)
    const qcBtn = document.getElementById('btn-quick-confirm');
    if (qcBtn) qcBtn.addEventListener('click', doQuickConfirm);

    // Radio buttons — auto-save on change
    document.querySelectorAll('.mode-card input[type="radio"]').forEach(r => {
        r.addEventListener('change', scheduleSave);
    });

    // Evidence inputs — auto-save on input
    document.querySelectorAll('.evidence-input').forEach(input => {
        input.addEventListener('input', scheduleSave);
    });

    // Paste buttons
    document.querySelectorAll('.paste-btn').forEach(btn => {
        btn.addEventListener('click', () => pasteEvidence(btn.dataset.mode));
    });

    // Selection bar buttons
    document.querySelectorAll('.sel-btn').forEach(btn => {
        btn.addEventListener('click', () => pasteEvidence(btn.dataset.mode));
    });

    // Codebook buttons
    document.querySelectorAll('.codebook-btn').forEach(btn => {
        btn.addEventListener('click', () => showCodebook(btn.dataset.mode));
    });

    // Modal close
    document.getElementById('modal-close').addEventListener('click', hideCodebook);
    document.getElementById('codebook-modal').addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-overlay')) hideCodebook();
    });

    // Confidence buttons
    document.querySelectorAll('.conf-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.conf-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            scheduleSave();
        });
    });

    // Notes input
    document.getElementById('notes-input').addEventListener('input', scheduleSave);

    // Text selection
    document.getElementById('passage-text').addEventListener('mouseup', handleTextSelection);

    // Keyboard shortcuts
    document.addEventListener('keydown', handleKeyboard);
}

function handleKeyboard(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

    if (!document.getElementById('codebook-modal').classList.contains('hidden')) {
        if (e.key === 'Escape') hideCodebook();
        return;
    }

    switch (e.key) {
        case 'ArrowRight':
        case 'n':
        case 'N':
            e.preventDefault();
            goNext();
            break;
        case 'ArrowLeft':
        case 'p':
        case 'P':
            e.preventDefault();
            goPrev();
            break;
        case '1':
        case '2':
        case '3':
        case '4':
        case '5':
            if (e.shiftKey) {
                const confVal = parseInt(e.key);
                if (confVal >= 1 && confVal <= 3) {
                    document.querySelectorAll('.conf-btn').forEach(b => b.classList.remove('active'));
                    const btn = document.getElementById(`conf-${confVal}`);
                    if (btn) btn.classList.add('active');
                    scheduleSave();
                }
            } else {
                const modeIdx = parseInt(e.key) - 1;
                if (modeIdx >= 0 && modeIdx < MODES.length) {
                    const modeKey = MODES[modeIdx].key;
                    const radios = document.querySelectorAll(`input[name="${modeKey}"]`);
                    const current = document.querySelector(`input[name="${modeKey}"]:checked`);
                    const newVal = current && current.value === '1' ? '0' : '1';
                    radios.forEach(r => { r.checked = (r.value === newVal); });
                    scheduleSave();
                }
            }
            break;
        case 'Escape':
            document.getElementById('selection-bar').classList.add('hidden');
            break;
    }
}


// ── Start ────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', init);
