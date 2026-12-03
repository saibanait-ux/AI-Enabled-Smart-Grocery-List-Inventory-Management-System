
import { Controller, Get } from "@nestjs/common";
import { JobsService } from "./jobs.service";
import { NotificationsService } from "./notifications.service";

@Controller("jobs")
export class JobsController {
  constructor(
    private readonly jobs: JobsService,
    private readonly notifications: NotificationsService
  ) {}

  @Get("run")
  runMonitoring() {
    return this.jobs.runMonitoring();
  }

  @Get("notifications")
  getNotifications() {
    return this.notifications.getAll();
  }
}
