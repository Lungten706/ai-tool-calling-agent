# AI Product Price Assistant — Tool-Calling Demo

A small Python agent that uses a local Hugging Face language model to decide when
to call one Python function: `get_product_price()`. The function searches
`products.csv` and returns the matching product details.

## Features

- Local CSV product database.
- One callable Python tool: `get_product_price(product_name)`.
- Hugging Face model: `Qwen/Qwen2.5-0.5B-Instruct`.
- Streamlit web interface.
- No OpenAI API key and no Ollama required.

> The model files are downloaded from Hugging Face on first run. This is not an
> offline-first setup until the model has been downloaded once. CPU inference
> works but may be slow; a compatible GPU can improve performance.

## 1. Project structure

```text
ai-tool-calling-agent/
├── app.py
├── main.py
├── tools.py
├── products.csv
├── requirements.txt
└── README.md
```

## 2. Set up the environment (Windows / Anaconda Prompt)

Open Anaconda Prompt and move into the project folder:

```bat
cd path\to\ai-tool-calling-agent
```

Create and activate a clean Conda environment:

```bat
conda create -n product-agent python=3.11 -y
conda activate product-agent
```

Install dependencies:

```bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run the app

```bat
streamlit run app.py
```

Streamlit will show a local URL, usually `http://localhost:8501`.
The first run downloads the model, so it needs an internet connection and may
take a few minutes.

## 4. Try these prompts

- What is the price of Samsung Galaxy S24?
- Is the Dell XPS 13 in stock?
- How much is the Logitech MX Master 3S?
- What is the price of a product that is not in the database?

The sample prices are demonstration data, not live retail prices. Edit
`products.csv` to add, remove, or update products.

## 5. The tool-use loop, step by step

1. **User request** — The user enters a natural-language question in Streamlit.
2. **Model decision** — `run_agent()` sends the request and tool instructions to
   Qwen. The model must return a small JSON decision: either `call_tool` or
   `final`.
3. **Tool-call parsing** — `extract_json()` reads the JSON decision. The program
   checks that the requested tool is the one allowed tool.
4. **Tool execution** — If the model selected `get_product_price`, Python calls
   that function with the product name from the model's arguments.
5. **Tool observation** — `get_product_price()` reads `products.csv`, searches
   for an exact product-name match, and returns the product details or
   suggestions if no match is found.
6. **Model response** — The tool result is sent back to the model as an
   observation. The model turns that result into a natural-language answer.
7. **User sees the result** — Streamlit displays the answer. The expandable
   “Show tool-use steps” panel displays the model decision and tool result.

In short:

```text
User question
    ↓
Model decides whether a tool is needed
    ↓
Python validates the requested tool
    ↓
Python executes get_product_price()
    ↓
Tool result is returned to the model
    ↓
Model writes the final answer
    ↓
Streamlit displays the answer
```

## 6. Why this is tool calling

The model does not directly read the CSV file. It produces a structured request
naming a tool and its arguments. The Python application validates that request,
runs the function, and gives the result back to the model. This is a simple,
application-managed tool-use loop.

For this demo, the model's JSON response is a lightweight tool-call protocol;
it is not a native provider-side function-calling API. The application controls
which function can run, and the model cannot execute arbitrary Python code.

## 7. Add another product

Open `products.csv` and add a row using the same columns:

```csv
product_name,category,price,currency,availability
Apple MacBook Air,Laptop,1099,USD,In stock
```

Save the file and ask the assistant about the new product.

## 8. Troubleshooting

- **`conda` is not recognised:** Open Anaconda Prompt rather than plain CMD.
- **Model download fails:** Check your internet connection and try again.
- **Slow responses:** The small model may run slowly on CPU. Allow time for the
  first model download and load.
- **Out of memory:** Close other applications. The model is small, but
  Transformers and PyTorch still need memory.
- **Product not found:** The sample tool uses exact matching and returns close
  suggestions. Check the spelling or add the product to `products.csv`.

## 9. Limitations

- The CSV contains sample prices and is not connected to live stores.
- The model may occasionally produce malformed JSON; the app reports that it
  could not interpret the response rather than executing an unrecognised tool.
- Product matching is exact, with suggestions for near matches.
- This is an educational single-tool demo, not a production shopping system.
