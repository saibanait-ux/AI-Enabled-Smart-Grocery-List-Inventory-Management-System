import "reflect-metadata";
import { NestFactory } from "@nestjs/core";
import { AppModule } from "./app.module";

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  app.enableCors({
    origin: true,
    methods: ["GET", "POST", "PATCH", "DELETE"]
  });

  app.setGlobalPrefix("api");

  await app.listen(3000);

  console.log("Smart Grocery API running at http://localhost:3000/api");
}

bootstrap();
