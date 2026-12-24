"""Local BadAPI stub so Railway install does not need git dependency."""

class api:
    @staticmethod
    async def chatgpt(text: str):
        return f"🤖 (demo API) {text[:500]}"

    @staticmethod
    async def gemini(text: str):
        return f"✨ (demo API) {text[:500]}"

    @staticmethod
    async def bard(text: str):
        return f"📝 (demo API) {text[:500]}"

    @staticmethod
    async def chatgpt_bot(text: str):
        return await api.chatgpt(text)
