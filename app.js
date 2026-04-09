const fileInput = document.getElementById('fileInput');
const processBtn = document.getElementById('processBtn');
const downloadBtn = document.getElementById('downloadBtn');
const manualText = document.getElementById('manualText');
const statusBox = document.getElementById('status');
const table = document.getElementById('resultTable');
const tbody = table.querySelector('tbody');

let lastRows = [];

function setStatus(message, isError = false) {
  statusBox.textContent = message;
  statusBox.style.color = isError ? '#b91c1c' : '';
}

function parseDocumentToRows(rawText) {
  const lines = rawText
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);

  const rows = [];
  let index = 1;

  for (const line of lines) {
    const keyValueMatch = line.match(/^([\p{L}\w\s.\-/#]{2,}?)\s*:\s*(.+)$/u);
    if (keyValueMatch) {
      rows.push({
        n: index++,
        campo: keyValueMatch[1].trim(),
        valor: keyValueMatch[2].trim(),
        origen: 'Campo detectado',
      });
    } else {
      rows.push({
        n: index++,
        campo: 'Párrafo',
        valor: line,
        origen: 'Texto libre',
      });
    }
  }

  return rows;
}

function renderRows(rows) {
  tbody.innerHTML = '';

  if (!rows.length) {
    table.classList.add('hidden');
    downloadBtn.disabled = true;
    return;
  }

  const fragment = document.createDocumentFragment();
  rows.forEach((row) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${row.n}</td>
      <td>${escapeHtml(row.campo)}</td>
      <td>${escapeHtml(row.valor)}</td>
      <td>${escapeHtml(row.origen)}</td>
    `;
    fragment.appendChild(tr);
  });

  tbody.appendChild(fragment);
  table.classList.remove('hidden');
  downloadBtn.disabled = false;
}

function escapeHtml(text) {
  return text
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function toCsv(rows) {
  const headers = ['N', 'Campo', 'Valor', 'Origen'];
  const body = rows.map((r) => [r.n, r.campo, r.valor, r.origen]);
  const all = [headers, ...body];
  return all
    .map((line) => line.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(','))
    .join('\n');
}

function downloadCsv() {
  const csv = toCsv(lastRows);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = 'documento_tabla.csv';
  link.click();
  URL.revokeObjectURL(link.href);
}

async function fileToText(file) {
  const lowerName = file.name.toLowerCase();

  if (lowerName.endsWith('.docx')) {
    if (!window.mammoth) {
      throw new Error('No se pudo cargar la librería para leer .docx.');
    }
    const arrayBuffer = await file.arrayBuffer();
    const result = await window.mammoth.extractRawText({ arrayBuffer });
    return result.value;
  }

  return await file.text();
}

async function processDocument() {
  setStatus('Procesando documento...');
  processBtn.disabled = true;

  try {
    let text = manualText.value.trim();

    if (!text && fileInput.files.length) {
      text = await fileToText(fileInput.files[0]);
    }

    if (!text) {
      setStatus('Primero sube un archivo o pega el texto.', true);
      renderRows([]);
      return;
    }

    const rows = parseDocumentToRows(text);
    lastRows = rows;
    renderRows(rows);
    setStatus(`Listo. Se generaron ${rows.length} filas.`);
  } catch (error) {
    setStatus(`Error: ${error.message}`, true);
    renderRows([]);
  } finally {
    processBtn.disabled = false;
  }
}

processBtn.addEventListener('click', processDocument);
downloadBtn.addEventListener('click', downloadCsv);
