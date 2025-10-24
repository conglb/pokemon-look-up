async function fetchMeta() {
  try {
    const res = await fetch('/api/meta');
    if (!res.ok) throw new Error('Failed to load meta');
    const meta = await res.json();
    const typeSel = document.getElementById('filter-type');
    const abilitySel = document.getElementById('filter-ability');
    // clear existing options except first
    typeSel.querySelectorAll('option:not(:first-child)').forEach(n => n.remove());
    abilitySel.querySelectorAll('option:not(:first-child)').forEach(n => n.remove());
    meta.types.forEach(t => {
      const o = document.createElement('option');
      o.value = t;
      o.textContent = t;
      typeSel.appendChild(o);
    });
    meta.abilities.forEach(a => {
      const o = document.createElement('option');
      o.value = a;
      o.textContent = a;
      abilitySel.appendChild(o);
    });
  } catch (err) {
    console.error('Could not load meta:', err);
  }
}

function buildQuery() {
  const params = new URLSearchParams();
  const q = document.getElementById('search').value.trim();
  const type = document.getElementById('filter-type').value;
  const ability = document.getElementById('filter-ability').value;
  if (q) params.set('name', q);
  if (type) params.set('type', type);
  if (ability) params.set('ability', ability);
  const qs = params.toString();
  return qs ? `?${qs}` : '';
}

async function loadPokemon() {
  const qs = buildQuery();
  const res = await fetch(`/api/pokemon${qs}`);
  const data = await res.json();
  const grid = document.getElementById('grid');
  grid.innerHTML = '';
  if (!Array.isArray(data) || data.length === 0) {
    grid.innerHTML = '<div class="text-center text-slate-600">No Pokémon found.</div>';
    return;
  }
  data.forEach(p => {
    const card = document.createElement('div');
    card.className = 'bg-white rounded-lg shadow p-4 flex flex-col items-center';
    card.innerHTML = `
      <img src="${p.image_url}" alt="${p.name}" class="w-32 h-32 object-contain mb-2" />
      <h2 class="font-semibold text-lg">${p.name} (#${p.id})</h2>
      <p class="text-sm text-slate-600">XP: ${p.base_experience} • H:${p.height} W:${p.weight}</p>
      <div class="mt-2 text-sm">
        <div><strong>Types:</strong> ${p.types.join(', ')}</div>
        <div><strong>Abilities:</strong> ${p.abilities.join(', ')}</div>
      </div>
    `;
    grid.appendChild(card);
  });
}

window.addEventListener('load', async () => {
  await fetchMeta();
  await loadPokemon();
  document.getElementById('apply').addEventListener('click', () => loadPokemon());
  document.getElementById('clear').addEventListener('click', () => {
    document.getElementById('search').value = '';
    document.getElementById('filter-type').selectedIndex = 0;
    document.getElementById('filter-ability').selectedIndex = 0;
    loadPokemon();
  });
  document.getElementById('search').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') loadPokemon();
  });
});
