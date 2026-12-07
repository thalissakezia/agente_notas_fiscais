import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from analise_segura import (
    LIMITE_PERGUNTA,
    LIMITE_PERGUNTAS_POR_SESSAO,
    perguntar,
    resumir_dataframe,
    validar_pergunta,
)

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
    st.caption("A IA recebe só um resumo calculado das planilhas (totais, médias, categorias) e não executa código no servidor.")
    feitas = st.session_state.get("perguntas_feitas", 0)
    if feitas >= LIMITE_PERGUNTAS_POR_SESSAO:
        st.warning("Limite de perguntas desta sessão atingido. Recarregue a página para continuar.")
        st.stop()
    pergunta = st.text_input("Digite sua pergunta sobre os dados:", max_chars=LIMITE_PERGUNTA)

    if pergunta:
        erro = validar_pergunta(pergunta)
        if erro:
            st.warning(erro)
            st.stop()

        chave = chave_groq()
        if not chave:
            st.error("Configure a variável GROQ_API_KEY (no arquivo .env ou nos secrets do Streamlit).")
            st.stop()

        llm = ChatGroq(model="openai/gpt-oss-120b", api_key=chave, temperature=0)
        resumos = [resumir_dataframe(df, f"arquivo {i + 1} ({f.name})") for i, (df, f) in enumerate(zip(dataframes, uploaded_files))]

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
                resposta = perguntar(llm, pergunta, resumos)
            st.session_state["perguntas_feitas"] = feitas + 1
            if not resposta or resposta.strip() == "":
                st.warning("Não foi possível encontrar uma resposta para sua pergunta com os dados fornecidos. Verifique se a informação está presente na planilha.")
            else:
                st.write(resposta)
        except Exception as e:
            st.error(mensagem_erro_amigavel(e))
else:
    st.info("Envie pelo menos um arquivo CSV para começar.")
