'use strict';

// Credenciales de demostración. No utilizar este mecanismo como autenticación de producción.
const DEMO_EMAIL = 'admin@cafecontrol.test';
const DEMO_PASSWORD = 'CafeControl123';
const PRODUCTS_KEY = 'cafecontrol_products_v1';
const SESSION_KEY = 'cafecontrol_session_v1';

const $ = (id) => document.getElementById(id);
const loginView = $('loginView');
const appView = $('appView');
const loginForm = $('loginForm');
const productForm = $('productForm');
const modal = $('productModal');
let products = loadProducts();
let toastTimer;

function loadProducts() {
  try {
    const saved = localStorage.getItem(PRODUCTS_KEY);
    if (saved !== null) return JSON.parse(saved);
  } catch (error) { console.error('No se pudieron leer los productos:', error); }
  const initial = [
    {id:1,name:'Café americano',description:'Café espresso diluido con agua caliente.',category:'Bebidas',price:120,stock:25,availability:'Disponible'},
    {id:2,name:'Capuchino',description:'Espresso con leche vaporizada y espuma.',category:'Bebidas',price:175,stock:18,availability:'Disponible'},
    {id:3,name:'Croissant',description:'Croissant de mantequilla recién horneado.',category:'Alimentos',price:95,stock:0,availability:'No disponible'},
    {id:4,name:'Brownie de chocolate',description:'Postre de chocolate con textura suave.',category:'Postres',price:110,stock:12,availability:'Disponible'}
  ];
  localStorage.setItem(PRODUCTS_KEY, JSON.stringify(initial));
  return initial;
}
function saveProducts() { localStorage.setItem(PRODUCTS_KEY, JSON.stringify(products)); }
function showApp() { loginView.classList.add('hidden'); appView.classList.remove('hidden'); $('todayLabel').textContent = new Intl.DateTimeFormat('es-DO',{dateStyle:'long'}).format(new Date()); renderProducts(); }
function showLogin() { appView.classList.add('hidden'); loginView.classList.remove('hidden'); $('password').value=''; }
function showToast(message) { const toast=$('toast'); toast.textContent=message; toast.classList.add('show'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>toast.classList.remove('show'),2600); }
function escapeHTML(value) { return String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char])); }

loginForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const email = $('email').value.trim().toLowerCase();
  const password = $('password').value;
  if (!email || !password) { $('loginError').textContent='Completa el correo electrónico y la contraseña.'; return; }
  if (email !== DEMO_EMAIL || password !== DEMO_PASSWORD) { $('loginError').textContent='Correo o contraseña incorrectos.'; return; }
  sessionStorage.setItem(SESSION_KEY,'active'); $('loginError').textContent=''; showApp();
});
$('logoutButton').addEventListener('click', () => { sessionStorage.removeItem(SESSION_KEY); showLogin(); });
$('openCreateButton').addEventListener('click', () => openModal());
$('closeModalButton').addEventListener('click', closeModal);
$('cancelButton').addEventListener('click', closeModal);
modal.addEventListener('click', event => { if (event.target === modal) closeModal(); });
$('searchInput').addEventListener('input', renderProducts);
$('categoryFilter').addEventListener('change', renderProducts);
$('availabilityFilter').addEventListener('change', renderProducts);

