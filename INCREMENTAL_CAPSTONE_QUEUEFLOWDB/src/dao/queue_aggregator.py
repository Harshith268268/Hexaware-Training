
from concurrent.futures import ThreadPoolExecutor


class QueueAggregator:

    def __init__(self, service, worker_count=4):
        self.service = service
        self.worker_count = worker_count

    def aggregate(self, skill_names):
        with ThreadPoolExecutor(max_workers=self.worker_count) as executor:
            results = list(
                executor.map(
                    self.service.GetQueueDepthBySkill,
                    skill_names
                )
            )

        return dict(zip(skill_names, results))
