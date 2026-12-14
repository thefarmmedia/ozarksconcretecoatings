/* Shared calculator for the homepage and instant quote page. The Netlify form is declared in instant-quote.html. */
(() => {
  const root = document.querySelector('[data-quote-calculator]');
  if (!root) return;

  root.innerHTML = `
    <p class="color-banner" id="calculatorColor" hidden>Selected floor color <strong id="calculatorColorName"></strong></p>
    <div class="calc-panel" id="step1Panel">
      <div class="steps-bar" aria-label="Calculator progress">
        <div class="step-item active" id="step1Item">Step 1: Project Details</div>
        <span class="step-connector" aria-hidden="true">→</span>
        <div class="step-item" id="step2Item">Step 2: Unlock Price 🔒</div>
      </div>
      <h2>Step 1: Enter Project Details</h2>
      <p class="sub">Choose your options to calculate your estimated price range.</p>
      <fieldset class="project-fields" id="projectFields">
        <div class="field-pair">
            <div class="calculator-field">
              <label for="projectTypeSelect">Project type</label>
              <select id="projectTypeSelect">
                <option value="garage">Garage Floor</option>
                <option value="basement">Basement / Man Cave</option>
                <option value="patio">Patio / Outdoor</option>
                <option value="commercial">Commercial</option>
              </select>
            </div>
            <div class="calculator-field">
              <label for="sqftInput">Square footage</label>
              <input id="sqftInput" type="number" min="1" placeholder="e.g. 550"/>
            </div>
        </div>
        <div class="field-pair">
            <div class="calculator-field">
              <label for="systemSelect">Coating system</label>
              <select id="systemSelect">
                <option value="flake">Full Broadcast Flake</option>
                <option value="metallic">Metallic Epoxy</option>
                <option value="solid">Solid Color</option>
                <option value="commercial">Commercial Grade</option>
              </select>
            </div>
            <div class="calculator-field">
              <label for="conditionSelect">Concrete condition</label>
              <select id="conditionSelect">
                <option value="good">Good Condition</option>
                <option value="average">Minor Cracks / Repairs</option>
                <option value="rough">Significant Damage</option>
                <option value="unknown">Not Sure</option>
              </select>
            </div>
        </div>
        <div class="calculator-field">
          <label for="layoutSelect">Project layout</label>
          <select id="layoutSelect">
            <option value="standard">Standard Open Area</option>
            <option value="medium">Some Edges / Obstacles</option>
            <option value="complex">Complex / Tight / Detailed Layout</option>
          </select>
        </div>
        <details class="sqft-presets" id="sqftPresets">
          <summary>Common project sizes</summary>
          <div class="sqft-btns">
            <button type="button" class="sqft-btn" data-sqft="250" aria-pressed="false">1-Car (~250 sq ft)</button>
            <button type="button" class="sqft-btn" data-sqft="450" aria-pressed="false">2-Car (~450 sq ft)</button>
            <button type="button" class="sqft-btn" data-sqft="650" aria-pressed="false">3-Car (~650 sq ft)</button>
            <button type="button" class="sqft-btn" data-sqft="400" aria-pressed="false">Basement (~400 sq ft)</button>
            <button type="button" class="sqft-btn" data-sqft="300" aria-pressed="false">Patio (~300 sq ft)</button>
            <button type="button" class="sqft-btn" data-sqft="1500" aria-pressed="false">Commercial (~1,500 sq ft)</button>
          </div>
        </details>
      </fieldset>
      <div class="locked-preview-box">
        <div class="lpb-badge" id="previewBadge">🔒 Live Estimate Preview</div>
        <div class="lpb-label">Your estimated price range</div>
        <div class="lpb-range-wrap">
          <div class="preview-range" id="previewRange" aria-hidden="true">$—</div>
          <div class="lock-overlay" id="lockOverlay">Enter square footage to start calculating</div>
        </div>
        <p class="lpb-note" id="previewNote">Enter your contact information to reveal your price range and request a free on-site estimate.</p>
      </div>
      <button type="button" class="btn-main" id="showContactBtn">Unlock My Price Range →</button>
      <button type="button" class="btn-reset" id="resetProjectBtn">Reset Calculator</button>
    </div>

    <div id="step2Panel" style="display:none">
      <div class="unlock-section">
        <h2>Step 2: Unlock Your Price</h2>
        <p class="unlock-sub">Enter your contact information to reveal your ballpark estimate.</p>
        <form id="leadForm">
          <p hidden><label>Leave this field empty <input id="calculatorBotField" name="bot-field" type="text" autocomplete="off" tabindex="-1"/></label></p>
          <div class="field-pair">
            <div class="calculator-field">
              <label for="fname">First name</label>
              <input id="fname" type="text" placeholder="John" autocomplete="given-name" required/>
            </div>
            <div class="calculator-field">
              <label for="lname">Last name</label>
              <input id="lname" type="text" placeholder="Smith" autocomplete="family-name" required/>
            </div>
          </div>
          <div class="field-pair">
            <div class="calculator-field">
              <label for="phone">Phone number</label>
              <input id="phone" type="tel" placeholder="417-555-0000" autocomplete="tel" required/>
            </div>
            <div class="calculator-field">
              <label for="email">Email address</label>
              <input id="email" type="email" placeholder="you@email.com" autocomplete="email" required/>
            </div>
          </div>
          <div class="field-pair">
            <div class="calculator-field">
              <label for="zip">ZIP code</label>
              <input id="zip" type="text" placeholder="65714" autocomplete="postal-code" inputmode="numeric" required/>
            </div>
            <div class="calculator-field">
              <label for="bestContactTime">Best time to contact you (optional)</label>
              <select id="bestContactTime" name="best_time_to_contact">
                <option value="">Select a time</option>
                <option value="Morning (8 AM – noon)">Morning (8 AM – noon)</option>
                <option value="Afternoon (noon – 5 PM)">Afternoon (noon – 5 PM)</option>
                <option value="Evening (after 5 PM)">Evening (after 5 PM)</option>
                <option value="Any time">Any time</option>
              </select>
            </div>
          </div>
          <div class="sms-note" id="calculatorSmsNote">By submitting this form, you agree to receive SMS messages from Ozarks Concrete Coatings regarding your estimate request, appointment scheduling, and project updates. Message and data rates may apply. Reply STOP to unsubscribe.</div>
          <p id="calculatorSubmitError" role="alert" hidden></p>
          <button type="submit" class="btn-main" id="unlockBtn">Reveal My Ballpark Price Range</button>
        </form>
        <button type="button" class="btn-reset" id="backToProjectBtn">← Back to Project Details</button>
      </div>
    </div>

    <div class="result-card" id="resultCard" tabindex="-1">
      <div class="result-summary">
        <h2 class="result-label">Estimated Ballpark Investment</h2>
        <div class="result-range" id="resultRange"></div>
        <p class="result-desc" id="resultDesc"></p>

        <div class="result-includes">
          <div class="ri-item">Full mechanical diamond grinding</div>
          <div class="ri-item">Crack &amp; surface repairs as needed</div>
          <div class="ri-item">Professional primer coat</div>
          <div class="ri-item">Full coating system installation</div>
          <div class="ri-item">UV-stable polyaspartic topcoat</div>
          <div class="ri-item">Written lifetime warranty</div>
      </div>

        <div class="result-disclaimer">
          This is a ballpark estimate only. Final pricing is confirmed after an on-site visit where we measure your space, assess the concrete condition, and review your finish choices. Call <a href="tel:4174026821">417.402.6821</a> to schedule your free on-site quote.
        </div>
      </div>
      <div class="result-ctas">
        <a class="rc-btn rc-primary" href="/contact.html#quote-form">Request an On-Site Estimate</a>
        <a href="tel:4174026821" class="rc-btn rc-outline">Call 417-402-6821</a>
      </div>
      <button type="button" class="btn-reset">Start Over</button>
    </div>

    <aside class="calculator-info" id="calculatorInfo" aria-labelledby="calculatorInfoTitle">
      <h2 id="calculatorInfoTitle">Why Use This Calculator?</h2>
      <ul class="calculator-info-list">
        <li>
          <span class="calculator-info-icon" aria-hidden="true">🎯</span>
          <div><strong>A real starting point</strong><p>See a ballpark price based on your project details.</p></div>
        </li>
        <li>
          <span class="calculator-info-icon" aria-hidden="true">💎</span>
          <div><strong>Prep is included</strong><p>We factor concrete condition and layout into the estimate.</p></div>
        </li>
        <li>
          <span class="calculator-info-icon" aria-hidden="true">📍</span>
          <div><strong>Free on-site estimate</strong><p>We measure your space and confirm finish choices before giving you a written quote.</p></div>
        </li>
      </ul>
    </aside>
  `;
  const field = id => root.querySelector('#' + id);

  // ── FLOOR COLOR FROM EXISTING CALCULATOR LINKS ────────────────────────────────────────────────────
  const visualizerColors = ["Houndstooth", "Arrowhead", "Mushroom", "Nightfall", "Outback", "Ozark", "Tidal-Wave", "Wombat", "Creekbed", "Domino", "Carbon", "Safari", "Shoreline", "Orbit", "Feather-Grey", "Gravel", "Coyote", "Raven", "Glacier", "Cascade", "Agate", "Denali", "Europa", "Husky", "Yukon", "Yosemite", "Slate"];
  const requestedColor = new URLSearchParams(window.location.search).get('color');
  const visualizerColor = visualizerColors.includes(requestedColor) ? requestedColor : null;
  if (visualizerColor) {
    field('calculatorColorName').textContent = visualizerColor.replaceAll('-', ' ');
    field('calculatorColor').hidden = false;
  }
  // Set to 'ghl-webhook' to restore the previous calculator submission route.
  const CALCULATOR_LEAD_DESTINATION = 'netlify-forms';

  // ── STATE ────────────────────────────────────────────────────────────────
  let state = {
    type: 'garage',
    sqft: null,
    system: 'flake',
    condition: 'good',
    layout: 'standard'
  };

  function setSqft(value) {
    field('sqftInput').value = value;
    updateCalc();
  }

  function updateCalc() {
    const sqft = Number(field('sqftInput').value);
    state.sqft = Number.isFinite(sqft) && sqft > 0 ? sqft : null;
    state.type = field('projectTypeSelect').value;
    state.system = field('systemSelect').value;
    state.condition = field('conditionSelect').value;
    state.layout = field('layoutSelect').value;
    root.querySelectorAll('.sqft-btn').forEach(button => {
      button.setAttribute('aria-pressed', String(Number(button.dataset.sqft) === state.sqft));
    });

    const preview = field('previewRange');
    const overlay = field('lockOverlay');
    if (!state.sqft) {
      preview.textContent = '$—';
      overlay.textContent = 'Enter square footage to start calculating';
      return;
    }

    // Keep the estimate out of the page until the lead is accepted.
    preview.textContent = '$•,••• – $•,•••';
    overlay.textContent = 'Locked — unlock below to reveal';
  }

  function calcEstimate() {
    const sqft = state.sqft || 0;

    let lowRate = 5.50;
    let highRate = 7.50;

    if (state.system === 'metallic') { lowRate += 1.00; highRate += 1.50; }
    if (state.system === 'commercial') { lowRate += 0.50; highRate += 1.00; }

    if (state.condition === 'average' || state.condition === 'unknown') { lowRate += 0.50; highRate += 0.50; }
    if (state.condition === 'rough') { lowRate += 0.75; highRate += 1.00; }

    if (state.layout === 'medium') { lowRate += 0.25; highRate += 0.25; }
    if (state.layout === 'complex') { lowRate += 0.75; highRate += 1.00; }

    const low = Math.round(sqft * lowRate / 50) * 50;
    const high = Math.round(sqft * highRate / 50) * 50;

    return { low, high, lowRate, highRate, sqft };
  }

  function proceedToUnlock() {
    if (!state.sqft) {
      alert('Please enter or select your approximate square footage.');
      field('sqftInput').focus();
      return;
    }

    const panel = field('step2Panel');
    panel.style.display = 'block';
    field('step2Item').classList.add('active');
    field('calculatorInfo').hidden = true;
    panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function backToStep1() {
    field('calculatorSubmitError').hidden = true;
    field('step2Panel').style.display = 'none';
    field('step2Item').classList.remove('active');
    field('calculatorInfo').hidden = false;
    const button = field('showContactBtn');
    button.focus({ preventScroll: true });
    button.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  // ── REVEAL PRICE (FORM SUBMIT) ────────────────────────────────────────────
  async function revealPrice(e) {
    e.preventDefault();

    const btn = field('unlockBtn');
    if (btn.disabled || field('step2Panel').style.display === 'none') return;

    if (!state.sqft) {
      field('sqftInput').focus();
      alert('Please enter or select your approximate square footage.');
      return;
    }

    const projectFields = field('projectFields');
    const stepButtons = [
      field('showContactBtn'),
      field('resetProjectBtn'),
      field('backToProjectBtn')
    ];
    const error = field('calculatorSubmitError');
    const originalLabel = btn.textContent;
    error.hidden = true;

    const fname = field('fname').value.trim();
    const lname = field('lname').value.trim();
    const phone = field('phone').value.trim();
    const email = field('email').value.trim();
    const zip = field('zip').value.trim();

    const est = calcEstimate();

    const payload = {
      name: `${fname} ${lname}`,
      firstName: fname,
      lastName: lname,
      phone,
      email,
      zip,
      best_time_to_contact: field('bestContactTime').value,
      sms_consent: true,
      sms_consent_text: field('calculatorSmsNote').textContent.trim(),
      source: 'Ozarks Concrete Coatings Instant Calculator',
      page: window.location.href,
      project_type: state.type,
      sqft: est.sqft,
      coating_system: state.system,
      visualizer_color: visualizerColor,
      concrete_condition: state.condition,
      project_layout: state.layout,
      low_estimate: est.low,
      high_estimate: est.high,
      low_rate_per_sqft: est.lowRate,
      high_rate_per_sqft: est.highRate,
      estimate_range: `$${est.low.toLocaleString()} - $${est.high.toLocaleString()}`
    };

    btn.disabled = true;
    projectFields.disabled = true;
    stepButtons.forEach(button => { button.disabled = true; });
    btn.textContent = 'Calculating...';

    try {
      const botField = field('calculatorBotField');
      if (botField.value) throw new Error('Honeypot field was filled');
      await submitCalculatorLead(payload, botField.value);
    } catch (err) {
      console.error('Calculator submission failed:', err);
      error.textContent = 'We couldn’t confirm your request. Your details are still here. Please try again or call 417-402-6821.';
      error.hidden = false;
      projectFields.disabled = false;
      stepButtons.forEach(button => { button.disabled = false; });
      return;
    } finally {
      btn.disabled = false;
      btn.textContent = originalLabel;
    }

    showResult(est);
  }

  async function submitCalculatorLead(payload, botField) {
    const signal = AbortSignal.timeout?.(15000);
    if (CALCULATOR_LEAD_DESTINATION === 'ghl-webhook') {
      const WEBHOOK_URL = 'https://services.leadconnectorhq.com/hooks/89Z35Kec8GmMXb7deCkL/webhook-trigger/6697da81-4b7f-4109-a0ae-cd3a90e0bb56';
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        signal
      });
      if (!response.ok) throw new Error(`GoHighLevel returned HTTP ${response.status}`);
      return;
    }

    const body = new URLSearchParams({
      ...payload,
      'form-name': 'calculator-leads',
      'bot-field': botField,
      visualizer_color: payload.visualizer_color || ''
    });
    const response = await fetch('/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString(),
      signal
    });
    if (!response.ok) throw new Error(`Netlify Forms returned HTTP ${response.status}`);
  }

  function showResult(est) {
    const previewEl = field('previewRange');
    previewEl.textContent = `$${est.low.toLocaleString()} – $${est.high.toLocaleString()}`;
    previewEl.classList.add('visible');
    previewEl.removeAttribute('aria-hidden');
    field('previewBadge').textContent = 'Live Estimate';
    field('previewNote').hidden = true;
    field('lockOverlay').style.display = 'none';

    field('resultRange').textContent =
      `$${est.low.toLocaleString()} – $${est.high.toLocaleString()}`;

    const typeLabels = {
      garage: 'garage floor',
      basement: 'basement/mancave floor',
      patio: 'patio/outdoor coating',
      commercial: 'commercial floor coating'
    };
    const systemLabels = {
      flake: 'full broadcast flake system',
      metallic: 'metallic epoxy system',
      solid: 'solid color system',
      commercial: 'commercial broadcast system'
    };

    field('resultDesc').innerHTML =
      `Based on <strong>${est.sqft.toLocaleString()} sq ft</strong>, your ${typeLabels[state.type] || 'floor coating'} using a <strong>${systemLabels[state.system] || 'polyaspartic system'}</strong>, your project currently falls in the range above. The next step is a free on-site visit where we measure your space, assess the concrete, and give you a written quote.`;

    field('step2Panel').style.display = 'none';
    field('resultCard').classList.add('show');

    field('step2Item').classList.remove('active');
    field('step2Item').classList.add('done');
    field('step2Item').textContent = 'Step 2: Price Unlocked ✓';
    field('showContactBtn').hidden = true;
    field('resetProjectBtn').hidden = true;
    const result = field('resultCard');
    result.focus({ preventScroll: true });
    result.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function resetCalc() {
    field('projectTypeSelect').value = 'garage';
    field('sqftInput').value = '';
    field('systemSelect').value = 'flake';
    field('conditionSelect').value = 'good';
    field('layoutSelect').value = 'standard';
    field('sqftPresets').open = false;
    field('leadForm').reset();
    field('calculatorSubmitError').hidden = true;

    field('projectFields').disabled = false;
    ['showContactBtn', 'resetProjectBtn', 'backToProjectBtn'].forEach(id => {
      const button = field(id);
      button.hidden = false;
      button.disabled = false;
    });
    const step = field('step2Item');
    step.classList.remove('active', 'done');
    step.textContent = 'Step 2: Unlock Price 🔒';
    field('step2Panel').style.display = 'none';
    field('resultCard').classList.remove('show');
    field('resultRange').textContent = '';
    field('calculatorInfo').hidden = false;

    const preview = field('previewRange');
    preview.classList.remove('visible');
    preview.setAttribute('aria-hidden', 'true');
    field('previewBadge').textContent = '🔒 Live Estimate Preview';
    field('previewNote').hidden = false;
    field('lockOverlay').style.display = '';
    updateCalc();
    field('sqftInput').focus({ preventScroll: true });
    root.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  field('sqftInput').addEventListener('input', updateCalc);
  ['projectTypeSelect', 'systemSelect', 'conditionSelect', 'layoutSelect'].forEach(id => {
    field(id).addEventListener('change', updateCalc);
  });
  root.querySelectorAll('.sqft-btn').forEach(button => {
    button.addEventListener('click', () => setSqft(Number(button.dataset.sqft)));
  });
  field('showContactBtn').addEventListener('click', proceedToUnlock);
  field('backToProjectBtn').addEventListener('click', backToStep1);
  field('resetProjectBtn').addEventListener('click', resetCalc);
  root.querySelector('#resultCard .btn-reset').addEventListener('click', resetCalc);
  field('leadForm').addEventListener('submit', revealPrice);
})();
