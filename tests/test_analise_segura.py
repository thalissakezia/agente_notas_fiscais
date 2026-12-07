from pathlib import Path

import pandas as pd

import analise_segura as a

RAIZ = Path(__file__).resolve().parent.parent


class LLMFalso:
    def __init__(self):
        self.mensagens = None

    def invoke(self, mensagens):
        self.mensagens = mensagens

        class R:
            content = " resposta "

        return R()


def dados():
    return pd.DataFrame({
        "fornecedor": ["A", "B", "A", "C"],
        "valor": [10.0, 5.0, 20.0, 1.0],
        "quantidade": [1, 2, 3, 4],
    })


def test_resumo_traz_totais_por_categoria():
    texto = a.resumir_dataframe(dados(), "notas")
    assert "4 linhas x 3 colunas" in texto
    assert "Soma de valor por fornecedor" in texto
    assert "30.0" in texto  # total do fornecedor A


def test_resumo_respeita_limite():
    grande = pd.DataFrame({f"c{i}": range(2000) for i in range(40)})
    assert len(a.resumir_dataframe(grande)) <= a.LIMITE_CONTEXTO + 40


def test_validar_pergunta():
    assert a.validar_pergunta("") is not None
    assert a.validar_pergunta("x" * (a.LIMITE_PERGUNTA + 1)) is not None
    assert a.validar_pergunta("Qual o maior fornecedor?") is None


def test_perguntar_envia_so_texto():
    llm = LLMFalso()
    assert a.perguntar(llm, "Quem vendeu mais?", ["resumo"]) == "resposta"
    papel, conteudo = llm.mensagens[1]
    assert papel == "human" and "<pergunta>Quem vendeu mais?</pergunta>" == conteudo


def test_nenhum_arquivo_executa_codigo_da_ia():
    for arquivo in RAIZ.rglob("*.py"):
        if "tests" in arquivo.parts or ".venv" in arquivo.parts:
            continue
        texto = arquivo.read_text(encoding="utf-8", errors="ignore")
        assert "allow_dangerous_code" not in texto, arquivo
        assert "create_pandas_dataframe_agent" not in texto, arquivo
