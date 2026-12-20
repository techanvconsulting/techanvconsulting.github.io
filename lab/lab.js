'use strict';
const $ = (selector) => document.querySelector(selector);
const svg = $('.instrument svg');
const tint = 'var(--accent)';
const muted = '#545451';

// Only trusted labels and coordinates from the scenarios below reach the diagram.
function shape(tag, attrs, text = '') {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  if (text) node.textContent = text;
  svg.append(node);
  return node;
}
function label(x, y, text, style = '', anchor = 'middle') {
  shape('text', { x, y, class: style, 'text-anchor': anchor }, text);
}
function wire(d, active = true, delay = 0) {
  const node = shape('path', {
    d,
    fill: 'none',
    stroke: active ? tint : muted,
    'stroke-width': active ? 2 : 1.5,
    pathLength: 1,
    class: active ? 'pulse' : '',
  });
  if (!active) node.setAttribute('stroke-dasharray', '0.014 0.012');
  node.style.setProperty('--delay', `${delay}ms`);
}
function box(x, y, width, text, active = false) {
  shape('rect', {
    x,
    y,
    width,
    height: 60,
    fill: active ? tint : '#141413',
    stroke: active ? tint : muted,
  });
  label(x + width / 2, y + 37, text, active ? 'dark' : '');
}
const scenarios = [
  {
    id: 'openarmor',
    questions: [
      'Which release record should match this change?',
      'Who can verify the file contents against the approved version?',
    ],
    title: 'What changed the file?',
    figure: '01 / Change timeline',
    brief:
      'A change to settings.json appears in a monitor log. Compare it with a release window and an operator record.',
    inputs: [
      ['actor', 'Changed by', ['Release job', 'Manual edit']],
      ['time', 'Time of change · UTC', ['01:30', '02:30', '03:30']],
    ],
    draw([actor, time]) {
      // One peak aligned to the event, surrounded by quiet activity.
      const event = 140 + time * 200;
      shape('rect', { x: 240, y: 53, width: 200, height: 214, fill: tint, opacity: 0.1 });
      label(340, 35, 'Release window', 'key');
      for (let i = 0; i <= 3; i++) {
        const x = 40 + i * 200;
        wire(`M${x} 52V268`, false);
        label(x, 307, `0${i + 1}:00`);
      }
      for (let row = 0; row < 26; row++) {
        const y = 183 + row * 3.1;
        const points = [];
        for (let x = 40; x <= 640; x += 3) {
          const offset = x - event;
          const pulse = Math.exp(-Math.pow(offset / (27 + row * 0.65), 2));
          const peak = (112 - row * 1.6) * pulse * (0.74 + 0.26 * Math.cos(offset / 8 + row * 0.12));
          const noise = Math.cos(x / 20 + row * 0.2) * 4 + Math.sin(x / 43 - row * 0.11) * 7;
          points.push(`${x},${(y - peak + noise).toFixed(1)}`);
        }
        wire('M' + points.join('L'), true, row * 8);
        svg.lastChild.setAttribute('opacity', 1 - row * 0.028);
      }
      shape('circle', { cx: event, cy: 62, r: 6, fill: tint });
      wire(`M${event} 64V270`);
      label(event, 287, ['01:30', '02:30', '03:30'][time], 'key');
      const reasons = [];
      if (actor !== 0) reasons.push('the edit was manual');
      if (time !== 1) reasons.push('it fell outside 02:00–03:00 UTC');
      return reasons.length
        ? [
            'Review this change.',
            `Flagged because ${reasons.join(' and ')}. Check the change ticket before treating this as an incident.`,
          ]
        : [
            'Matches the release plan.',
            'The release job wrote the file during the approved hour. This is expected timing, not proof that the contents are safe.',
          ];
    },
  },
  {
    id: 'warden',
    questions: [
      'Which team owns this source and approves read access?',
      'Where do we check permissions before sending text to the model?',
    ],
    title: 'Who can read this document?',
    figure: '02 / Access map',
    brief:
      'An assistant searches three sources on behalf of a user. Pick a role and a document to test this sample policy.',
    inputs: [
      ['role', 'User role', ['Support', 'Engineering', 'Finance']],
      ['source', 'Requested source', ['Help articles', 'Internal notes', 'Billing records']],
    ],
    draw([role, source]) {
      const person = this.inputs[0][2][role];
      const sources = this.inputs[1][2];
      const rules = [[0], [0, 1], [0, 2]];
      const allowed = rules[role].includes(source);
      box(6, 139, 164, person, true);
      wire('M170 169H244');
      sources.forEach((name, i) => {
        const y = 57 + 112 * i;
        const open = rules[role].includes(i);
        wire(`M343 169C412 169 355 ${y} 470 ${y}`, open, 130);
        box(470, y - 30, 202, name, source === i);
        label(570, y + 54, open ? 'Read' : 'Blocked', open ? 'key' : '');
      });
      for (let r = 51; r <= 72; r += 7)
        shape('circle', {
          cx: 294,
          cy: 169,
          r,
          stroke: tint,
          fill: '#131312',
          'fill-opacity': 0,
          opacity: 1 - (r - 51) / 26,
        });
      label(294, 176, 'Policy', 'key');
      const name = sources[source].toLowerCase();
      return allowed
        ? [
            'Read allowed.',
            source === 0
              ? 'Every role can read the help articles in this example. The assistant can use them to answer this request.'
              : `${person} has permission to read ${name}. The assistant can use this source for the current request.`,
          ]
        : [
            'Request blocked.',
            `Only ${this.inputs[0][2][source]} has access to ${name} in this example. The document stays out of the model’s context.`,
          ];
    },
  },
  {
    id: 'techanv-ai',
    questions: [
      'Which parts of a prompt may leave our network?',
      'Who can read the agent and model logs, and how long are they kept?',
    ],
    title: 'Where does the prompt go?',
    figure: '03 / Request route',
    brief:
      'An internal website sends a question to an AI assistant. Choose who hosts the agent and the model that answers it.',
    inputs: [
      ['agent', 'AI agent', ['Your network', 'Provider']],
      ['model', 'Language model', ['Your network', 'Provider']],
    ],
    draw([agent, model]) {
      const level = [109, 262];
      label(18, 38, 'Your network', 'key', 'start');
      label(18, 204, 'Provider', 'key', 'start');
      wire('M10 169H670', false);
      for (let i = 0; i < 2; i++) {
        const start = [0, agent][i],
          end = [agent, model][i];
        const x = 172 + i * 250;
        for (let j = -4; j <= 4; j++) {
          const y = level[start] + j * 5,
            z = level[end] + j * 5;
          wire(`M${x} ${y}C${x + 65} ${y} ${x + 19} ${z} ${x + 86} ${z}`, true, 200 * i + Math.abs(j) * 28);
          svg.lastChild.setAttribute('opacity', 1 - Math.abs(j) * 0.2);
        }
      }
      box(8, 79, 164, 'Website');
      box(258, level[agent] - 30, 164, 'AI agent', !!agent);
      box(508, level[model] - 30, 164, 'Model', !!model);
      if (!agent && !model)
        return [
          'Stays on your network.',
          'Your team operates both components. In this simplified route, neither the agent nor the model sends the prompt to a provider.',
        ];
      if (!agent)
        return [
          'Leaves at the model.',
          'Hosting the agent yourself is only half the decision. The agent still sends the prompt to a model provider for inference.',
        ];
      return [
        'Leaves at the agent.',
        model
          ? 'The provider processes the question at both steps. Check its data retention terms before sending sensitive information.'
          : 'The prompt reaches a provider before returning to your model. Hosting only the model yourself does not keep the request internal.',
      ];
    },
  },
];
const query = new URLSearchParams(location.search);
const demo = scenarios.find((d) => d.id === query.get('demo')) || scenarios[0];
const index = scenarios.indexOf(demo);
document.body.dataset.demo = demo.id;
const current = document.querySelectorAll('nav a')[index];
current.setAttribute('aria-current', 'page');
if (query.get('demo') === demo.id) document.title = `${current.lastChild.textContent} — TechAnv Engineering Lab`;
$('#project').href = `../#${demo.id}`;
$('#question').textContent = demo.title;
$('#figure').textContent = demo.figure;
$('#brief').textContent = demo.brief;
const form = $('#inputs');
for (const [key, title, options] of demo.inputs) {
  const group = document.createElement('fieldset');
  const legend = document.createElement('legend');
  legend.textContent = title;
  group.append(legend);
  options.forEach((choice, i) => {
    const label = document.createElement('label');
    const radio = document.createElement('input');
    radio.type = 'radio';
    radio.name = key;
    radio.value = String(i);
    radio.defaultChecked = i === 0;
    if (query.get(key) === radio.value) radio.checked = true;
    const text = document.createElement('span');
    text.textContent = choice;
    label.append(radio, text);
    group.append(label);
  });
  form.append(group);
}
for (const question of demo.questions) {
  const item = document.createElement('li');
  item.textContent = question;
  $('#notes ul').append(item);
}
$('#print').onclick = () => window.print();

