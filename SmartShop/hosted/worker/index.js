const products = [
  {
    "id": 6,
    "name": "Water bottle",
    "category": "General",
    "description": "Reusable water bottle.",
    "price": 24900,
    "image": "💧"
  },
  {
    "id": 5,
    "name": "Electric kettle",
    "category": "Home appliances",
    "description": "Convenient hot water for everyday use.",
    "price": 99900,
    "image": "☕"
  },
  {
    "id": 4,
    "name": "Python basics",
    "category": "Books",
    "description": "An introductory programming book.",
    "price": 39900,
    "image": "📚"
  },
  {
    "id": 3,
    "name": "Rice 1 kg",
    "category": "Groceries",
    "description": "Everyday pantry staple.",
    "price": 8500,
    "image": "🍚"
  },
  {
    "id": 2,
    "name": "Cotton T-shirt",
    "category": "Fashion",
    "description": "Soft cotton casual wear.",
    "price": 49900,
    "image": "👕"
  },
  {
    "id": 1,
    "name": "Wireless headphones",
    "category": "Electronics",
    "description": "Comfortable everyday headphones.",
    "price": 149900,
    "image": "🎧"
  }
];
const css = "*{box-sizing:border-box}body{margin:0;background:#f2f4f6;color:#182331;font:16px system-ui,sans-serif}header{background:#172535;color:white}nav{max-width:1100px;margin:auto;padding:16px;display:flex;align-items:center;gap:20px;flex-wrap:wrap}nav a{color:white;text-decoration:none}nav .brand{font-size:25px;font-weight:800;margin-right:auto}nav .brand span{color:#ffbd55}nav form{margin:0}main.container{max-width:1100px;margin:24px auto;padding:0 18px;min-height:75vh}h1,h2,h3{line-height:1.25}h2{margin:24px 0 14px}h3{font-size:18px}a{color:#145a80}button,.button{display:inline-block;background:#ffbf59;color:#172535;border:0;border-radius:7px;padding:10px 16px;font:inherit;font-weight:650;cursor:pointer;text-decoration:none}button:hover,.button:hover{background:#efaa37}input,select,textarea{font:inherit;padding:10px;border:1px solid #c7cfd6;border-radius:6px;background:white;min-width:0}label{display:block;margin:14px 0}label input,label textarea{display:block;width:100%;margin-top:6px}textarea{min-height:90px}.hero{background:#dce9f0;padding:32px;border-radius:14px}.hero h1{font-size:clamp(24px,4vw,40px)}.search{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.search input{flex:1;min-width:100px}.products{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.products article,.panel{background:white;border:1px solid #dce1e6;padding:18px;border-radius:12px}.panel{margin:12px 0}.art{display:grid;place-items:center;background:#eef2f6;border-radius:8px;min-height:145px;font-size:65px;text-decoration:none;margin-bottom:14px}.products small{color:#5d6875}.price{font-size:20px;font-weight:750}.narrow{max-width:520px;margin:25px auto}.notice{background:#e4f0e5;padding:12px;border-radius:8px}footer{text-align:center;padding:24px;color:#52616f}\n";
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money = p => '₹'+(p/100).toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
const input = (name,value) => '<input type="hidden" name="'+name+'" value="'+esc(value)+'">';
const button = (action,title,fields='') => '<form method="post" action="'+action+'">'+fields+'<button>'+title+'</button></form>';
const redirect = path => new Response(null,{status:303,headers:{location:path}});
const hex = bytes => Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('');
async function passwordHash(password,salt){
  const enc=new TextEncoder();
  const key=await crypto.subtle.importKey('raw',enc.encode(password),'PBKDF2',false,['deriveBits']);
  return hex(await crypto.subtle.deriveBits({name:'PBKDF2',salt:enc.encode(salt),iterations:100000,hash:'SHA-256'},key,256));
}
let ready;
async function handle(req,env){
 const url=new URL(req.url), path=url.pathname, db=env.DB;
 if(!ready) ready=db.batch([
 'CREATE TABLE IF NOT EXISTS accounts(email TEXT PRIMARY KEY,salt TEXT NOT NULL,hash TEXT NOT NULL)',
 'CREATE TABLE IF NOT EXISTS visits(id TEXT PRIMARY KEY,email TEXT)',
 'CREATE TABLE IF NOT EXISTS basket(id TEXT,pid INTEGER,qty INTEGER,PRIMARY KEY(id,pid))',
 'CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY,email TEXT,address TEXT,items TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP)'
 ].map(sql=>db.prepare(sql))).catch(e=>{ready=null;throw e;});
 await ready;
 let sid=(req.headers.get('Cookie')||'').match(/(?:^|; *)shop_session=([a-f0-9-]{36})(?:;|$)/)?.[1];
 let session=sid && await db.prepare('SELECT * FROM visits WHERE id=?').bind(sid).first();
 const fresh=!session;
 if(fresh){sid=crypto.randomUUID();await db.prepare('INSERT INTO visits(id) VALUES(?)').bind(sid).run();session={};}
 const reply=(r)=>{r.headers.set('Cache-Control','private, no-store');if(fresh)r.headers.append('Set-Cookie','shop_session='+sid+'; Secure; HttpOnly; SameSite=Lax; Path=/');return r;};
 const rows=(await db.prepare('SELECT pid,qty FROM basket WHERE id=? ORDER BY pid').bind(sid).all()).results;
 const items=rows.map(r=>({...products.find(p=>p.id===r.pid),qty:r.qty}));
 const count=items.reduce((n,i)=>n+i.qty,0), total=items.reduce((n,i)=>n+i.qty*i.price,0);
 const page=(body,status=200)=>reply(new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SmartShop</title><style>'+css+'</style><header><nav><a class="brand" href="/">SmartShop<span>●</span></a><a href="/">Shop</a><a href="/cart">Cart ('+count+')</a>'+(session.email?'<a href="/orders">Orders</a>'+button('/logout','Logout'):'<a href="/login">Login</a><a href="/register">Register</a>')+'</nav></header><main class="container">'+body+'</main><footer>SmartShop · Demo store</footer></html>',{status,headers:{'content-type':'text/html; charset=utf-8'}}));
 let notice='';
 if(req.method==='POST'){
   if(req.headers.get('Origin')!==url.origin)return page('Invalid request origin.',403);
   const f=await req.formData(), val=k=>String(f.get(k)||'').trim();
   const pid=Number(val('pid'));
   if(path==='/cart/add'||path==='/cart/update'){
     if(!products.some(p=>p.id===pid))return page('Product unavailable.',404);
     if(path==='/cart/add')await db.prepare('INSERT INTO basket VALUES(?,?,1) ON CONFLICT(id,pid) DO UPDATE SET qty=min(99,qty+1)').bind(sid,pid).run();
     else{
       const qty=Number(val('quantity'));
       if(!Number.isInteger(qty)||qty<0||qty>99)return page('Choose a quantity from 0 to 99.',400);
       if(qty)await db.prepare('UPDATE basket SET qty=? WHERE id=? AND pid=?').bind(qty,sid,pid).run();
       else await db.prepare('DELETE FROM basket WHERE id=? AND pid=?').bind(sid,pid).run();
     }
     return reply(redirect('/cart'));
   }
   if(path==='/register'||path==='/login'){
     const email=val('email').toLowerCase(),password=String(f.get('password')||'');
     if(!/^[^\s@]+@[^\s@]+$/.test(email)||email.length>254||password.length<8||password.length>256)notice='Enter a valid email and a password of 8–256 characters.';
     else if(path==='/register'){
       const salt=crypto.randomUUID(),hash=await passwordHash(password,salt);
       const result=await db.prepare('INSERT OR IGNORE INTO accounts VALUES(?,?,?)').bind(email,salt,hash).run();
       if(result.meta.changes)return reply(redirect('/login?registered=1'));
       notice='Email already registered.';
     }else{
       const user=await db.prepare('SELECT * FROM accounts WHERE email=?').bind(email).first();
       if(user && user.hash===await passwordHash(password,user.salt)){
         const next=crypto.randomUUID();
         await db.batch([db.prepare('INSERT INTO visits VALUES(?,?)').bind(next,email),db.prepare('UPDATE basket SET id=? WHERE id=?').bind(next,sid),db.prepare('DELETE FROM visits WHERE id=?').bind(sid)]);
         const r=redirect('/');r.headers.set('Set-Cookie','shop_session='+next+'; Secure; HttpOnly; SameSite=Lax; Path=/');return r;
       }
       notice='Invalid email or password.';
     }
   }else if(path==='/logout'){
     await db.batch([db.prepare('DELETE FROM visits WHERE id=?').bind(sid),db.prepare('DELETE FROM basket WHERE id=?').bind(sid)]);
     return redirect('/');
   }else if(path==='/checkout'&&session.email&&count){
     const address=val('address');
     if(!address||address.length>1000)notice='Enter a delivery address of up to 1000 characters.';
     else{
       await db.batch([db.prepare('INSERT INTO purchases(email,address,items) SELECT ?,?,? WHERE EXISTS(SELECT 1 FROM basket WHERE id=?)').bind(session.email,address,JSON.stringify(items),sid),db.prepare('DELETE FROM basket WHERE id=?').bind(sid)]);
       return reply(redirect('/orders?placed=1'));
     }
   }
 }
 const add=p=>button('/cart/add','Add to cart',input('pid',p.id));
 if(path==='/'){
   const q=url.searchParams.get('q')||'',cat=url.searchParams.get('category')||'';
   const filtered=products.filter(p=>(!cat||p.category===cat)&&(p.name+' '+p.description).toLowerCase().includes(q.toLowerCase()));
   return page('<section class="hero"><h1>Find your everyday favourites.</h1><p>Electronics, fashion, groceries, books and more.</p></section><form class="search"><input aria-label="Search products" placeholder="Search products" name="q" value="'+esc(q)+'"><select aria-label="Category" name="category"><option value="">All categories</option>'+products.map(p=>'<option '+(cat===p.category?'selected':'')+'>'+esc(p.category)+'</option>').join('')+'</select><button>Search</button></form><h2>Explore products</h2><div class="products">'+(filtered.map(p=>'<article><a href="/product/'+p.id+'" class="art">'+p.image+'</a><small>'+p.category+'</small><h3><a href="/product/'+p.id+'">'+p.name+'</a></h3><p class="price">'+money(p.price)+'</p>'+add(p)+'</article>').join('')||'No products found.')+'</div>');
 }
 if(path.startsWith('/product/')){
   const p=products.find(p=>path==='/product/'+p.id);
   if(p)return page('<article class="panel"><div class="art">'+p.image+'</div><h1>'+p.name+'</h1><p>'+p.description+'</p><p class="price">'+money(p.price)+'</p>'+add(p)+'</article>');
 }
 if(path==='/login'||path==='/register'){
   const title=path==='/login'?'Login':'Register';
   return page('<section class="panel narrow"><h1>'+title+'</h1>'+(notice|| (url.searchParams.has('registered')?'Account created. Please log in.':''))+button(path,title,'<label>Email<input name="email" type="email" required></label><label>Password<input name="password" type="password" minlength="8" maxlength="256" required></label>')+'</section>');
 }
 if(path==='/cart')return page('<h1>Shopping cart</h1>'+(items.map(i=>'<article class="panel"><h3>'+i.name+'</h3><p>'+money(i.price)+' each · '+money(i.price*i.qty)+'</p>'+button('/cart/update','Update',input('pid',i.id)+'<input type="number" aria-label="Quantity" min="0" max="99" name="quantity" value="'+i.qty+'">')+button('/cart/update','Remove',input('pid',i.id)+input('quantity',0))+'</article>').join('')||'Your cart is empty.')+(count?'<h2>Total '+money(total)+'</h2><a class="button" href="/checkout">Checkout</a>':''));
 if(['/orders','/checkout'].includes(path)&&!session.email)return reply(redirect('/login'));
 if(path==='/checkout'){
   if(!count)return reply(redirect('/cart'));
   return page('<section class="panel narrow"><h1>Checkout</h1>'+notice+items.map(i=>'<p>'+i.name+' × '+i.qty+'</p>').join('')+'<h2>'+money(total)+'</h2><p>Demo checkout. No payment will be collected.</p>'+button(path,'Place demo order','<label>Delivery address<textarea name="address" required maxlength="1000"></textarea></label>')+'</section>');
 }
 if(path==='/orders'){
   const orders=(await db.prepare('SELECT * FROM purchases WHERE email=? ORDER BY id DESC').bind(session.email).all()).results;
   return page('<h1>My orders</h1>'+(url.searchParams.has('placed')?'<p class="notice">Demo order placed successfully.</p>':'')+(orders.map(o=>{const lines=JSON.parse(o.items);return '<article class="panel"><h2>Order #'+o.id+'</h2><p>'+o.created+' UTC · '+money(lines.reduce((n,i)=>n+i.price*i.qty,0))+'</p>'+lines.map(i=>'<p>'+i.name+' × '+i.qty+'</p>').join('')+'<p>Delivery: '+esc(o.address)+'</p></article>';}).join('')||'No orders yet.'));
 }
 return page('Page not found.',404);
}
export default {fetch:handle};
