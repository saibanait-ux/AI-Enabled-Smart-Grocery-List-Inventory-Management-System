import { NestFactory } from "@nestjs/core";
import { AppModule } from "../app.module";
import { GroceryService } from "../grocery.service";

async function runDailyJobs() {
  const app = await NestFactory.createApplicationContext(AppModule);
  const groceryService = app.get(GroceryService);

  const items = groceryService.getAll();

  const today = new Date();
  const alerts: string[] = [];
  const restock: string[] = [];

  for (const item of items) {
    const expiry = new Date(item.expiry);
    const daysLeft = Math.ceil(
      (expiry.getTime() - today.getTime()) / 86400000
    );

    if (daysLeft < 0) {
      alerts.push(`${item.name}: Expired`);
    } else if (daysLeft <= 3) {
      alerts.push(`${item.name}: Expiring in ${daysLeft} day(s)`);
    }

    if (item.quantity <= item.minimum) {
      restock.push(item.name);
    }
  }

  console.log("===== DAILY GROCERY REPORT =====");
  console.log("Date:", today.toDateString());

  console.log("\nEXPIRY ALERTS");
  console.log(alerts.length ? alerts : "No expiry alerts");

  console.log("\nRESTOCK RECOMMENDATIONS");
  console.log(restock.length ? restock : "No restocking needed");

  console.log("\nDaily monitoring completed.");

  await app.close();
}

runDailyJobs().catch(error => {
  console.error("Daily job failed:", error);
  process.exitCode = 1;
});
