
from queue import Queue
from threading import Thread, Event
import time


class InboundRequestStream:

    def __init__(self, max_queue_size=100, worker_count=2):
        self.queue = Queue(maxsize=max_queue_size)
        self.worker_count = worker_count
        self.stop_event = Event()
        self.workers = []

    def producer(self, source_name, requests, delay=0.1):
        def run():
            for request in requests:
                if self.stop_event.is_set():
                    break

                self.queue.put(request)
                print(f"[{source_name}] Published request")

                time.sleep(delay)

        thread = Thread(target=run, daemon=True)
        thread.start()
        return thread

    def worker(self, processor):
        while not self.stop_event.is_set():
            try:
                request = self.queue.get(timeout=0.5)
            except Exception:
                continue

            try:
                processor(request)
            finally:
                self.queue.task_done()

    def start_workers(self, processor):
        for _ in range(self.worker_count):
            thread = Thread(
                target=self.worker,
                args=(processor,),
                daemon=True
            )
            thread.start()
            self.workers.append(thread)

    def stop(self):
        self.stop_event.set()
