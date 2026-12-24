
from abc import ABC, abstractmethod


class Displayable(ABC):

    @abstractmethod
    def get_display_name(self):
        pass
