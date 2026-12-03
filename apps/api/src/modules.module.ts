import { Module } from "@nestjs/common";
import { InventoryService } from "./inventory.service";
import { GroceryListService } from "./grocery-list.service";
import { PriceService } from "./price.service";

@Module({
  providers: [
    InventoryService,
    GroceryListService,
    PriceService
  ],
  exports: [
    InventoryService,
    GroceryListService,
    PriceService
  ]
})
export class ModulesModule {}
