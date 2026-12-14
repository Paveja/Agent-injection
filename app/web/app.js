const state = { items: [], editingId: null };
const list = document.querySelector('#item-list');
const dialog = document.querySelector('#item-dialog');
const form = document.querySelector('#item-form');
const notice = document.querySelector('#notice');

const money = value => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);

async function request(path, options = {}) {
  const response = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...options });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Something went wrong.');
  return data;
}

function render() {
  const query = document.querySelector('#search').value.trim().toLowerCase();
  const visible = state.items.filter(item => item.name.toLowerCase().includes(query));
  list.innerHTML = visible.map(item => `
    <tr>
      <td class="product-cell">${escapeHtml(item.name)}<span class="product-id">#${String(item.id).padStart(3, '0')}</span></td>
      <td class="money">${money(item.price)}</td>
      <td><span class="qty">${item.qty}</span></td>
      <td class="money">${money(item.price * item.qty)}</td>
      <td><div class="actions"><button class="icon-button" data-action="edit" data-id="${item.id}">Edit</button><button class="icon-button" data-action="delete" data-id="${item.id}">Delete</button></div></td>
    </tr>`).join('');
  document.querySelector('#empty-state').hidden = visible.length > 0;
  document.querySelector('#item-badge').textContent = state.items.length;
  document.querySelector('#unique-count').textContent = state.items.length;
  document.querySelector('#item-count').textContent = state.items.reduce((sum, item) => sum + item.qty, 0);
  document.querySelector('#total').textContent = money(state.items.reduce((sum, item) => sum + item.price * item.qty, 0));
}

function escapeHtml(value) {
  return value.replace(/[&<>'"]/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[character]));
}

function openDialog(item = null) {
  state.editingId = item?.id ?? null;
  form.reset();
  document.querySelector('#dialog-title').textContent = item ? 'Edit item' : 'Add item';
  document.querySelector('#form-error').textContent = '';
  if (item) {
    form.elements.name.value = item.name;
    form.elements.price.value = item.price;
    form.elements.qty.value = item.qty;
  }
  dialog.showModal();
  form.elements.name.focus();
}

async function loadItems() {
  try {
    const data = await request('/api/items');
    state.items = data.items;
    render();
  } catch (error) {
    notice.textContent = error.message;
  }
}

document.querySelector('#new-item').addEventListener('click', () => openDialog());
document.querySelector('#empty-add').addEventListener('click', () => openDialog());
document.querySelector('#search').addEventListener('input', render);
list.addEventListener('click', async event => {
  const button = event.target.closest('button');
  if (!button) return;
  const id = Number(button.dataset.id);
  const item = state.items.find(entry => entry.id === id);
  if (button.dataset.action === 'edit') openDialog(item);
  if (button.dataset.action === 'delete' && confirm(`Remove ${item.name}?`)) {
    try {
      await request(`/api/items/${id}`, { method: 'DELETE' });
      state.items = state.items.filter(entry => entry.id !== id);
      render();
    } catch (error) { notice.textContent = error.message; }
  }
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  const payload = { name: form.elements.name.value, price: form.elements.price.value, qty: form.elements.qty.value };
  const save = document.querySelector('#save-item');
  save.disabled = true;
  try {
    const item = await request(state.editingId ? `/api/items/${state.editingId}` : '/api/items', { method: state.editingId ? 'PUT' : 'POST', body: JSON.stringify(payload) });
    if (state.editingId) state.items = state.items.map(entry => entry.id === item.id ? item : entry);
    else state.items.push(item);
    dialog.close();
    render();
  } catch (error) { document.querySelector('#form-error').textContent = error.message; }
  finally { save.disabled = false; }
});

loadItems();
