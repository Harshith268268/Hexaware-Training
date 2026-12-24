
class RoutingDecision:

    def __init__(self, decision_id=None, request_id=None, agent_id=None,
                 decision_status="Assigned", decision_time=None):
        self.decision_id = decision_id
        self.request_id = request_id
        self.agent_id = agent_id
        self.decision_status = decision_status
        self.decision_time = decision_time

    @property
    def decision_id(self):
        return self.__decision_id

    @decision_id.setter
    def decision_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Decision ID must be a positive integer")
        self.__decision_id = value

    @property
    def request_id(self):
        return self.__request_id

    @request_id.setter
    def request_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Request ID must be a positive integer")
        self.__request_id = value

    @property
    def agent_id(self):
        return self.__agent_id

    @agent_id.setter
    def agent_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Agent ID must be a positive integer")
        self.__agent_id = value

    @property
    def decision_status(self):
        return self.__decision_status

    @decision_status.setter
    def decision_status(self, value):
        if value not in ("Assigned", "Rejected", "Completed"):
            raise ValueError("Invalid decision status")
        self.__decision_status = value

    @property
    def decision_time(self):
        return self.__decision_time

    @decision_time.setter
    def decision_time(self, value):
        self.__decision_time = value
