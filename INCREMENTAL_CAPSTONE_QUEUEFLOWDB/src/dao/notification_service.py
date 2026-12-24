
from concurrent.futures import ThreadPoolExecutor


class NotificationService:

    def __init__(self, worker_count=4):
        self.executor = ThreadPoolExecutor(max_workers=worker_count)

    def notify_agent(self, agent, request):
        print(
            f"Notification sent to Agent {agent.agent_id} "
            f"for Request {request.request_id}"
        )

    def notify_all(self, agents, request):
        futures = [
            self.executor.submit(self.notify_agent, agent, request)
            for agent in agents
        ]

        for future in futures:
            future.result()

    def shutdown(self):
        self.executor.shutdown(wait=True)
