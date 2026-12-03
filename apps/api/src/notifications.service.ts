import { Injectable } from "@nestjs/common";

@Injectable()
export class NotificationsService {
  private notifications: {
    id: number;
    message: string;
    type: string;
    createdAt: string;
  }[] = [];

  send(message: string, type: string) {
    const notification = {
      id: Date.now(),
      message,
      type,
      createdAt: new Date().toISOString()
    };

    this.notifications.push(notification);
    console.log("GROCERY ALERT:", message);

    return notification;
  }

  getAll() {
    return this.notifications;
  }

  clear() {
    this.notifications = [];
    return { message: "Notifications cleared" };
  }
}
