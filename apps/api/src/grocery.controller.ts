import {
  Controller,
  Get,
  Post,
  Patch,
  Delete,
  Body,
  Param,
  ParseIntPipe
} from "@nestjs/common";

import { GroceryService, GroceryItem } from "./grocery.service";

@Controller("groceries")
export class GroceryController {
  constructor(private readonly service: GroceryService) {}

  @Get()
  getAll() {
    return this.service.getAll();
  }

  @Post()
  add(@Body() body: Omit<GroceryItem, "id">) {
    return this.service.add(body);
  }

  @Patch(":id/quantity")
  updateQuantity(
    @Param("id", ParseIntPipe) id: number,
    @Body("quantity") quantity: number
  ) {
    return this.service.updateQuantity(id, quantity);
  }

  @Delete(":id")
  delete(@Param("id", ParseIntPipe) id: number) {
    return {
      deleted: this.service.delete(id)
    };
  }
}
