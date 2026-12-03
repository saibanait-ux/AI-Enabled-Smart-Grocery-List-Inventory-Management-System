"use client";

import { useState } from "react";

const initialItems = [
  { id: 1, name: "Milk", category: "Dairy", quantity: 2, minimum: 1, unit: "litre" },
  { id: 2, name: "Rice", category: "Grains", quantity: 2, minimum: 3, unit: "kg" },
  { id: 3, name: "Bread", category: "Bakery", quantity: 1, minimum: 1, unit: "packet" },
  { id: 4, name: "Tomatoes", category: "Vegetables", quantity: 1, minimum: 2, unit: "kg" }
];

export default function Home() {
  const [items, setItems] = useState(initialItems);
  const [name, setName] = useState("");
  const [quantity, setQuantity] = useState("1");
  const [active, setActive] = useState("Dashboard");

  const lowStock = items.filter(
    item => item.quantity <= item.minimum
  );

  function addItem() {
    if (!name.trim()) return;

    setItems([
      ...items,
      {
        id: Date.now(),
        name: name.trim(),
        category: "Other",
        quantity: Number(quantity),
        minimum: 1,
        unit: "pcs"
      }
    ]);

    setName("");
    setQuantity("1");
  }

  function consume(id: number) {
    setItems(items.map(item =>
      item.id === id
        ? { ...item, quantity: Math.max(0, item.quantity - 1) }
        : item
    ));
  }

  return (
    <main className="app">
      <aside className="sidebar">
        <h2>🛒 Smart Grocery</h2>
        {["Dashboard", "Inventory", "Shopping List", "Reports"].map(page => (
          <button
            key={page}
            className={active === page ? "selected" : ""}
            onClick={() => setActive(page)}
          >
            {page}
          </button>
        ))}
        <p className="side-note">Smart inventory management</p>
      </aside>

      <section className="content">
        <header>
          <div>
            <p className="eyebrow">GROCERY MANAGEMENT PLATFORM</p>
            <h1>{active}</h1>
            <p>Monitor groceries, stock levels and shopping needs.</p>
          </div>
          <span className="status">● System Demo</span>
        </header>

        <div className="stats">
          <div className="stat">
            <span>Total Items</span>
            <strong>{items.length}</strong>
          </div>
          <div className="stat">
            <span>Low Stock</span>
            <strong>{lowStock.length}</strong>
          </div>
          <div className="stat">
            <span>Shopping Needed</span>
            <strong>{lowStock.length}</strong>
          </div>
        </div>

        {active === "Dashboard" && (
          <section className="panel">
            <h2>Inventory Overview</h2>
            <p>Your current grocery stock at a glance.</p>
            <div className="item-grid">
              {items.map(item => (
                <article className="item-card" key={item.id}>
                  <div>
                    <span className="category">{item.category}</span>
                    <h3>{item.name}</h3>
                  </div>
                  <strong>{item.quantity} {item.unit}</strong>
                  <span className={item.quantity <= item.minimum ? "low" : "good"}>
                    {item.quantity <= item.minimum ? "Restock needed" : "Stock available"}
                  </span>
                </article>
              ))}
            </div>
          </section>
        )}

        {active === "Inventory" && (
          <section className="panel">
            <h2>Add Grocery Item</h2>
            <div className="form">
              <input
                placeholder="Grocery name"
                value={name}
                onChange={event => setName(event.target.value)}
              />
              <input
                type="number"
                min="0"
                value={quantity}
                onChange={event => setQuantity(event.target.value)}
              />
              <button onClick={addItem}>Add Item</button>
            </div>
            <div className="table">
              {items.map(item => (
                <div className="table-row" key={item.id}>
                  <span>{item.name}</span>
                  <span>{item.quantity} {item.unit}</span>
                  <button onClick={() => consume(item.id)}>Use 1</button>
                </div>
              ))}
            </div>
          </section>
        )}

        {active === "Shopping List" && (
          <section className="panel">
            <h2>Smart Restock Suggestions</h2>
            {lowStock.length === 0 ? (
              <p>All grocery items have sufficient stock.</p>
            ) : lowStock.map(item => (
              <div className="table-row" key={item.id}>
                <span>{item.name}</span>
                <span>Current: {item.quantity} {item.unit}</span>
                <strong>Restock</strong>
              </div>
            ))}
          </section>
        )}

        {active === "Reports" && (
          <section className="panel">
            <h2>Inventory Summary</h2>
            <p>Total inventory records: {items.length}</p>
            <p>Items requiring restocking: {lowStock.length}</p>
            <p>Items with sufficient stock: {items.length - lowStock.length}</p>
          </section>
        )}

        <footer>AI-Enabled Smart Grocery List & Inventory Management System</footer>
      </section>
    </main>
  );
                }
