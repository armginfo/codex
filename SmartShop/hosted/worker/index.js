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
const css = "*{box-sizing:border-box}body{margin:0;background:#f2f4f6;color:#182331;font:16px system-ui,sans-serif}header{background:#172535;color:white}nav{max-width:1100px;margin:auto;padding:16px;display:flex;align-items:center;gap:20px;flex-wrap:wrap}nav a{color:white;text-decoration:none}nav .brand{font-size:25px;font-weight:800;margin-right:auto}nav .brand span{color:#ffbd55}nav form{margin:0}main.container{max-width:1100px;margin:24px auto;padding:0 18px;min-height:75vh}h1,h2,h3{line-height:1.25}h2{margin:24px 0 14px}h3{font-size:18px}a{color:#145a80}button,.button{display:inline-block;background:#ffbf59;color:#172535;border:0;border-radius:7px;padding:10px 16px;font:inherit;font-weight:650;cursor:pointer;text-decoration:none}button:hover,.button:hover{background:#efaa37}input,select,textarea{font:inherit;padding:10px;border:1px solid #c7cfd6;border-radius:6px;background:white;min-width:0}label{display:block;margin:14px 0}label input,label textarea{display:block;width:100%;margin-top:6px}textarea{min-height:90px}.hero{background:#dce9f0;padding:32px;border-radius:14px}.hero h1{font-size:clamp(24px,4vw,40px)}.search{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.search input{flex:1;min-width:100px}.products{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.products article,.panel{background:white;border:1px solid #dce1e6;padding:18px;border-radius:12px}.panel{margin:12px 0}.art{display:grid;place-items:center;background:#eef2f6;border-radius:8px;min-height:145px;font-size:65px;text-decoration:none;margin-bottom:14px}.products small{color:#5d6875}.price{font-size:20px;font-weight:750}.narrow{max-width:520px;margin:25px auto}.notice{background:#e4f0e5;padding:12px;border-radius:8px}footer{text-align:center;padding:24px;color:#52616f}\n\n.travel-links {\n  background: #104648;\n  color: #fff;\n  border-radius: 14px;\n  padding: 20px 24px;\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  flex-wrap: wrap;\n  gap: 16px;\n}\n.travel-links h2 { margin: 0; font-size: 1.5rem; color: #fff; }\n.travel-actions { display: flex; flex-wrap: wrap; gap: 10px; }\n.travel-actions a {\n  display: inline-flex;\n  align-items: center;\n  justify-content: center;\n  min-height: 44px;\n  padding: 8px 16px;\n  background: #ffce79;\n  color: #172535;\n  border-radius: 8px;\n  text-decoration: none;\n  font-weight: 700;\n}\n.travel-actions a:hover { background: #ffe3af; text-decoration: underline; }\n.travel-actions a:focus-visible { outline: 3px solid #fff; outline-offset: 3px; }\nselect[name=category], select[name=category] option { color: #172535; background-color: #fff; color-scheme: light; }\n@media (max-width: 520px) {\n  .travel-links { padding: 18px; }\n  .travel-actions { width: 100%; }\n  .travel-actions a { flex: 1 1 120px; }\n}\n";
const travelOffers = {
  "hotels": [
    {"id":"blr-garden","name":"Garden Court · Bengaluru","price":320000},
    {"id":"goa-palm","name":"Palm House · Goa","price":450000},
    {"id":"jai-court","name":"Courtyard Stay · Jaipur","price":280000}
  ],
  "flights": [
    {"id":"del-blr","name":"Delhi → Bengaluru · 08:10–11:00 IST","price":520000},
    {"id":"bom-goi","name":"Mumbai → Goa · 10:30–11:45 IST","price":360000},
    {"id":"blr-del","name":"Bengaluru → Delhi · 17:20–20:10 IST","price":550000}
  ]
}
;
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money = p => '₹'+(p/100).toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
const input = (name,value) => '<input type="hidden" name="'+name+'" value="'+esc(value)+'">';
const button = (action,title,fields='') => '<form method="post" action="'+action+'">'+fields+'<button>'+title+'</button></form>';
const paymentMethods = new Map([['upi', 'UPI'], ['card', 'Card']]);
const paymentFields = '<p>Demo payment. No money will be charged.</p><label>Payment method<select name="payment_method" required><option value="">Choose a payment method</option>'+
  [...paymentMethods].map(([value,label])=>'<option value="'+value+'">'+label+'</option>').join('')+
  '</select></label>';
