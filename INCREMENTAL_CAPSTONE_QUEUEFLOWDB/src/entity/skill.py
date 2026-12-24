
class Skill:

    def __init__(self, skill_id=None, skill_name="", description=""):
        self.skill_id = skill_id
        self.skill_name = skill_name
        self.description = description

    @property
    def skill_id(self):
        return self.__skill_id

    @skill_id.setter
    def skill_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Skill ID must be a positive integer")
        self.__skill_id = value

    @property
    def skill_name(self):
        return self.__skill_name

    @skill_name.setter
    def skill_name(self, value):
        if not isinstance(value, str):
            raise ValueError("Skill name must be a string")
        self.__skill_name = value.strip()

    @property
    def description(self):
        return self.__description

    @description.setter
    def description(self, value):
        if not isinstance(value, str):
            raise ValueError("Description must be a string")
        self.__description = value.strip()
