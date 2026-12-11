 
from flask import Flask, render_template_string, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# FOOD MENU
menu = {
    "Idly": 30,
    "Dosa": 40,
    "Poori": 45,
    "Meals": 80,
    "Veg Fried Rice": 70,
    "Chicken Biryani": 120,
    "Tea": 15,
    "Coffee": 20,
    "Cool Drink": 25
}

def database():
    con = sqlite3.connect("canteen.db")
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT,
            phone TEXT,
            items TEXT,
            subtotal REAL,
            gst REAL,
            total REAL,
            date TEXT
        )
    """)

    return con

database().close()


# MAIN WEBPAGE
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Canteen Order and Billing System</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* {box-sizing:border-box}
body {
    margin:0;
    font-family:Arial,sans-serif;
    background:#f4f6fb;
    color:#263238;
}
header {
    background:#172554;
    color:white;
    padding:25px 15px;
    text-align:center;
}
header h1 {color:#ff784e;margin:5px}
nav {
    background:#fff;
    padding:15px;
    text-align:center;
    box-shadow:0 2px 8px #ddd;
    position:sticky;
    top:0;
    z-index:5;
}
nav a {
    text-decoration:none;
    color:#172554;
    font-weight:bold;
    margin:0 15px;
}
.hero {
    background:linear-gradient(120deg,#fff0e7,#fff);
    margin:25px auto;
    padding:35px 15px;
    text-align:center;
    border-radius:15px;
    max-width:1100px;
}
.hero h2 {color:#ea633e;font-size:30px}
.container {
    max-width:1100px;
    margin:25px auto;
    padding:20px;
}
.section-title {
    color:#172554;
    text-align:center;
    margin-bottom:25px;
}
.menu {
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(200px,1fr));
    gap:20px;
}
.card {
    background:white;
    padding:22px;
    text-align:center;
    border-radius:14px;
    box-shadow:0 3px 12px #ddd;
    transition:.2s;
}
.card:hover {transform:translateY(-4px)}
.food-icon {font-size:42px}
.card h3 {margin:10px}
.price {color:#e85d32;font-weight:bold;font-size:20px}
button {
    border:none;
    padding:11px 20px;
    background:#f36b45;
    color:white;
    border-radius:7px;
    cursor:pointer;
    font-size:15px;
    margin:5px;
}
button:hover {background:#d94c2c}
.cart,.customer,.receipt {
    background:white;
    padding:25px;
    margin-top:25px;
    border-radius:14px;
    box-shadow:0 3px 12px #ddd;
}
input {
    width:100%;
    padding:12px;
    margin:8px 0 15px;
    border:1px solid #ccc;
    border-radius:7px;
}
table {
    width:100%;
    border-collapse:collapse;
    margin-top:15px;
}
th,td {
    border:1px solid #ddd;
    padding:12px;
    text-align:center;
}
th {background:#172554;color:white}
.bill-line {
    display:flex;
    justify-content:space-between;
    padding:9px;
    border-bottom:1px solid #eee;
}
.grand {
    color:#13823c;
    font-size:24px;
    font-weight:bold;
}
.actions {text-align:center;margin:20px}
.hidden {display:none}
footer {
    background:#172554;
    color:white;
    text-align:center;
    padding:20px;
    margin-top:40px;
}
@media(max-width:600px) {
    nav a {margin:5px;font-size:13px}
    .container {padding:12px}
    table {font-size:12px}
    th,td {padding:7px}
}
@media print {
    body * {visibility:hidden}
    #receipt,#receipt * {visibility:visible}
    #receipt {
        display:block!important;
        position:absolute;
        left:0;top:0;
        width:100%;
        box-shadow:none;
    }
    .no-print {display:none!important}
}
</style>
</head>

<body>

<header>
    <h1>🍽️ CANTEEN ORDER SYSTEM</h1>
    <p>Fresh Food | Best Quality | Affordable Prices</p>
</header>

<nav>
    <a href="#home">Home</a>
    <a href="#menu">Food Menu</a>
    <a href="#billing">My Bill</a>
    <a href="/admin">Admin Dashboard</a>
</nav>

<section class="hero" id="home">
    <h2>Welcome to Our Canteen</h2>
    <p>Order your favourite food online easily.</p>
    <p>Fast Service • Easy Billing • Digital Orders</p>
    <button onclick="document.getElementById('menu').scrollIntoView()">
        Order Now
    </button>
</section>

<div class="container" id="menu">
    <h2 class="section-title">🍔 Our Food Menu</h2>
    <div class="menu">
    {% for item,price in menu.items() %}
        <div class="card">
            <div class="food-icon">
                {{ icons[item] }}
            </div>
            <h3>{{ item }}</h3>
            <p class="price">₹{{ price }}</p>
            <button onclick="addItem('{{ item }}')">
                + Add to Cart
            </button>
        </div>
    {% endfor %}
    </div>
</div>

<div class="container" id="billing">

    <div class="customer">
        <h2>👤 Customer Details</h2>
        <input id="customer" placeholder="Enter Customer Name">
        <input id="phone" placeholder="Enter 10 Digit Phone Number"
               maxlength="10" inputmode="numeric">
    </div>

    <div class="cart">
        <h2>🛒 Your Shopping Cart</h2>

        <table>
            <thead>
                <tr>
                    <th>Food Item</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Subtotal</th>
                    <th>Remove</th>
                </tr>
            </thead>
            <tbody id="cartBody">
                <tr><td colspan="5">No items selected</td></tr>
            </tbody>
        </table>

        <h2>💰 Billing Summary</h2>
        <div class="bill-line">
            <span>Subtotal</span>
            <span id="subtotal">₹0.00</span>
        </div>
        <div class="bill-line">
            <span>GST (5%)</span>
            <span id="gst">₹0.00</span>
        </div>
        <div class="bill-line grand">
            <span>Grand Total</span>
            <span id="total">₹0.00</span>
        </div>

        <div class="actions">
            <button onclick="placeOrder()">Generate Bill & Place Order</button>
            <button onclick="clearCart()" style="background:#64748b">
                Clear Cart
            </button>
        </div>
    </div>

    <div id="receipt" class="receipt hidden">
        <h2 style="text-align:center;color:#172554">
            🧾 CANTEEN PAYMENT RECEIPT
        </h2>
        <p style="text-align:center">Thank you for ordering!</p>
        <div id="receiptDetails"></div>
        <div class="actions no-print">
            <button onclick="window.print()">🖨️ Print Bill</button>
            <button onclick="location.reload()">New Order</button>
        </div>
    </div>
</div>

<footer>
    <p>© 2026 Canteen Order and Billing System</p>
    <p>Developed using Python, Flask, HTML, CSS and JavaScript</p>
</footer>

<script>
const prices = {{ menu | tojson }};
const cart = {};

const icons = {
    "Idly":"🍚",
    "Dosa":"🥞",
    "Poori":"🫓",
    "Meals":"🍱",
    "Veg Fried Rice":"🍛",
    "Chicken Biryani":"🍗",
    "Tea":"☕",
    "Coffee":"🥤",
    "Cool Drink":"🧃"
};

function addItem(item) {
    cart[item] = (cart[item] || 0) + 1;
    updateCart();
}

function changeQty(item, amount) {
    cart[item] = (cart[item] || 0) + amount;
    if(cart[item] <= 0) delete cart[item];
    updateCart();
}

function removeItem(item) {
    delete cart[item];
    updateCart();
}

function clearCart() {
    Object.keys(cart).forEach(item => delete cart[item]);
    updateCart();
}

function updateCart() {
    const body = document.getElementById("cartBody");
    body.innerHTML = "";

    let subtotal = 0;
    let count = 0;

    for(const item in cart) {
        const qty = cart[item];
        const price = prices[item];
        const amount = qty * price;
        subtotal += amount;
        count++;

        body.innerHTML += `
        <tr>
            <td>${icons[item]} ${item}</td>
            <td>₹${price}</td>
            <td>
                <button onclick="changeQty('${item}',-1)">−</button>
                ${qty}
                <button onclick="changeQty('${item}',1)">+</button>
            </td>
            <td>₹${amount.toFixed(2)}</td>
            <td><button onclick="removeItem('${item}')">❌</button></td>
        </tr>`;
    }

    if(count === 0) {
        body.innerHTML =
        '<tr><td colspan="5">No items selected</td></tr>';
    }

    const gst = subtotal * 0.05;
    const total = subtotal + gst;

    document.getElementById("subtotal").innerText =
        "₹" + subtotal.toFixed(2);
    document.getElementById("gst").innerText =
        "₹" + gst.toFixed(2);
    document.getElementById("total").innerText =
        "₹" + total.toFixed(2);
}

async function placeOrder() {
    const customer = document.getElementById("customer").value.trim();
    const phone = document.getElementById("phone").value.trim();

    if(!customer) {
        alert("Please enter customer name");
        return;
    }

    if(!/^[0-9]{10}$/.test(phone)) {
        alert("Enter a valid 10 digit phone number");
        return;
    }

    if(Object.keys(cart).length === 0) {
        alert("Please select at least one food item");
        return;
    }

    const response = await fetch("/checkout", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            customer:customer,
            phone:phone,
            items:cart
        })
    });

    const result = await response.json();

    if(!response.ok) {
        alert(result.error || "Order failed");
        return;
    }

    let html = `
        <p><b>Bill Number:</b> #${result.id}</p>
        <p><b>Customer:</b> ${result.customer}</p>
        <p><b>Phone:</b> ${result.phone}</p>
        <p><b>Date:</b> ${result.date}</p>
        <p><b>Payment Status:</b> ${result.payment}</p>
        <table>
        <tr><th>Item</th><th>Qty</th><th>Amount</th></tr>`;

    result.items.forEach(item => {
        html += `<tr>
            <td>${item.name}</td>
            <td>${item.qty}</td>
            <td>₹${item.amount.toFixed(2)}</td>
        </tr>`;
    });

    html += `</table>
        <h3>Subtotal: ₹${result.subtotal.toFixed(2)}</h3>
        <h3>GST (5%): ₹${result.gst.toFixed(2)}</h3>
        <h2 style="color:green">Grand Total: ₹${result.total.toFixed(2)}</h2>`;

    document.getElementById("receiptDetails").innerHTML = html;
    document.getElementById("receipt").classList.remove("hidden");
    document.getElementById("receipt").scrollIntoView();

    clearCart();
}
</script>

</body>
</html>
"""