const paymentReceipt = method => paymentMethods.has(method)
  ? '<p>Demo payment successful · '+paymentMethods.get(method)+'</p>'
  : '';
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
 'CREATE TABLE IF NOT EXISTS bookings(ref TEXT PRIMARY KEY, customer TEXT NOT NULL, kind TEXT NOT NULL, name TEXT NOT NULL, start TEXT NOT NULL, finish TEXT NOT NULL, qty INTEGER NOT NULL, total INTEGER NOT NULL)',
 'CREATE TABLE IF NOT EXISTS booking_payments(ref TEXT PRIMARY KEY, method TEXT NOT NULL)',
 'CREATE TABLE IF NOT EXISTS recovery_keys(email TEXT PRIMARY KEY,digest TEXT NOT NULL)',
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
 const page=(body,status=200)=>reply(new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SmartShop</title><style>'+css+'</style><header><nav><a class="brand" href="/">SmartShop<span>●</span></a><a href="/">Shop</a><a href="/hotels">Hotels</a><a href="/flights">Flights</a><a href="/cart">Cart ('+count+')</a>'+(session.email?'<a href="/orders">Orders</a><a href="/bookings">My bookings</a><a href="/recovery">Recovery code</a>'+button('/logout','Logout'):'<a href="/login">Login</a><a href="/register">Register</a>')+'</nav></header><main class="container">'+body+'</main><footer>SmartShop · Demo store</footer></html>',{status,headers:{'content-type':'text/html; charset=utf-8'}}));
 if(path==='/bookings'){
   if(!session.email)return reply(redirect('/login'));
   const {results}=await db.prepare('SELECT bookings.*, booking_payments.method FROM bookings LEFT JOIN booking_payments USING(ref) WHERE customer=? ORDER BY bookings.rowid DESC').bind(session.email).all();
   return page('<h1>My bookings</h1>'+ (results.map(b=>`<article class="panel"><h2>${esc(b.name)}</h2><p>Booking ${esc(b.ref)} · Confirmed (demo)</p><p>${esc(b.start)}${b.finish?' to '+esc(b.finish):''} · ${b.qty} ${b.kind==='hotels'?'room(s)':'passenger(s)'}</p><strong>${money(b.total)}</strong>${paymentReceipt(b.method)}</article>`).join('')||'<p>You have no travel bookings yet.</p>'));
 }
 if(path==='/hotels'||path==='/flights'){
   const post=req.method==='POST';
   if(post && req.headers.get('Origin')!==url.origin)return page('Invalid request origin.',403);
   const values=post?await req.formData():url.searchParams;
   const value=k=>String(values.get(k)??'');
   const kind=path.slice(1), hotel=kind==='hotels', offers=travelOffers[kind];
   const today=new Date(Date.now()+330*60000).toISOString().slice(0,10);
   const offer=offers.find(p=>p.id===value('offer'));
   const start=value('start'),finish=hotel?value('finish'):'',qty=Number(value('qty'));
   const validDate=s=>/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s))&&new Date(s).toISOString().slice(0,10)===s;
   const nights=hotel?(Date.parse(finish)-Date.parse(start))/86400000:1;
   const valid=offer&&validDate(start)&&start>=today&&(!hotel||validDate(finish))&&nights>=1&&nights<=30&&Number.isInteger(qty)&&qty>=1&&qty<=9;
   const unit=hotel?'room(s)':'passenger(s)';
   const total=valid?offer.price*nights*qty:0;
   let error='';
   let ref=crypto.randomUUID();
   if(post&&valid){
     if(!session.email)return reply(redirect('/login'));
     ref=value('ref');
     if(!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(ref))return page('Invalid booking reference.',400);
     const method=value('payment_method');
     if(hotel&&!paymentMethods.has(method)){
       error='Choose UPI or Card to complete your demo payment.';
     }else{
       const statements=[db.prepare('INSERT INTO bookings VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(ref) DO NOTHING')
         .bind(ref,session.email,kind,offer.name,start,finish,qty,total)];
       if(hotel)statements.push(db.prepare('INSERT INTO booking_payments SELECT ?,? WHERE changes()=1').bind(ref,method));
       const [booking]=await db.batch(statements);
       if(!booking.meta.changes&&!await db.prepare('SELECT 1 FROM bookings WHERE ref=? AND customer=? AND kind=?').bind(ref,session.email,kind).first()){
         return page('Invalid booking reference.',400);
       }
       return reply(redirect('/bookings'));
     }
   }
   if((post||url.search.length>1)&&!valid){
     error='Select a listed option, a current or future date, and 1–9 rooms or passengers. Hotel stays must be 1–30 nights.';
   }
   const select=offers.map(p=>`<option value="${p.id}" ${offer===p?'selected':''}>${esc(p.name)} · ${money(p.price)} / ${hotel?'room-night':'passenger'}</option>`).join('');
   const dateField=(label,key)=>`<label>${label}<input type="date" name="${key}" min="${today}" value="${esc(value(key))}" required></label>`;
   const form=`<form class="panel narrow" method="get"><label>${hotel?'Hotel':'Flight'}<select name="offer">${select}</select></label>${dateField(hotel?'Check-in':'Departure date','start')}${hotel?dateField('Check-out','finish'):''}<label>${hotel?'Rooms':'Passengers'}<input type="number" name="qty" min="1" max="9" value="${esc(value('qty')||'1')}" required></label><button>Review price</button></form>`;
   let review='';
   if(valid){
     const fields=['offer','start','finish','qty'].map(k=>input(k,value(k))).join('')+input('ref',ref);
     review=`<section class="panel narrow"><h2>Review booking</h2><p>${esc(offer.name)} · ${start}${hotel?' to '+finish:''}</p><p>${qty} ${unit}${hotel?' × '+nights+' night(s)':''}</p><h3>Total ${money(total)}</h3>${session.email?button(path,hotel?'Pay '+money(total)+' and confirm booking':'Confirm demo booking',fields+(hotel?paymentFields:'')):'<a href="/login">Log in to book</a>'}</section>`;
   }
   return page(`<h1>${hotel?'Hotel stays':'One-way flights'}</h1><p>Explore sample ${hotel?'stays':'routes'} and review the full price before booking. All reservations are simulated.</p>`+form+(error?'<p role="alert">'+error+'</p>':'')+review,error?400:200);
 }
 const digestCode=async code=>hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(code)));
 const freshCode=()=>hex(crypto.getRandomValues(new Uint8Array(16)));
 const showCode=code=>page('<section class="panel narrow"><h1>Save your recovery code</h1><p>Store this code in your password manager. Use it with your email if you forget your password. Each new code replaces the previous one.</p><p><code style="overflow-wrap:anywhere">'+code+'</code></p><a class="button" href="'+(session.email?'/':'/login')+'">Continue</a></section>');
 let notice='', checkoutAddress='';
 if(req.method==='POST'){
   if(req.headers.get('Origin')!==url.origin)return page('Invalid request origin.',403);
   const f=await req.formData(), val=k=>String(f.get(k)||'').trim();
   if(path==='/forgot-password'){
     const email=val('email').toLowerCase(),digest=await digestCode(val('code').toLowerCase());
     const password=String(f.get('password')||'');
     if(password.length<8||password.length>256)notice='Choose a new password of 8–256 characters.';
     else if(await db.prepare('SELECT email FROM recovery_keys WHERE email=? AND digest=?').bind(email,digest).first()){
       const salt=crypto.randomUUID(),hash=await passwordHash(password,salt),code=freshCode();
       const condition='EXISTS(SELECT 1 FROM recovery_keys WHERE email=? AND digest=?)';
       const result=await db.batch([
         db.prepare('UPDATE accounts SET salt=?,hash=? WHERE email=? AND '+condition).bind(salt,hash,email,email,digest),
         db.prepare('DELETE FROM visits WHERE email=? AND '+condition).bind(email,email,digest),
         db.prepare('UPDATE recovery_keys SET digest=? WHERE email=? AND digest=?').bind(await digestCode(code),email,digest)]);
       if(result[0].meta.changes)return showCode(code);
     }
     if(!notice)notice='Check the email and recovery code and try again.';
   }
   if(path==='/recovery'){
     if(!session.email)return reply(redirect('/login'));
     const user=await db.prepare('SELECT * FROM accounts WHERE email=?').bind(session.email).first();
     if(user && await passwordHash(String(f.get('password')||''),user.salt)===user.hash){
       const code=freshCode();
       const result=await db.prepare('INSERT OR REPLACE INTO recovery_keys SELECT email,? FROM accounts WHERE email=? AND hash=?').bind(await digestCode(code),session.email,user.hash).run();
       if(result.meta.changes)return showCode(code);
     }
     notice='Check your current password and try again.';
   }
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
       const code=freshCode();
       try {
         await db.batch([db.prepare('INSERT INTO accounts VALUES(?,?,?)').bind(email,salt,hash),
           db.prepare('INSERT INTO recovery_keys VALUES(?,?)').bind(email,await digestCode(code))]);
         return showCode(code);
       } catch(error) {
         if(!await db.prepare('SELECT email FROM accounts WHERE email=?').bind(email).first())throw error;
       }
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
     const address=val('address'), method=val('payment_method');
     checkoutAddress=address;
     if(!address||address.length>1000)notice='Enter a delivery address of up to 1000 characters.';
     else if(!paymentMethods.has(method))notice='Choose UPI or Card to complete your demo payment.';
     else{
       const snapshot=JSON.stringify(rows.map(({pid,qty})=>[pid,qty]));
       const [purchase]=await db.batch([
         db.prepare(`INSERT INTO purchases(email,address,items) SELECT ?,?,?
           WHERE ?=(SELECT json_group_array(json_array(pid,qty)) FROM
             (SELECT pid,qty FROM basket WHERE id=? ORDER BY pid))`)
           .bind(session.email,address,JSON.stringify({items,method}),snapshot,sid),
         db.prepare('DELETE FROM basket WHERE id=? AND changes()=1').bind(sid),
       ]);
       if(purchase.meta.changes)return reply(redirect('/orders'));
       return page('<p role="alert">Your cart changed. <a href="/checkout">Review your updated cart</a> before paying.</p>',409);
     }
   }
 }
 const add=p=>button('/cart/add','Add to cart',input('pid',p.id));
 if(path==='/'){
   const q=url.searchParams.get('q')||'',cat=url.searchParams.get('category')||'';
   if(cat==='travel:hotels'||cat==='travel:flights')return reply(redirect('/'+cat.slice(7)));
   const filtered=products.filter(p=>(!cat||p.category===cat)&&(p.name+' '+p.description).toLowerCase().includes(q.toLowerCase()));
   return page('<section class="hero"><h1>Find your everyday favourites.</h1><p>Electronics, fashion, groceries, books and more.</p></section><form class="search"><input aria-label="Search products" placeholder="Search products" name="q" value="'+esc(q)+'"><select aria-label="Category" name="category"><option value="">All categories</option><option value="travel:hotels">Travel · Hotel booking</option><option value="travel:flights">Travel · Flight booking</option>'+products.map(p=>'<option '+(cat===p.category?'selected':'')+'>'+esc(p.category)+'</option>').join('')+'</select><button>Search</button></form><section class="travel-links" aria-labelledby="travel-title"> <h2 id="travel-title">Travel services</h2> <div class="travel-actions"> <a href="/hotels">Hotel booking</a> <a href="/flights">Flight booking</a> </div> </section><h2>Explore products</h2><div class="products">'+(filtered.map(p=>'<article><a href="/product/'+p.id+'" class="art">'+p.image+'</a><small>'+p.category+'</small><h3><a href="/product/'+p.id+'">'+p.name+'</a></h3><p class="price">'+money(p.price)+'</p>'+add(p)+'</article>').join('')||'No products found.')+'</div>');
 }
 if(path.startsWith('/product/')){
   const p=products.find(p=>path==='/product/'+p.id);
   if(p)return page('<article class="panel"><div class="art">'+p.image+'</div><h1>'+p.name+'</h1><p>'+p.description+'</p><p class="price">'+money(p.price)+'</p>'+add(p)+'</article>');
 }
 if(path==='/forgot-password'||path==='/recovery'){
   const reset=path==='/forgot-password';
   if(!reset&&!session.email)return reply(redirect('/login'));
   const title=reset?'Reset password':'Get a recovery code';
   const fields=reset?'<label>Email<input name="email" type="email" autocomplete="username" required></label><label>Recovery code<input name="code" autocomplete="off" spellcheck="false" required></label><label>New password<input name="password" type="password" autocomplete="new-password" minlength="8" maxlength="256" required></label>':'<label>Current password<input type="password" name="password" autocomplete="current-password" required></label>';
   return page('<section class="panel narrow"><h1>'+title+'</h1><p>'+(reset?'Enter the recovery code you saved and choose a new password.':'Confirm your current password to generate a new code.')+'</p>'+notice+button(path,reset?title:'Generate recovery code',fields)+'<p><a href="/login">Back to login</a></p></section>');
 }
 if(path==='/login'||path==='/register'){
   const title=path==='/login'?'Login':'Register';
   return page('<section class="panel narrow"><h1>'+title+'</h1>'+(notice|| (url.searchParams.has('registered')?'Account created. Please log in.':''))+button(path,title,'<label>Email<input name="email" type="email" required></label><label>Password<input name="password" type="password" minlength="8" maxlength="256" required></label>')+(path==='/login'?'<p><a href="/forgot-password">Forgot password?</a></p><p>New to SmartShop? <a href="/register">Create account</a></p>':'<p><a href="/login">Back to login</a></p>')+'</section>');
 }
 if(path==='/cart')return page('<h1>Shopping cart</h1>'+(items.map(i=>'<article class="panel"><h3>'+i.name+'</h3><p>'+money(i.price)+' each · '+money(i.price*i.qty)+'</p>'+button('/cart/update','Update',input('pid',i.id)+'<input type="number" aria-label="Quantity" min="0" max="99" name="quantity" value="'+i.qty+'">')+button('/cart/update','Remove',input('pid',i.id)+input('quantity',0))+'</article>').join('')||'Your cart is empty.')+(count?'<h2>Total '+money(total)+'</h2><a class="button" href="/checkout">Checkout</a>':''));
 if(['/orders','/checkout'].includes(path)&&!session.email)return reply(redirect('/login'));
 if(path==='/checkout'){
   if(!count)return reply(redirect('/cart'));
   return page('<section class="panel narrow"><h1>Checkout</h1>'+
     (notice?'<p role="alert">'+notice+'</p>':'')+items.map(i=>'<p>'+i.name+' × '+i.qty+'</p>').join('')+
     '<h2>'+money(total)+'</h2>'+button(path,'Pay '+money(total)+' and place order',
     '<label>Delivery address<textarea name="address" required maxlength="1000">'+esc(checkoutAddress)+'</textarea></label>'+paymentFields)+
     '</section>',req.method==='POST'?400:200);
 }
 if(path==='/orders'){
   const orders=(await db.prepare('SELECT * FROM purchases WHERE email=? ORDER BY id DESC').bind(session.email).all()).results;
   return page('<h1>My orders</h1>'+(orders.map(o=>{const purchase=JSON.parse(o.items);const lines=Array.isArray(purchase)?purchase:purchase.items;return '<article class="panel"><h2>Order #'+o.id+'</h2><p>'+o.created+' UTC · '+money(lines.reduce((n,i)=>n+i.price*i.qty,0))+'</p>'+lines.map(i=>'<p>'+i.name+' × '+i.qty+'</p>').join('')+paymentReceipt(purchase.method)+'<p>Delivery: '+esc(o.address)+'</p></article>';}).join('')||'No orders yet.'));
 }
 return page('Page not found.',404);
}
export default {fetch:handle};
