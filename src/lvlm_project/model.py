"""Ask a vision-language model about one image at a time.

Heavy libraries (torch, transformers) are imported only when a model is loaded,
so the rest of the project and the tests run without them.
"""


def pick_device_and_dtype():
    """Use the GPU if there is one, with bfloat16 where the GPU supports it."""
    import torch

    if torch.cuda.is_available():
        if torch.cuda.is_bf16_supported():
            return "cuda", torch.bfloat16
        print("Note: this GPU has no bfloat16 support (e.g. a T4), so using float16.")
        return "cuda", torch.float16
    print("Note: no GPU found. This will work but be very slow.")
    return "cpu", torch.float32


class VisionLanguageModel:
    """A thin wrapper around a Hugging Face image-text-to-text model such as MedGemma."""

    def __init__(self, model_id, system_prompt=None, max_new_tokens=20):
        from transformers import pipeline

        device, dtype = pick_device_and_dtype()
        print(f"Loading {model_id} on {device} ...")
        self.pipe = pipeline("image-text-to-text", model=model_id, torch_dtype=dtype, device=device)
        self.system_prompt = system_prompt
        self.max_new_tokens = max_new_tokens

    def ask(self, image_path, question):
        """Return the model's reply to `question` about the image at `image_path`."""
        from PIL import Image

        image = Image.open(image_path).convert("RGB")
        messages = []
        if self.system_prompt:
            messages.append({"role": "system", "content": [{"type": "text", "text": self.system_prompt}]})
        messages.append({"role": "user", "content": [
            {"type": "text", "text": question},
            {"type": "image", "image": image},
        ]})
        # do_sample=False: the same image and question always give the same answer.
        output = self.pipe(text=messages, max_new_tokens=self.max_new_tokens, do_sample=False)
        return output[0]["generated_text"][-1]["content"].strip()
