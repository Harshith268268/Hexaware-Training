
from entity.person import Person


class Agent(Person):

    def __init__(self, agent_id=None, first_name="", last_name="", status="Available"):
        super().__init__(first_name, last_name)
        self.agent_id = agent_id
        self.status = status

    @property
    def agent_id(self):
        return self.__agent_id

    @agent_id.setter
    def agent_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Agent ID must be a positive integer")
        self.__agent_id = value

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in ("Available", "Busy", "Offline"):
            raise ValueError("Status must be Available, Busy or Offline")
        self.__status = value

    def get_display_name(self):
        return f"Agent: {self.first_name} {self.last_name}"
