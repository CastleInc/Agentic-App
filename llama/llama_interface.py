import os
import logging
from typing import Optional

try:
    from llama_cpp import Llama

    LLAMA_AVAILABLE = True
except ImportError:
    LLAMA_AVAILABLE = False


class LlamaInterface:
    def __init__(self, model_path: str = "./models/llama-2-7b-chat.gguf"):
        self.llm: Optional[Llama] = None
        self.model_available = False

        if LLAMA_AVAILABLE and os.path.exists(model_path):
            try:
                self.llm = Llama(model_path=model_path, n_ctx=4096)
                self.model_available = True
                print("✅ Llama model loaded successfully")
            except Exception as e:
                logging.error(f"Failed to load Llama model: {e}")
                self.model_available = False
        else:
            print("⚠️ Llama model not found, using fallback responses")
            self.model_available = False

    def ask_llama(self, prompt: str, max_tokens=512) -> str:
        """Ask Llama a question, with fallback if model unavailable"""
        if not self.model_available or not self.llm:
            return self._fallback_response(prompt)

        try:
            response = self.llm(prompt, max_tokens=max_tokens, stop=["</s>"])
            return response["choices"][0]["text"].strip()
        except Exception as e:
            logging.error(f"LLaMA failed: {e}")
            return self._fallback_response(prompt)

    def _fallback_response(self, prompt: str) -> str:
        """Provide a fallback response when Llama is unavailable"""
        return f"Llama model unavailable. Query received: {prompt[:100]}..."


# Global instance
llama_interface = LlamaInterface()


def ask_llama(prompt: str, max_tokens=512) -> str:
    """Wrapper function for backward compatibility"""
    return llama_interface.ask_llama(prompt, max_tokens)