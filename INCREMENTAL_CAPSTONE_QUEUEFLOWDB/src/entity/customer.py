
from entity.person import Person


class Customer(Person):

    def __init__(self, customer_id=None, first_name="", last_name="",
                 email="", phone=""):
        super().__init__(first_name, last_name)
        self.customer_id = customer_id
        self.email = email
        self.phone = phone

    @property
    def customer_id(self):
        return self.__customer_id

    @customer_id.setter
    def customer_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Customer ID must be a positive integer")
        self.__customer_id = value

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        if not isinstance(value, str):
            raise ValueError("Email must be a string")
        if value and ("@" not in value or "." not in value):
            raise ValueError("Invalid email address")
        self.__email = value.strip()

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        if not isinstance(value, str):
            raise ValueError("Phone must be a string")
        self.__phone = value.strip()

    def get_display_name(self):
        return f"Customer: {self.first_name} {self.last_name}"
