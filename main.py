import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain_groq import ChatGroq

load_dotenv()


def chave_groq():
    chave = os.getenv("GROQ_API_KEY")
    if chave:
        return chave
    try:
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


st.title("Agente Inteligente para CSV")

uploaded_files = st.file_uploader("Envie um ou mais arquivos CSV", type="csv", accept_multiple_files=True)

if uploaded_files:
    dataframes = [pd.read_csv(f) for f in uploaded_files]
    pergunta = st.text_input("Digite sua pergunta sobre os dados:")

    if pergunta:
        # Adiciona contexto das colunas à pergunta (mas NÃO mostra na interface)
        colunas = []
        for i, df in enumerate(dataframes):
            colunas.append(f"Colunas do arquivo {i+1}: {', '.join(df.columns)}")
        contexto = "\n".join(colunas)
        pergunta_com_contexto = contexto + "\n\n" + pergunta

        chave = chave_groq()
        if not chave:
            st.error("Configure a variável GROQ_API_KEY (no arquivo .env ou nos secrets do Streamlit).")
            st.stop()

        llm = ChatGroq(model="openai/gpt-oss-120b", api_key=chave, temperature=0)
        agent = create_pandas_dataframe_agent(
            llm,
            dataframes,
            verbose=False,
            allow_dangerous_code=True,
            max_iterations=50
        )

        def mensagem_erro_amigavel(e):
            erro = str(e).lower()
            if "rate limit" in erro or "rate_limit" in erro:
                return "Você fez muitas perguntas em pouco tempo e atingiu o limite da API. Por favor, aguarde alguns segundos e tente novamente."
            elif "not found" in erro or "no such file" in erro:
                return "O arquivo de dados não foi encontrado. Verifique se o arquivo CSV está correto e foi enviado."
            elif "empty" in erro or "dataframe" in erro:
                return "A planilha está vazia ou não foi carregada corretamente. Envie um arquivo CSV válido."
            else:
                return f"Não foi possível responder à sua pergunta. Motivo técnico: {e}"

        try:
            with st.spinner("Analisando os dados..."):
                resposta = agent.invoke({"input": pergunta_com_contexto})["output"]
            if not resposta or resposta.strip() == "":
                st.warning("Não foi possível encontrar uma resposta para sua pergunta com os dados fornecidos. Verifique se a informação está presente na planilha.")
            else:
                st.write(resposta)
        except Exception as e:
            st.error(mensagem_erro_amigavel(e))
else:
    st.info("Envie pelo menos um arquivo CSV para começar.")
