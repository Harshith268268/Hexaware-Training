
from abc import ABC, abstractmethod


class IQueueFlowService(ABC):

    @abstractmethod
    def RegisterAgent(self, agent, skillIds):
        pass

    @abstractmethod
    def UpdateAgentAvailability(self, agentId, status):
        pass

    @abstractmethod
    def SubmitRequest(self, customerId, requiredSkillId, priority, channel):
        pass

    @abstractmethod
    def RouteRequest(self, requestId):
        pass

    @abstractmethod
    def AssignAgent(self, requestId, agentId):
        pass

    @abstractmethod
    def CompleteRequest(self, requestId):
        pass

    @abstractmethod
    def EscalateRequest(self, requestId, reason):
        pass

    @abstractmethod
    def PauseAgent(self, agentId, reason):
        pass
