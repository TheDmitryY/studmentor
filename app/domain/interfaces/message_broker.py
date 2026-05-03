from abc import ABC, abstractmethod

class MessageBrokerInterface(ABC):
    @abstractmethod
    async def publish_message(
        self,
        queue_name: str,
        message: dict 
    ):
        pass