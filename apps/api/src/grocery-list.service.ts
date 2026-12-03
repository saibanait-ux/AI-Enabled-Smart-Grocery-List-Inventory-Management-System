import { Injectable } from "@nestjs/common";

@Injectable()
export class GroceryListService {
  private lists: any[] = [];

  getLists() {
    return this.lists;
  }

  createList(title: string, items: string[]) {
    const list = {
      id: Date.now(),
      title,
      items,
      createdAt: new Date().toISOString()
    };

    this.lists.push(list);
    return list;
  }

  addItem(listId: number, item: string) {
    const list = this.lists.find(l => l.id === listId);

    if (!list) return null;

    list.items.push(item);
    return list;
  }
}
