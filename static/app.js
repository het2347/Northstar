const API = "http://127.0.0.1:5000";
let products = [], cart = JSON.parse(localStorage.getItem("northstar-cart") || "{}");
const $ = id => document.getElementById(id);
const money = n => "₹" + Number(n).toLocaleString("en-IN", {maximumFractionDigits:2});
function saveCart(){localStorage.setItem("northstar-cart",JSON.stringify(cart));renderCart()}
function toast(msg){$("toast").textContent=msg;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2200)}
async function loadProducts(){
  try{
    const res=await fetch(API+"/api/products"); if(!res.ok) throw new Error("Could not load products");
    products=await res.json();
    const cats=[...new Set(products.map(p=>p.category))];
    $("category").innerHTML='<option value="">All categories</option>'+cats.map(c=>`<option>${escapeHtml(c)}</option>`).join("");
    renderProducts();
  }catch(e){$("products").innerHTML='<p>Could not connect to the shop. Start the backend and refresh.</p>'}
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function renderProducts(){
  const q=$("search").value.toLowerCase(), cat=$("category").value;
  const list=products.filter(p=>(p.name+" "+p.description).toLowerCase().includes(q)&&(!cat||p.category===cat));
  $("products").innerHTML=list.length?list.map(p=>`<article class="product-card">
    <div class="product-image"><img src="${escapeHtml(p.image)}" alt="${escapeHtml(p.name)}" loading="lazy"></div>
    <div class="product-info"><div><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.category)} · ${p.stock} in stock</p></div><span class="price">${money(p.price)}</span></div>
    <button class="add-btn" onclick="addToCart(${p.id})" ${p.stock<1?"disabled":""}>${p.stock<1?"Out of stock":"Add to bag +"}</button></article>`).join(""):'<p>No products found. Try another search.</p>';
}
function addToCart(id){const p=products.find(x=>x.id===id);if(!p)return;const current=cart[id]?.qty||0;if(current>=p.stock)return toast("No more stock available");cart[id]={qty:current+1};saveCart();toast("Added to your bag")}
function changeQty(id,delta){const p=products.find(x=>x.id===Number(id));if(!p)return;const next=(cart[id]?.qty||0)+delta;if(next<=0)delete cart[id];else if(next<=p.stock)cart[id]={qty:next};else toast("Stock limit reached");saveCart()}
function removeItem(id){delete cart[id];saveCart()}
function renderCart(){
  let count=0,total=0;const rows=[];
  for(const [id,v] of Object.entries(cart)){const p=products.find(x=>x.id===Number(id));if(!p)continue;count+=v.qty;total+=p.price*v.qty;
    rows.push(`<div class="cart-row"><img src="${escapeHtml(p.image)}" alt=""><div><h4>${escapeHtml(p.name)}</h4><p>${money(p.price)} each</p><div class="qty"><button onclick="changeQty(${p.id},-1)">−</button><span>${v.qty}</span><button onclick="changeQty(${p.id},1)">+</button></div></div><button class="remove" onclick="removeItem(${p.id})">Remove</button></div>`)}
  $("cartCount").textContent=count;$("cartItems").innerHTML=rows.join("")||'<p class="muted">Your bag is empty.</p>';$("cartTotal").textContent=money(total);$("checkoutTotal").textContent=money(total);$("checkoutBtn").disabled=count===0;
}
function openCart(){$("cartDrawer").classList.add("open");$("overlay").classList.add("show")}
function closeCart(){$("cartDrawer").classList.remove("open");$("overlay").classList.remove("show")}
$("cartToggle").onclick=openCart;$("closeCart").onclick=closeCart;$("overlay").onclick=closeCart;
$("search").addEventListener("input",renderProducts);$("category").addEventListener("change",renderProducts);
$("checkoutBtn").onclick=()=>{$("checkoutModal").classList.add("show");$("checkoutTotal").textContent=$("cartTotal").textContent};
$("closeCheckout").onclick=()=>$("checkoutModal").classList.remove("show");
$("checkoutModal").addEventListener("click",e=>{if(e.target===$("checkoutModal"))$("checkoutModal").classList.remove("show")});
$("checkoutForm").addEventListener("submit",async e=>{
  e.preventDefault();const button=e.target.querySelector("button[type=submit]");button.disabled=true;button.textContent="Placing order…";
  const form=new FormData(e.target),payload={name:form.get("name"),email:form.get("email"),address:form.get("address"),items:Object.entries(cart).map(([product_id,v])=>({product_id:Number(product_id),quantity:v.qty}))};
  try{const res=await fetch(API+"/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});const data=await res.json();if(!res.ok)throw new Error(data.error||"Order failed");
    cart={};saveCart();e.target.reset();$("checkoutModal").classList.remove("show");closeCart();await loadProducts();toast(`Order #${data.order_id} confirmed · ${money(data.total)}`);
  }catch(err){toast(err.message)}finally{button.disabled=false;button.textContent="Place demo order"}
});
loadProducts().then(renderCart);
