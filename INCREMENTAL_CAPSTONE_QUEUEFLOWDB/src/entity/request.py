
class Request:

    def __init__(self, request_id=None, customer_id=None, skill_id=None,
                 request_description="", priority="Medium",
                 status="Pending", created_at=None):
        self.request_id = request_id
        self.customer_id = customer_id
        self.skill_id = skill_id
        self.request_description = request_description
        self.priority = priority
        self.status = status
        self.created_at = created_at

    @property
    def request_id(self):
        return self.__request_id

    @request_id.setter
    def request_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Request ID must be a positive integer")
        self.__request_id = value

    @property
    def customer_id(self):
        return self.__customer_id

    @customer_id.setter
    def customer_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Customer ID must be a positive integer")
        self.__customer_id = value

    @property
    def skill_id(self):
        return self.__skill_id

    @skill_id.setter
    def skill_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Skill ID must be a positive integer")
        self.__skill_id = value

    @property
    def request_description(self):
        return self.__request_description

    @request_description.setter
    def request_description(self, value):
        if not isinstance(value, str):
            raise ValueError("Description must be a string")
        self.__request_description = value.strip()

    @property
    def priority(self):
        return self.__priority

    @priority.setter
    def priority(self, value):
        if value not in ("Low", "Medium", "High"):
            raise ValueError("Priority must be Low, Medium or High")
        self.__priority = value

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in ("Pending", "Assigned", "Completed", "Cancelled"):
            raise ValueError("Invalid request status")
        self.__status = value

    @property
    def created_at(self):
        return self.__created_at

    @created_at.setter
    def created_at(self, value):
        self.__created_at = value
