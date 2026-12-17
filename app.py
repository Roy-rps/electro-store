import os
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)
from pymongo import MongoClient, TEXT

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-in-production")

client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.environ.get("DB_NAME", "electro_store")]
products = db.products
orders = db.orders

# Text index powers the search box
products.create_index([("name", TEXT), ("brand", TEXT), ("description", TEXT)])
products.create_index("category")


@app.template_filter("inr")
def inr(value):
    return f"₹{value:,}"


def get_product(pid):
    try:
        return products.find_one({"_id": ObjectId(pid)})
    except (InvalidId, TypeError):
        return None


def cart_items():
    items, total = [], 0
    for pid, qty in session.get("cart", {}).items():
        p = get_product(pid)
        if not p:
            continue
        sub = p["price"] * qty
        items.append({"p": p, "qty": qty, "sub": sub})
        total += sub
    return items, total


@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "")

    query = {}
    if q:
        query["$text"] = {"$search": q}
    if category:
        query["category"] = category

    cursor = products.find(query)
    sort_map = {
        "low": ("price", 1),
        "high": ("price", -1),
        "rating": ("rating", -1),
    }
    if sort in sort_map:
        cursor = cursor.sort(*sort_map[sort])

    return render_template(
        "index.html",
        products=list(cursor),
        categories=sorted(products.distinct("category")),
        q=q, category=category, sort=sort,
    )


@app.route("/product/<pid>")
def product(pid):
    p = get_product(pid)
    if not p:
        abort(404)
    related = list(products.find(
        {"category": p["category"], "_id": {"$ne": p["_id"]}}).limit(3))
    return render_template("product.html", p=p, related=related)


@app.route("/cart")
def cart():
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)


@app.post("/cart/add/<pid>")
def cart_add(pid):
    p = get_product(pid)
    if not p:
        abort(404)
    qty = max(1, int(request.form.get("qty", 1)))
    cart = session.get("cart", {})
    new_qty = min(cart.get(pid, 0) + qty, p["stock"])
    if p["stock"] == 0:
        flash(f"{p['name']} is out of stock.")
        return redirect(url_for("product", pid=pid))
    cart[pid] = new_qty
    session["cart"] = cart
    flash(f"Added {p['name']} to your cart.")
    return redirect(request.referrer or url_for("cart"))


@app.post("/cart/update/<pid>")
def cart_update(pid):
    p = get_product(pid)
    cart = session.get("cart", {})
    qty = int(request.form.get("qty", 0))
    if qty <= 0 or not p:
        cart.pop(pid, None)
    else:
        cart[pid] = min(qty, p["stock"])
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = cart_items()
    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("index"))

    if request.method == "POST":
        customer = {k: request.form.get(k, "").strip()
                    for k in ("name", "phone", "address")}
        if not all(customer.values()):
            flash("Fill in your name, phone number and address.")
            return render_template("checkout.html", items=items, total=total,
                                   customer=customer)

        # Reserve stock atomically, product by product
        reserved = []
        for it in items:
            res = products.update_one(
                {"_id": it["p"]["_id"], "stock": {"$gte": it["qty"]}},
                {"$inc": {"stock": -it["qty"]}},
            )
            if res.modified_count == 0:
                for pid, qty in reserved:  # roll back what we reserved
                    products.update_one({"_id": pid}, {"$inc": {"stock": qty}})
                flash(f"Sorry, {it['p']['name']} no longer has enough stock.")
                return redirect(url_for("cart"))
            reserved.append((it["p"]["_id"], it["qty"]))

        order = {
            "customer": customer,
            # Items are embedded as a snapshot, so later price changes
            # don't rewrite order history.
            "items": [{"product_id": it["p"]["_id"], "name": it["p"]["name"],
                       "price": it["p"]["price"], "qty": it["qty"]}
                      for it in items],
            "total": total,
            "status": "placed",
            "created_at": datetime.now(timezone.utc),
        }
        oid = orders.insert_one(order).inserted_id
        session.pop("cart", None)
        return redirect(url_for("order_done", oid=str(oid)))

    return render_template("checkout.html", items=items, total=total,
                           customer={})


@app.route("/order/<oid>")
def order_done(oid):
    try:
        order = orders.find_one({"_id": ObjectId(oid)})
    except InvalidId:
        order = None
    if not order:
        abort(404)
    return render_template("order.html", order=order)


if __name__ == "__main__":
    app.run(debug=True)
