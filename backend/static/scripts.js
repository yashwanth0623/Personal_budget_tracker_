async function loadCategories() {
    const res = await fetch('http://localhost:5000/categories');
    const cats = await res.json();
    const select = document.getElementById('categorySelect');
    cats.forEach(cat => {
      let opt = document.createElement('option');
      opt.value = cat.id;
      opt.innerText = `${cat.name} (${cat.type})`;
      select.appendChild(opt);
    });
  }
  
  document.getElementById('entryForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    await fetch('http://localhost:5000/entries', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        amount: document.getElementById('amount').value,
        category_id: document.getElementById('categorySelect').value,
        date: document.getElementById('date').value,
        description: document.getElementById('description').value
      })
    });
    alert("Entry added");
    loadSummary();
  });
  
  async function loadSummary() {
    const res = await fetch('http://localhost:5000/summary');
    const data = await res.json();
    const labels = data.map(d => `${d.category} (${d.type})`);
    const values = data.map(d => d.total);
    new Chart(document.getElementById('summaryChart'), {
      type: 'pie',
      data: {
        labels: labels,
        datasets: [{ data: values }]
      }
    });
  }
  
  loadCategories();
  loadSummary();
  