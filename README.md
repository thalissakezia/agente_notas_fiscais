# Agente de Notas Fiscais

Agente que responde perguntas em linguagem natural sobre arquivos CSV de notas fiscais, usando Python, LangChain e Groq. A IA recebe só um resumo calculado das planilhas (`analise_segura.py`) e não executa código no servidor.

App online: https://agentedecsv.streamlit.app

## Sobre o projeto

Este projeto foi desenvolvido como parte da atividade do curso **Agentes Autônomos com Redes Generativas** (I2A2 Academy).

O objetivo é criar um agente capaz de responder perguntas sobre arquivos CSV de notas fiscais fornecidos pelo curso, utilizando frameworks de IA generativa.

## Objetivo da atividade

Permitir que o usuário faça perguntas como:
- Qual é o fornecedor que teve maior montante recebido?
- Qual item teve maior volume entregue (em quantidade)?
- Entre outras consultas sobre os dados das notas fiscais.

O agente carrega os arquivos CSV, interpreta a pergunta do usuário e retorna a resposta, realizando cálculos e buscas conforme necessário. Se não for possível responder, o agente explica o motivo de forma clara.

## Como usar

1. Faça upload do(s) arquivo(s) CSV fornecidos pelo curso.
2. Digite sua pergunta sobre os dados.
3. O agente irá analisar a planilha e responder, se possível.

## Tecnologias utilizadas

- [Streamlit](https://streamlit.io/)
- [LangChain](https://python.langchain.com/)
- [Groq API](https://groq.com/) (modelo openai/gpt-oss-120b)
- Pandas

## Sobre os dados

Os arquivos utilizados são:
- `202401_NFs_Cabecalho.csv`: Cabeçalho de 100 notas fiscais de janeiro/2024.
- `202401_NFs_Itens.csv`: Itens correspondentes dessas notas.

Ambos em formato CSV, conforme especificação do curso.

---

**Projeto desenvolvido para a atividade do curso Agentes Autônomos com Redes Generativas – I2A2 Academy.**

## Como rodar localmente

```bash
git clone https://github.com/thalissakezia/agente_notas_fiscais.git
cd agente_notas_fiscais
pip install -r requirements.txt
```

Crie um arquivo `.env` com a sua chave da Groq:

```
GROQ_API_KEY=sua_chave_da_groq
```

Depois rode:

```bash
streamlit run main.py
```

No Streamlit Cloud, coloque a chave em Settings > Secrets.
