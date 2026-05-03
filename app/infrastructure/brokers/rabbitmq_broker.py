import json
import aio_pika
from app.domain.interfaces.message_broker import MessageBrokerInterface

class RabbitMQBroker(MessageBrokerInterface):
    def __init__(self, amqp_url: str):
        self.amqp_url = amqp_url

    async def publish_message(self, queue_name: str, message: dict):
        connection = await aio_pika.connect_robust(self.amqp_url)
        async with connection:
            channel = await connection.channel()
            async with channel:
                await channel.declare_queue(queue_name, durable=True)
                await channel.default_exchange.publish(
                    aio_pika.Message(
                        body=json.dumps(message).encode(),
                        delivery_mode=aio_pika.DeliveryMode.PERSISTENT
                    ),
                    routing_key=queue_name
                )