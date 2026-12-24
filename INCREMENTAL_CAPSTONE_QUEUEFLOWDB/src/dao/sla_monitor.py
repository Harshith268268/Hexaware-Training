
from threading import Thread, Event
import time


class SLAMonitor:

    def __init__(self, service, interval=15):
        self.service = service
        self.interval = interval
        self.stop_event = Event()
        self.thread = None

    def check_sla(self):
        breached_requests = self.service.GetSlaBreachingRequests(300)

        for request in breached_requests:
            print(
                f"SLA BREACH: Request ID {request.request_id}"
            )

    def start(self):
        def run():
            while not self.stop_event.is_set():
                self.check_sla()
                self.stop_event.wait(self.interval)

        self.thread = Thread(target=run, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=2)
