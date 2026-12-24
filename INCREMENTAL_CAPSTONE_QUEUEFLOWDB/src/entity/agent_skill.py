
class AgentSkill:

    def __init__(self, agent_id=None, skill_id=None, proficiency_level=""):
        self.agent_id = agent_id
        self.skill_id = skill_id
        self.proficiency_level = proficiency_level

    @property
    def agent_id(self):
        return self.__agent_id

    @agent_id.setter
    def agent_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Agent ID must be a positive integer")
        self.__agent_id = value

    @property
    def skill_id(self):
        return self.__skill_id

    @skill_id.setter
    def skill_id(self, value):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError("Skill ID must be a positive integer")
        self.__skill_id = value

    @property
    def proficiency_level(self):
        return self.__proficiency_level

    @proficiency_level.setter
    def proficiency_level(self, value):
        if not isinstance(value, str):
            raise ValueError("Proficiency level must be a string")
        self.__proficiency_level = value.strip()
