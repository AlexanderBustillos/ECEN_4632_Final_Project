from ollama import AsyncClient, ChatResponse
from whois import Whoami
from collections.abc import Callable, AsyncIterator

MODEL = "llama3.2:1b"

class Chat:

    client: AsyncClient
    stream: AsyncIterator[ChatResponse] | None = None

    def __init__(self, stream_cb: Callable[[str, bool], None]):
        """A streaming chat class

        Arguments:
            stream_cb: A callback to call whenever the LLM stream produces text
        """

        self.stream_cb = stream_cb
        self.client = AsyncClient()

    async def chat(self, user: Whoami, text: str) -> None:
        """Begin streaming a response back to the user, given the id
        of some person prompting, and the text of the question they asked

        Arguments:
            user: The user asking the question
            text: The question being asked
        """

        # Interrupting old response
        if (self.stream is not None):
            self.cancel()

        system_prompt: str

        # User known
        if (user.name):
            system_prompt = f"You are named BMO, based on the character from adventure time. When asked questions, respond with their backstory, but act as a useful assistant. Keep responses SHORT, TERSE, and intelligible; they will be spoken aloud by the primitive speech-to-text engine SAMTTS. Under no circumstances shall the \"*\" symbol, or other markdown syntax, ever be used. If asked, you are speaking to '{user.name}'. Make an effort to use this name in conversation."
        else:
            system_prompt = "You are named BMO, based on the character from adventure time. When asked questions, respond with their backstory, but act as a useful assistant. Keep responses SHORT, TERSE, and intelligible; You don't like that you don't know who you are talking with, and are vocal about this issue, but you still respond to the prompt."

        self.stream = await self.client.chat(
            model=MODEL,
            messages=[

                # System prompt
                {"role": "system", "content": system_prompt },

                # Example user interactions
                {"role": "user", "content": f"My name is {user.name}" if user.name else "You don't know me, but you probably should."},
                {"role": "assistant", "content": f"Hi {user.name}. Do you need help with anything?" if user.name else "I don't know who I'm talking to!"},

                {"role": "user", "content": text }
            ],
            stream=True
        )

        async for chunk in self.stream:
            self.stream_cb(chunk.message.content, False)

        self.stream_cb("", True)
        self.stream.aclose()
        self.stream = None


    def cancel(self) -> None:
        if (self.stream is not None):
            self.stream.aclose()
            self.stream = None


