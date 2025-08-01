import openai
from config import OPENAI_API_KEY, MODEL_NAME

client = openai.OpenAI(api_key=OPENAI_API_KEY)   # 建立 client 物件

class LLMClient:
    def __init__(self, api_key=None, model_name=None):
        self.client = openai.OpenAI(api_key=api_key or OPENAI_API_KEY)
        self.model = model_name or MODEL_NAME

    def chat(self, messages, temperature=0.7, max_tokens=None):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens or 1024,
        )
        # 取得回應內容
        return response.choices[0].message.content

    def simple_ask(self, prompt, system_prompt="You are a helpful assistant.", temperature=0.7):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        return self.chat(messages, temperature=temperature)

if __name__ == "__main__":
    llm = LLMClient()
    reply = llm.simple_ask("幫我寫一首詩")
    print(reply)