let link;
function prepareBrief(choices, headline) {
  $('#reopen').href = link;
  $('#reopen').textContent = link;
  const subject = `TechAnv lab: ${demo.title}`;
  const selections = demo.inputs.map(([, title, options], i) => `${title}: ${options[choices[i]]}`);
  const body = [
    'Hi TechAnv,',
    'I tried this example in your engineering lab. How would you approach it in our environment?',
    selections.join('\n'),
    `Simulated result: ${headline}`,
    link,
  ].join('\n\n');
  $('#ask').href = `mailto:contact@techanv.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

function update() {
  const inputs = new FormData(form);
  svg.replaceChildren();
  const choices = demo.inputs.map(([key]) => Number(inputs.get(key)));
  const [headline, explanation] = demo.draw(choices);
  $('#result h3').textContent = headline;
  $('#result p').textContent = explanation;
  const params = new URLSearchParams(inputs);
  params.set('demo', demo.id);
  link = new URL('?' + params, location.href).href;
  history.replaceState(null, '', link);
  prepareBrief(choices, headline);
  $('#link').hidden = true;
  $('#copied').textContent = '';
}
form.addEventListener('change', update);
$('#reset').onclick = () => {
  form.reset();
  update();
};
let timer;
$('#share').onclick = async () => {
  try {
    await navigator.clipboard.writeText(link);
    $('#copied').textContent = 'Scenario link copied';
    clearTimeout(timer);
    timer = setTimeout(() => ($('#copied').textContent = ''), 2400);
  } catch {
    const field = $('#link');
    field.value = link;
    field.hidden = false;
    field.select();
    field.onblur = () => (field.hidden = true);
  }
};
update();
$('main').hidden = false;
$('#share').hidden = false;
