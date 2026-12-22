from concurrent.futures import ThreadPoolExecutor, TimeoutError
from functools import lru_cache

from django.conf import settings


class ModelUnavailableError(Exception):
    pass


class QwenSLMProvider:
    def __init__(self):
        self.model_id = settings.CHATBOT_MODEL_ID
        self.device = settings.CHATBOT_MODEL_DEVICE
        self.max_new_tokens = settings.CHATBOT_MAX_NEW_TOKENS
        self.timeout_seconds = settings.CHATBOT_TIMEOUT_SECONDS

    @lru_cache(maxsize=1)
    def _load_model(self):
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise ModelUnavailableError(
                "The chatbot model dependencies are not installed."
            ) from exc

        try:
            tokenizer = AutoTokenizer.from_pretrained(self.model_id)
            model = AutoModelForCausalLM.from_pretrained(
                self.model_id,
                torch_dtype=torch.float32,
            )
            model.to(self.device)
            model.eval()
        except (OSError, RuntimeError, ValueError) as exc:
            raise ModelUnavailableError(
                "The chatbot model could not be loaded."
            ) from exc
        return tokenizer, model

    def _generate(self, system_prompt, user_prompt):
        tokenizer, model = self._load_model()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        try:
            import torch

            inputs = tokenizer.apply_chat_template(
                messages,
                add_generation_prompt=True,
                return_tensors="pt",
                return_dict=True,
            ).to(self.device)
            with torch.inference_mode():
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=self.max_new_tokens,
                    do_sample=False,
                    pad_token_id=tokenizer.eos_token_id,
                )
            prompt_length = inputs["input_ids"].shape[-1]
            generated = output_ids[0][prompt_length:]
            return tokenizer.decode(generated, skip_special_tokens=True).strip()
        except (OSError, RuntimeError, ValueError, KeyError) as exc:
            raise ModelUnavailableError(
                "The chatbot model could not generate a response."
            ) from exc

    def generate(self, system_prompt, user_prompt):
        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(self._generate, system_prompt, user_prompt)
        try:
            response = future.result(timeout=self.timeout_seconds)
        except TimeoutError as exc:
            future.cancel()
            raise ModelUnavailableError(
                "The chatbot model response timed out."
            ) from exc
        finally:
            executor.shutdown(wait=False)
        if not response:
            raise ModelUnavailableError("The chatbot model returned an empty response.")
        return response
