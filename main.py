import os
from pathlib import Path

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

PASTA = Path(__file__).parent
EXEMPLOS = [PASTA / "exemplos" / "notas_cabecalho_exemplo.csv", PASTA / "exemplos" / "notas_itens_exemplo.csv"]
SUGESTOES = [
    "Qual fornecedor (emitente) somou o maior valor em notas?",
    "Qual item teve a maior quantidade?",
    "Qual o valor total das notas?",
    "Quantas notas cada destinatário recebeu?",
]

st.set_page_config(page_title="Agente de notas fiscais · pergunte à planilha", page_icon="🧾", layout="centered")
st.markdown("<style>" + (PASTA / "estilo.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)


def chave_groq():
    chave = os.getenv("GROQ_API_KEY")
    if chave:
        return chave
    try:
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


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


def coluna(df, *partes):
    """Primeira coluna cujo nome contém todas as partes (sem diferenciar maiúsculas)."""
    for c in df.columns:
        if all(p in c.upper() for p in partes):
            return c
    return None


def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def resumo_rapido(arquivos):
    """Números da nota sem IA, quando as colunas existem."""
    for nome, df in arquivos:
        valor = coluna(df, "VALOR", "NOTA")
        emit = coluna(df, "RAZÃO", "EMITENTE") or coluna(df, "EMITENTE")
        if valor and emit:
            v = pd.to_numeric(df[valor], errors="coerce")
            top = df.assign(_v=v).groupby(emit)["_v"].sum().sort_values(ascending=False)
            c1, c2, c3 = st.columns(3)
            c1.metric("Notas", f"{len(df)}")
            c2.metric("Valor total", brl(v.sum()))
            c3.metric("Fornecedores", f"{df[emit].nunique()}")
            st.markdown(
                f"<p class='destaque'>Maior fornecedor: <b>{top.index[0]}</b> · {brl(top.iloc[0])}</p>",
                unsafe_allow_html=True,
            )
            return


st.markdown(
    """
<header class="cabeca">
  <div class="carimbo">NF-e<br><span>pergunte</span></div>
  <div>
    <h1>Pergunte à sua planilha de notas fiscais.</h1>
    <p>Envie o CSV de cabeçalho e o de itens das notas e escreva a pergunta como faria a um colega.
    A resposta vem dos totais calculados da planilha.</p>
  </div>
</header>
""",
    unsafe_allow_html=True,
)

uploaded_files = st.file_uploader("Arquivos CSV das notas", type="csv", accept_multiple_files=True)
if not uploaded_files:
    if st.button("Testar com notas de exemplo", help="100 notas fictícias de janeiro de 2024"):
        st.session_state["usar_exemplo"] = True
else:
    st.session_state["usar_exemplo"] = False

arquivos = []
if uploaded_files:
    arquivos = [(f.name, pd.read_csv(f)) for f in uploaded_files]
elif st.session_state.get("usar_exemplo"):
    arquivos = [(p.name + " (fictício)", pd.read_csv(p)) for p in EXEMPLOS]

if not arquivos:
    st.markdown(
        "<div class='passos'><span><b>1</b> Envie os CSVs ou use o exemplo</span><span><b>2</b> Escreva a pergunta</span>"
        "<span><b>3</b> Receba a resposta com base nos totais</span></div>",
        unsafe_allow_html=True,
    )
    st.stop()

st.markdown("<p class='arquivos'>" + " · ".join(n for n, _ in arquivos) + "</p>", unsafe_allow_html=True)
resumo_rapido(arquivos)

st.caption("A IA recebe só um resumo calculado das planilhas (totais, médias, categorias) e não executa código no servidor.")
feitas = st.session_state.get("perguntas_feitas", 0)
if feitas >= LIMITE_PERGUNTAS_POR_SESSAO:
    st.warning("Limite de perguntas desta sessão atingido. Recarregue a página para continuar.")
    st.stop()

st.markdown("<p class='rotulo'>Sugestões</p>", unsafe_allow_html=True)
cols = st.columns(2)
for i, s in enumerate(SUGESTOES):
    if cols[i % 2].button(s, key=f"sug{i}", use_container_width=True):
        st.session_state["pergunta"] = s

pergunta = st.text_input("Sua pergunta sobre os dados", max_chars=LIMITE_PERGUNTA, key="pergunta")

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
    resumos = [resumir_dataframe(df, f"arquivo {i + 1} ({nome})") for i, (nome, df) in enumerate(arquivos)]
    try:
        with st.spinner("Analisando os dados..."):
            resposta = perguntar(llm, pergunta, resumos)
        st.session_state["perguntas_feitas"] = feitas + 1
        if not resposta or resposta.strip() == "":
            st.warning("Não foi possível encontrar uma resposta para sua pergunta com os dados fornecidos. Verifique se a informação está presente na planilha.")
        else:
            st.markdown("<p class='rotulo'>Resposta</p>", unsafe_allow_html=True)
            with st.container(border=True):
                st.write(resposta)
    except Exception as e:
        st.error(mensagem_erro_amigavel(e))

st.markdown(
    "<footer class='rodape'>Projeto do curso Agentes Autônomos (I2A2) · por "
    "<a href='https://github.com/thalissakezia'>Thalissa Kezia</a> · "
    "<a href='https://github.com/thalissakezia/agente_notas_fiscais'>código</a></footer>",
    unsafe_allow_html=True,
)
