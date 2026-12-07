# Agente de notas fiscais

![Pergunte à planilha de notas fiscais](exemplos/capa.png)

Faça perguntas em português sobre planilhas de notas fiscais e receba a resposta calculada: *"Qual fornecedor recebeu o maior valor?"*, *"Qual item teve maior quantidade entregue?"*.

**[▶ Usar o app](https://agentedecsv.streamlit.app)** · projeto do curso Agentes Autônomos com Redes Generativas (I2A2 Academy)

Sem planilha à mão? Clique em **Testar com notas de exemplo** (100 notas fictícias) e escolha uma das perguntas sugeridas. Hospedagem gratuita: se o app estiver parado, clique em "Yes, get this app back up!" e espere cerca de 30 segundos.

## Problema

Quem trabalha com backoffice financeiro recebe planilhas de notas com centenas de linhas e precisa responder perguntas rápidas sobre elas. Montar uma tabela dinâmica para cada pergunta toma tempo.

## O que faz

1. Recebe um ou mais arquivos CSV (por exemplo, cabeçalho e itens das notas).
2. Lê a pergunta em linguagem natural.
3. Responde com base nos totais e agrupamentos dos dados e avisa quando a resposta não está na planilha.

## O que este projeto mostra

- **Leitura e consolidação de bases** com pandas, a partir de arquivos separados.
- **Perguntas de negócio sobre dados financeiros**: totais por fornecedor, itens e valores.
- **Respostas confiáveis**: a resposta vem de cálculos sobre os dados, e o app diz quando não encontra a informação, em vez de inventar.
- **Segurança**: a IA recebe só um resumo calculado das planilhas (`analise_segura.py`) e não executa código no servidor.
- **Publicação de uma ferramenta** que qualquer pessoa usa pelo navegador (Streamlit Cloud).

## Dados do curso

- `202401_NFs_Cabecalho.csv`: cabeçalho de 100 notas fiscais de janeiro de 2024.
- `202401_NFs_Itens.csv`: itens dessas notas.

Os arquivos são fornecidos pelo curso e não ficam no repositório. Para testar, a pasta `exemplos/` tem duas planilhas no mesmo formato com 100 notas fictícias (empresas e chaves inventadas).

## Tecnologias

Python · pandas · Streamlit · LangChain · Groq (modelo openai/gpt-oss-120b)

## Rodar no computador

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
