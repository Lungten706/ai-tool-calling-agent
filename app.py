import streamlit as st
from main import run_agent

st.set_page_config(page_title="AI Product Price Assistant", page_icon="🛍️", layout="centered")
st.title("🛍️ AI Product Price Assistant")
st.caption("Ask about a product. The AI can call a Python function to search the local CSV database.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("About this demo")
    st.write("Model: Qwen2.5-0.5B-Instruct")
    st.write("Tool: get_product_price()")
    st.write("Data source: products.csv")
    st.caption("The model is downloaded from Hugging Face on first use. No API key is required.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("For example: What is the price of Samsung Galaxy S24?")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("The model is thinking and checking the product database..."):
            try:
                result = run_agent(prompt)
                answer = result["answer"]
                st.markdown(answer)
                with st.expander("Show tool-use steps"):
                    for label, detail in result["trace"]:
                        st.markdown(f"**{label}**")
                        st.json(detail) if isinstance(detail, (dict, list)) else st.write(detail)
            except Exception as exc:
                answer = (
                    "The agent could not run. Check that the dependencies are installed "
                    "and that the model can be downloaded. "
                    f"Technical detail: {exc}"
                )
                st.error(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
