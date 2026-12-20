"""Views for tests of `InjectableTypedView`."""

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs.di import InjectableTypedView


class Greeter:
    def __init__(self, greeting: str = "Hello") -> None:
        self.greeting = greeting

    def greet(self, name: str) -> str:
        return f"{self.greeting}, {name}!"


class NamePath(BaseModel):
    name: str


class Greeting(BaseModel):
    text: str


class GreetingView(InjectableTypedView):
    def __init__(self, request: web.Request, greeter: Greeter) -> None:
        super().__init__(request)
        self.__greeter = greeter

    async def get(self, path: NamePath) -> Greeting:
        return Greeting(text=self.__greeter.greet(path.name))