ICONS = {
    "Idly":"🍚",
    "Dosa":"🥞",
    "Poori":"🫓",
    "Meals":"🍱",
    "Veg Fried Rice":"🍛",
    "Chicken Biryani":"🍗",
    "Tea":"☕",
    "Coffee":"🥤",
    "Cool Drink":"🧃"
}

@app.route("/")
def home():
    return render_template_string(
        HTML, menu=menu, icons=ICONS
    )


# PLACE ORDER AND SAVE BILL
@app.route("/checkout", methods=["POST"])
def checkout():
    data = request.get_json(silent=True) or {}

    customer = str(data.get("customer", "")).strip()
    phone = str(data.get("phone", "")).strip()
    items = data.get("items", {})

    if not customer or len(customer) > 100:
        return jsonify(error="Invalid customer name"), 400

    if not phone.isdigit() or len(phone) != 10:
        return jsonify(error="Invalid phone number"), 400

    if not isinstance(items, dict) or not items:
        return jsonify(error="Select food items"), 400

    subtotal = 0
    order_items = []

    for name, qty in items.items():
        if name not in menu:
            return jsonify(error="Invalid food item"), 400

        if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1 or qty > 100:
            return jsonify(error="Invalid quantity"), 400

        amount = menu[name] * qty
        subtotal += amount

        order_items.append({
            "name": name,
            "qty": qty,
            "amount": amount
        })

    gst = round(subtotal * 0.05, 2)
    total = round(subtotal + gst, 2)
    date = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    con = database()
    cur = con.cursor()

    cur.execute("""
        INSERT INTO orders
        (customer, phone, items, subtotal, gst, total, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        customer, phone, str(order_items),
        subtotal, gst, total, date
    ))

    order_id = cur.lastrowid
    con.commit()
    con.close()

    return jsonify({
        "id": order_id,
        "customer": customer,
        "phone": phone,
        "date": date,
        "items": order_items,
        "subtotal": subtotal,
        "gst": gst,
        "total": total,
        "payment": "Pending"
    })


# ADMIN DASHBOARD

@app.route("/admin")
def admin():
    con = database()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM orders")
    count, revenue = cur.fetchone()

    today = datetime.now().strftime("%d-%m-%Y")
    cur.execute(
        "SELECT COALESCE(SUM(total),0) FROM orders WHERE date LIKE ?",
        (today + "%",)
    )
    today_sales = cur.fetchone()[0] or 0

    cur.execute("SELECT * FROM orders ORDER BY id DESC")
    orders = cur.fetchall()
    con.close()

    rows = ""
    for order in orders:
        subtotal = float(order[4] or 0)
        gst = float(order[5] or 0)
        total = float(order[6] or 0)

        rows += f"""
        <tr>
            <td>{order[0]}</td>
            <td>{order[1] or ''}</td>
            <td>{order[2] or ''}</td>
            <td>₹{subtotal:.2f}</td>
            <td>₹{gst:.2f}</td>
            <td><b>₹{total:.2f}</b></td>
            <td>{order[7] or ''}</td>
        </tr>
        """

    return f"""
    <html>
    <head>
    <title>Admin Dashboard</title>
    <style>
    body{{font-family:Arial;background:#f4f6fb;padding:25px}}
    h1{{color:#172554;text-align:center}}
    .stats{{display:flex;gap:20px;flex-wrap:wrap;justify-content:center}}
    .box{{background:white;padding:25px;border-radius:12px;
    min-width:200px;box-shadow:0 2px 10px #ddd;text-align:center}}
    .box h2{{color:#ed6945}}
    table{{width:100%;background:white;border-collapse:collapse;margin-top:25px}}
    td,th{{padding:12px;border:1px solid #ddd;text-align:center}}
    th{{background:#172554;color:white}}
    a{{display:inline-block;margin:20px;color:#e85d32}}
    </style>
    </head>
    <body>
    <h1>📊 Canteen Admin Dashboard</h1>
    <div class="stats">
      <div class="box"><h2>{count}</h2><p>Total Orders</p></div>
      <div class="box"><h2>₹{revenue:.2f}</h2><p>Total Revenue</p></div>
      <div class="box"><h2>₹{today_sales:.2f}</h2><p>Today's Sales</p></div>
    </div>
    <h2>Recent Orders</h2>
    <table>
    <tr><th>ID</th><th>Customer</th><th>Phone</th>
    <th>Subtotal</th><th>GST</th><th>Total</th><th>Date</th></tr>
    {rows if rows else '<tr><td colspan="7">No orders yet</td></tr>'}
    </table>
    <a href="/">← Back to Home</a>
    </body>
    </html>
    """
def fix_database():
    conn = sqlite3.connect("canteen.db")
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(orders)")
    columns = [row[1] for row in cur.fetchall()]

    if "date" not in columns:
        cur.execute("ALTER TABLE orders ADD COLUMN date TEXT")

    cur.execute("""
        UPDATE orders
        SET date = datetime('now')
        WHERE date IS NULL
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)