import { Injectable } from "@nestjs/common";

export interface GroceryItem {
  id: number;
  name: string;
  category: string;
  quantity: number;
  unit: string;
  minimum: number;
  expiry: string;
}

@Injectable()
export class GroceryService {
  private items: GroceryItem[] = [
    {
      id: 1,
      name: "Milk",
      category: "Dairy",
      quantity: 2,
      unit: "litre",
      minimum: 1,
      expiry: "2026-12-05"
    },
    {
      id: 2,
      name: "Rice",
      category: "Grains",
      quantity: 2,
      unit: "kg",
      minimum: 3,
      expiry: "2027-05-01"
    }
  ];

  getAll() {
    return this.items;
  }

  add(data: Omit<GroceryItem, "id">) {
    const item: GroceryItem = {
      id: Date.now(),
      ...data
    };

    this.items.push(item);
    return item;
  }

  updateQuantity(id: number, quantity: number) {
    const item = this.items.find(i => i.id === id);

    if (!item) {
      return null;
    }

    item.quantity = quantity;
    return item;
  }

  delete(id: number) {
    const oldLength = this.items.length;
    this.items = this.items.filter(i => i.id !== id);
    return this.items.length < oldLength;
  }
}
