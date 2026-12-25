"""A small model-driven tool-calling loop using a local Hugging Face model."""
import json
import re
from functools import lru_cache

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from tools import get_product_price

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"


@lru_cache(maxsize=1)
def load_model():
    """Download/cache the model on first run; no API key is required."""
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype="auto",
        device_map="auto",
    )
    return tokenizer, model


def ask_model(tokenizer, model, messages, max_new_tokens=180):
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    generated = output[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(generated, skip_special_tokens=True).strip()


def extract_json(text):
    """Read the first JSON object from the model's response."""
    cleaned = re.sub(r"```(?:json)?|```", "", text).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("The model did not return a JSON object.")
    return json.loads(cleaned[start:end + 1])


def run_agent(user_message: str):
    """Run one model decision, execute an allowed tool, then ask for a final answer."""
    tokenizer, model = load_model()

    system_message = """
You are a product-price assistant. You have access to exactly one tool:
get_product_price(product_name), which searches a local product CSV.

Decide whether the user is asking for a product's price or details that require
the product database. If yes, respond with ONLY this JSON:
{"action":"call_tool","tool":"get_product_price","arguments":{"product_name":"EXACT OR CLOSE PRODUCT NAME"}}

If the database is not needed, respond with ONLY this JSON:
{"action":"final","response":"Your concise answer"}

Do not invent product names, prices, stock status, or database results.
"""
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_message},
    ]

    decision_text = ask_model(tokenizer, model, messages)
    try:
        decision = extract_json(decision_text)
    except (ValueError, json.JSONDecodeError):
        return {
            "answer": "I couldn't interpret the model's response. Please try asking for a product price using its product name.",
            "trace": [("Model decision", decision_text)],
        }

    trace = [("Model decision", decision)]

    if decision.get("action") == "final":
        return {"answer": decision.get("response", "I couldn't prepare a response."), "trace": trace}

    if decision.get("action") != "call_tool" or decision.get("tool") != "get_product_price":
        return {
            "answer": "I can only look up product information in the local product database.",
            "trace": trace,
        }

    product_name = decision.get("arguments", {}).get("product_name", "")
    tool_result = get_product_price(product_name)
    trace.append(("Tool executed: get_product_price", tool_result))

    follow_up = [
        {"role": "system", "content": (
            "Answer the user using only the tool result below. "
            "If found is false, say the product was not found and include suggestions if present. "
            "Never invent a price."
        )},
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": f"Tool result: {json.dumps(tool_result)}"},
    ]
    final_text = ask_model(tokenizer, model, follow_up, max_new_tokens=140)
    trace.append(("Final model response", final_text))
    return {"answer": final_text, "trace": trace}
