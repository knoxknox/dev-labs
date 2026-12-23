import asyncio
import random
from dataclasses import dataclass


@dataclass
class Order:
    uid: int
    amount: float

class OrderProcessing:
    def __init__(self, num_workers=3, max_requests=2):
        self.total_revenue = 0
        self.processed_count = 0
        self.num_workers = num_workers

        # Lock: protects critical section for total_revenue
        self.balance_lock = asyncio.Lock()

        # Event: this flag signaling that system is ready to work
        self.system_ready = asyncio.Event()

        # Condition: notifies auditor when order processing finishes
        self.audit_condition = asyncio.Condition()

        # Semaphore: limits number of api requests to external service
        self.api_semaphore = asyncio.Semaphore(max_requests)

        # Barrier: synchronization point for all workers before completion
        self.shutdown_barrier = asyncio.Barrier(num_workers)

        # Queue: buffer for transferring orders between producer and consumers
        self.queue: asyncio.Queue[Order] = asyncio.Queue(maxsize=5)

    async def external_payment(self, order):
        async with self.api_semaphore:
            print(f"[API] Pay for order #{order.uid}")
            await asyncio.sleep(random.uniform(0.3, 0.6))

    async def producer(self, total_orders):
        print("[Producer] Init")
        await asyncio.sleep(0.5)

        print("[Producer] Ready, send signal to start")
        self.system_ready.set()

        for i in range(1, total_orders + 1):
            order = Order(uid=i, amount=round(random.uniform(10.0, 100.0), 2))
            await self.queue.put(order)
            print(f"[Producer] Order created #{order.uid} with sum ${order.amount}")
            await asyncio.sleep(random.uniform(0.1, 0.3))

        self.queue.shutdown()
        print("[Producer] All orders were generated")

    async def worker(self, worker_id):
        await self.system_ready.wait()
        print(f"[Worker-{worker_id}] Start")

        while True:
            try:
                order = await self.queue.get()
            except asyncio.QueueShutDown:
                print(f"[Worker-{worker_id}] Queue is closed")
                break

            await self.external_payment(order)

            async with self.balance_lock:
                self.total_revenue += order.amount
                print(f"[Worker-{worker_id}] Order #{order.uid} closed. Revenue: ${self.total_revenue:.2f}")

            async with self.audit_condition:
                self.processed_count += 1
                self.audit_condition.notify()

                self.queue.task_done()

        print(f"[Worker-{worker_id}] Waiting for other workers")
        await self.shutdown_barrier.wait()
        print(f"[Worker-{worker_id}] All workers synchronized, exit")

    async def auditor(self, target_orders):
        await self.system_ready.wait()
        print("[Auditor] Start")

        audit_every = 3
        last_audited_count = 0

        while last_audited_count < target_orders:
            async with self.audit_condition:
                await self.audit_condition.wait_for(
                  lambda: self.processed_count - last_audited_count >= audit_every or self.processed_count >= target_orders
                )
                last_audited_count = self.processed_count
                print(f"[Auditor] Interim audit: processed {last_audited_count} orders, revenue: ${self.total_revenue:.2f}")
            await asyncio.sleep(0.1)

async def main():
    num_workers = 3
    total_orders = 6

    system = OrderProcessing(num_workers=num_workers, max_requests=2)

    async with asyncio.TaskGroup() as tg:
        for i in range(1, num_workers + 1):
            tg.create_task(system.worker(i))
        tg.create_task(system.auditor(total_orders))
        tg.create_task(system.producer(total_orders))

    print(f"[Main] All tasks completed. Total revenue: ${system.total_revenue:.2f}")

asyncio.run(main())
