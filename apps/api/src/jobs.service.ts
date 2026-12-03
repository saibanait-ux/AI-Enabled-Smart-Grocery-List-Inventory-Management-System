import { Injectable } from "@nestjs/common";
import { GroceryService } from "./grocery.service";
import { NotificationsService } from "./notifications.service";

@Injectable()
export class JobsService {
  constructor(
    private readonly grocery: GroceryService,
    private readonly notifications: NotificationsService
  ) {}

  runMonitoring() {
    const items = this.grocery.getAll();
    const today = new Date();

    for (const item of items) {
      const expiry = new Date(item.expiry);
      const daysLeft = Math.ceil(
        (expiry.getTime() - today.getTime()) / 86400000
      );

      if (daysLeft < 0) {
        this.notifications.send(
          `${item.name} has expired.`,
          "EXPIRY"
        );
      } else if (daysLeft <= 3) {
        this.notifications.send(
          `${item.name} is expiring soon.`,
          "EXPIRY"
        );
      }

      if (item.quantity <= item.minimum) {
        this.notifications.send(
          `${item.name} needs restocking.`,
          "LOW_STOCK"
        );
      }
    }

    return {
      message: "Grocery monitoring completed",
      checkedItems: items.length
    };
  }
}
