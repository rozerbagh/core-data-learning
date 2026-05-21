import asyncio
import random
import time


class SharedStats:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.processed = 0
        self.total_latency_ms = 0.0

    async def update(self, latency_ms: float):
        async with self.lock:
            self.processed += 1
            self.total_latency_ms += latency_ms

    async def snapshot(self):
        async with self.lock:
            avg = self.total_latency_ms / self.processed if self.processed else 0.0
            return self.processed, avg


async def producer(name: str, queue: asyncio.Queue, n_items: int):
    for i in range(n_items):
        payload = {
            "producer": name,
            "id": i,
            "created_at": time.perf_counter(),
            "value": random.randint(1, 100),
        }
        await queue.put(payload)
        print(f"[producer:{name}] queued item {i}, queue_size={queue.qsize()}")
        await asyncio.sleep(random.uniform(0.01, 0.05))


async def consumer(name: str, queue: asyncio.Queue, stats: SharedStats):
    while True:
        item = await queue.get()
        try:
            # Simulate slower internal processing
            await asyncio.sleep(random.uniform(0.03, 0.09))
            latency_ms = (time.perf_counter() - item["created_at"]) * 1000
            await stats.update(latency_ms)
            print(
                f"[consumer:{name}] processed {item['producer']}#{item['id']} "
                f"latency={latency_ms:.1f}ms queue_size={queue.qsize()}"
            )
        finally:
            queue.task_done()


async def reporter(stats: SharedStats):
    while True:
        await asyncio.sleep(0.5)
        processed, avg = await stats.snapshot()
        print(f"[report] processed={processed}, avg_latency={avg:.1f}ms")


async def main():
    queue = asyncio.Queue(maxsize=100)
    stats = SharedStats()

    # Explicit lifecycle management of coroutines/tasks in asyncio
    consumers = [asyncio.create_task(consumer(f"c{i}", queue, stats)) for i in range(2)]
    rep = asyncio.create_task(reporter(stats))

    producers = [
        asyncio.create_task(producer("p1", queue, n_items=25)),
        asyncio.create_task(producer("p2", queue, n_items=25)),
    ]

    await asyncio.gather(*producers)
    await queue.join()  # Wait until all queued items are processed

    for c in consumers:
        c.cancel()
    rep.cancel()

    await asyncio.gather(*consumers, rep, return_exceptions=True)

    processed, avg = await stats.snapshot()
    print(f"\nDONE -> processed={processed}, avg_latency={avg:.1f}ms")


if __name__ == "__main__":
    asyncio.run(main())
