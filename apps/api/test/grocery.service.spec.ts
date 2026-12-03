import { GroceryService } from "../src/grocery.service";

describe("GroceryService", () => {
  let service: GroceryService;

  beforeEach(() => {
    service = new GroceryService();
  });

  it("should return grocery items", () => {
    const items = service.getAll();

    expect(items.length).toBeGreaterThan(0);
  });

  it("should add a grocery item", () => {
    const item = service.add({
      name: "Apples",
      category: "Fruits",
      quantity: 5,
      unit: "kg",
      minimum: 2,
      expiry: "2026-12-20"
    });

    expect(item.name).toBe("Apples");
    expect(item.quantity).toBe(5);
  });

  it("should update grocery quantity", () => {
    const item = service.updateQuantity(1, 10);

    expect(item?.quantity).toBe(10);
  });

  it("should delete a grocery item", () => {
    expect(service.delete(1)).toBe(true);
  });
});
