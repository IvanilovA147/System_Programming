"""Завдання 3. Реалізуйте програму з використанням asyncio.Semaphore. Створіть 50 асинхронних задач, які виконуються від 0.1 до 1 секунди та  використайте семафор із обмеженням у 5(за бажанням можна змінити) одночасних задач.
Обовʼязково для кожної задачі виводьте повідомлення про початок і завершення виконання."""


import asyncio
import random

async def worker(i, sem):
    async with sem:
        print(f"Задача {i} почала виконання")
        delay = random.uniform(0.1, 1.0)
        await asyncio.sleep(delay)
        print(f"Задача {i} завершилася за {delay} секунд")

async def main():
    semaphore = asyncio.Semaphore(1)
    tasks = [worker(i, semaphore) for i in range(1, 51)]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
