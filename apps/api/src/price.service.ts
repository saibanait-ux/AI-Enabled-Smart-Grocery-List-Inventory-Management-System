import { Injectable } from "@nestjs/common";

@Injectable()
export class PriceService {
  private prices: any[] = [];

  addPrice(item: string, store: string, price: number) {
    const record = {
      id: Date.now(),
      item,
      store,
      price,
      date: new Date().toISOString()
    };

    this.prices.push(record);
    return record;
  }

  getPrices() {
    return this.prices;
  }

  comparePrices(item: string) {
    return this.prices
      .filter(p => p.item.toLowerCase() === item.toLowerCase())
      .sort((a, b) => a.price - b.price);
  }

  getCheapestStore(item: string) {
    const results = this.comparePrices(item);

    if (results.length === 0) {
      return null;
    }

    return results[0];
  }
}