function openModal(product=null) {
  productForm.reset(); $('productError').textContent='';
  $('productId').value=product ? product.id : '';
  $('modalTitle').textContent=product ? 'Editar producto' : 'Registrar producto';
  if (product) {
    $('productName').value=product.name; $('productDescription').value=product.description;
    $('productCategory').value=product.category; $('productPrice').value=product.price;
    $('productStock').value=product.stock; $('productAvailability').value=product.availability;
  }
  modal.classList.remove('hidden'); $('productName').focus();
}
function closeModal() { modal.classList.add('hidden'); productForm.reset(); $('productError').textContent=''; }
function validateProduct(data) {
  if (data.name.length < 3 || data.name.length > 60) return 'El nombre debe tener entre 3 y 60 caracteres.';
  if (data.description.length > 200) return 'La descripción no puede superar los 200 caracteres.';
  if (!['Bebidas','Alimentos','Postres'].includes(data.category)) return 'Selecciona una categoría válida.';
  if (!Number.isFinite(data.price) || data.price < 1 || data.price > 10000) return 'El precio debe estar entre RD$1 y RD$10,000.';
  if (!Number.isInteger(data.stock) || data.stock < 0 || data.stock > 500) return 'Las existencias deben ser un número entero entre 0 y 500.';
  if (!['Disponible','No disponible'].includes(data.availability)) return 'Selecciona un estado válido.';
  return '';
}
productForm.addEventListener('submit', event => {
  event.preventDefault();
  const id = $('productId').value;
  const data = {
    name:$('productName').value.trim(), description:$('productDescription').value.trim(),
    category:$('productCategory').value, price:Number($('productPrice').value),
    stock:Number($('productStock').value), availability:$('productAvailability').value
  };
  const error=validateProduct(data);
  if (error) { $('productError').textContent=error; return; }
  if (id) {
    const index=products.findIndex(product=>product.id===Number(id));
    if (index===-1) { $('productError').textContent='No se encontró el producto que intentas actualizar.'; return; }
    products[index]={...products[index],...data}; showToast('Producto actualizado correctamente.');
  } else {
    products.unshift({id:Date.now(),...data}); showToast('Producto registrado correctamente.');
  }
  saveProducts(); closeModal(); renderProducts();
});

function renderProducts() {
  const query=$('searchInput').value.trim().toLocaleLowerCase('es');
  const category=$('categoryFilter').value;
  const availability=$('availabilityFilter').value;
  const filtered=products.filter(product => {
    const matchesText=product.name.toLocaleLowerCase('es').includes(query) || product.description.toLocaleLowerCase('es').includes(query);
    return matchesText && (category==='Todas' || product.category===category) && (availability==='Todos' || product.availability===availability);
  });
  $('totalCount').textContent=products.length;
  $('availableCount').textContent=products.filter(p=>p.availability==='Disponible').length;
  $('unavailableCount').textContent=products.filter(p=>p.availability==='No disponible').length;
  $('productsTableBody').innerHTML=filtered.map(product=>`
    <tr data-testid="product-row-${product.id}">
      <td><span class="product-name">${escapeHTML(product.name)}</span><span class="product-description">${escapeHTML(product.description || 'Sin descripción')}</span></td>
      <td><span class="category-pill">${escapeHTML(product.category)}</span></td>
      <td>RD$ ${product.price.toFixed(2)}</td><td>${product.stock}</td>
      <td><span class="status-pill ${product.availability==='Disponible'?'available':'unavailable'}">${escapeHTML(product.availability)}</span></td>
      <td><div class="action-group"><button class="action-button" type="button" data-action="edit" data-id="${product.id}" data-testid="edit-product-${product.id}">Editar</button><button class="action-button delete" type="button" data-action="delete" data-id="${product.id}" data-testid="delete-product-${product.id}">Eliminar</button></div></td>
    </tr>`).join('');
  $('emptyState').classList.toggle('hidden',filtered.length!==0);
  $('productsTableBody').querySelectorAll('button[data-action]').forEach(button=>button.addEventListener('click',()=>handleProductAction(button.dataset.action,Number(button.dataset.id))));
}
function handleProductAction(action,id) {
  const product=products.find(item=>item.id===id); if (!product) return;
  if (action==='edit') { openModal(product); return; }
  if (action==='delete' && window.confirm(`¿Estás seguro de que deseas eliminar "${product.name}"?`)) {
    products=products.filter(item=>item.id!==id); saveProducts(); renderProducts(); showToast('Producto eliminado correctamente.');
  }
}

if (sessionStorage.getItem(SESSION_KEY)==='active') showApp(); else showLogin();
