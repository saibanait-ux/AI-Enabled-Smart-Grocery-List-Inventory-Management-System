import { Injectable } from "@nestjs/common";

interface InventoryItem {
  id: number;
  name: string;
  quantity: number;
  minimum: number;
  unit: string;
  expiryDate: string;
}

@Injectable()
export class InventoryService {
  private inventory: InventoryItem[] = [
    {
      id: 1,
      name: "Milk",
      quantity: 2,
      minimum: 1,
      unit: "litre",
      expiryDate: "2026-12-05"
    },
    {
      id: 2,
      name: "Rice",
      quantity: 2,
      minimum: 3,
      unit: "kg",
      expiryDate: "2027-05-01"
    }
  ];

  getInventory() {
    return this.inventory;
  }

  getLowStock() {
    return this.inventory.filter(
      item => item.quantity <= item.minimum
    );
  }

  addItem(item: Omit<InventoryItem, "id">) {
    const newItem = {
      id: Date.now(),
      ...item
    };

    this.inventory.push(newItem);
    return newItem;
  }

  updateStock(id: number, quantity: number) {
    const item = this.inventory.find(i => i.id === id);

    if (!item) return null;

    item.quantity = quantity;
    return item;
  }
}
