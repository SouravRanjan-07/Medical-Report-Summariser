// Frontend JS: handles file upload to Node backend and displays results.
const form = document.getElementById('uploadForm');
const fileInput = document.getElementById('fileInput');
const jsonOutput = document.getElementById('jsonOutput');
const resultDiv = document.getElementById('result');
const summaryDiv = document.getElementById('summary');
const explanationsList = document.getElementById('explanations');
const errorsDiv = document.getElementById('errors');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  errorsDiv.classList.add('hidden');
  resultDiv.classList.add('hidden');

  const file = fileInput.files[0];
  if (!file) {
    alert('Please select a file.');
    return;
  }

  const fd = new FormData();
  fd.append('file', file);

  try {
    const resp = await fetch('http://localhost:3000/api/report', {
      method: 'POST',
      body: fd
    });
    
    if (!resp.ok) {
      throw new Error(`HTTP error! status: ${resp.status}`);
    }
    
    const data = await resp.json();
    jsonOutput.textContent = JSON.stringify(data, null, 2);
    // Display friendly parts if present
    if (data.summary) {
      summaryDiv.textContent = data.summary;
    } else {
      summaryDiv.textContent = '';
    }
    explanationsList.innerHTML = '';
    if (Array.isArray(data.explanations)) {
      data.explanations.forEach(ex => {
        const li = document.createElement('li');
        li.textContent = ex;
        explanationsList.appendChild(li);
      });
    }
    resultDiv.classList.remove('hidden');
  } catch (err) {
    errorsDiv.textContent = 'Error: ' + (err.message || err);
    errorsDiv.classList.remove('hidden');
  }
});
