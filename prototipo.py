#!/usr/bin/env python3
"""
Protótipo do case Novo Ambiente: tabela de preços de fornecedor em PDF
vira planilha padronizada (produto, variação, preço), com fila de exceções
para conferência humana.

Uso:
    python prototipo.py tabela.pdf          # extrai o texto do PDF (pdftotext)
    python prototipo.py --exemplo           # roda com os dados do PDF de exemplo

Saída: planilha_precos.xlsx com duas abas:
    - precos: todas as linhas normalizadas
    - conferencia: só as linhas marcadas (anomalia, correção, sob consulta...)

Regra central: preço nunca é inventado. O que está ambíguo é marcado
para uma pessoa decidir, com a origem (página) registrada.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]


def parse_preco(texto):
    """'12.950,00' -> 12950.0 ; 'sob consulta'/'—' -> None"""
    if texto is None:
        return None
    t = str(texto).strip()
    if t in ("", "—", "-", "sob consulta"):
        return None
    return float(t.replace(".", "").replace(",", "."))


def extrair_texto_pdf(caminho):
    """Camada de leitura: PDF com texto via pdftotext (layout preservado).
    PDF escaneado entraria aqui por OCR, com a mesma saída em texto."""
    resultado = subprocess.run(
        ["pdftotext", "-layout", str(caminho), "-"],
        capture_output=True, text=True, check=True,
    )
    return resultado.stdout


def linhas_estofados(codigo, produto, configuracao, medidas, precos, pagina):
    """Uma configuração com 5 grades vira 5 linhas produto/variação/preço."""
    linhas = []
    for grade, preco in zip(GRADES, precos):
        linhas.append({
            "codigo": codigo,
            "produto": produto,
            "variacao": f"{configuracao} · {grade}",
            "medidas_cm": medidas,
            "preco": parse_preco(preco),
            "preco_original": preco,
            "pagina": pagina,
            "observacao": "",
        })
    return linhas


def linha(codigo, produto, variacao, medidas, preco, pagina, observacao=""):
    return {
        "codigo": codigo, "produto": produto, "variacao": variacao,
        "medidas_cm": medidas, "preco": parse_preco(preco),
        "preco_original": preco, "pagina": pagina, "observacao": observacao,
    }


def dados_exemplo():
    """Dados lidos do PDF de exemplo (Oficina Modelo, tabela nº 27).
    Na operação real, esta estrutura vem da camada de leitura + normalização
    por IA, que interpreta o layout de cada fornecedor."""
    linhas = []
    estofados = [
        # codigo, produto, configuracao, medidas, [G1..G4, Couro], pagina
        ("JAT-01", "Sofá Jatobá", "2 lugares", "180 × 95 × 80",
         ["9.870,00", "10.540,00", "11.620,00", "12.380,00", "15.900,00"], 2),
        ("JAT-02", "Sofá Jatobá", "3 lugares", "220 × 95 × 80",
         ["12.950,00", "1.389,00", "15.210,00", "16.240,00", "20.850,00"], 2),
        ("JAT-03", "Sofá Jatobá", "3 lugares com chaise", "280 × 160 × 80",
         ["17.480,00", "18.750,00", "20.530,00", "21.920,00", "28.140,00"], 2),
        ("CAM-01", "Poltrona Cambará", "Única", "78 × 82 × 95",
         ["4.290,00", "4.580,00", "5.040,00", "—", "7.490,00"], 2),
        ("ING-01", "Poltrona Ingá", "Com braços", "75 × 80 × 78",
         ["3.690,00", "3.940,00", "4.340,00", "4.630,00", "5.950,00"], 2),
        ("ING-02", "Poltrona Ingá", "Sem braços", "62 × 80 × 78",
         ["3.150,00", "3.360,00", "3.700,00", "3.950,00", "5.080,00"], 2),
        ("ARO-01", "Chaise Aroeira", "Única", "165 × 70 × 85",
         ["6.120,00", "6.540,00", "7.200,00", "7.690,00", "9.880,00"], 2),
        ("IPE-01", "Sofá Ipê", "Módulo de canto", "100 × 100 × 75",
         ["5.980,00", "6.390,00", "7.040,00", "7.510,00", "sob consulta"], 2),
        ("IPE-02", "Sofá Ipê", "Módulo central", "90 × 100 × 75",
         ["4.870,00", "5.200,00", "5.730,00", "6.110,00", "7.860,00"], 2),
        ("IPE-03", "Sofá Ipê", "Módulo chaise", "90 × 160 × 75",
         ["6.640,00", "7.090,00", "7.810,00", "8.340,00", "10.720,00"], 3),
        ("IPE-04", "Sofá Ipê", "Pufe do módulo", "90 × 90 × 42",
         ["2.380,00", "2.540,00", "2.800,00", "2.990,00", "3.840,00"], 3),
        ("PER-01", "Sofá Peroba", "2 lugares", "170 × 90 × 82",
         ["8.640,00", "9.230,00", "10.170,00", "10.860,00", "13.960,00"], 3),
        ("PER-02", "Sofá Peroba", "3 lugares", "210 × 90 × 82",
         ["10.980,00", "11.730,00", "12.920,00", "13.800,00", "17.730,00"], 3),
        ("SEI-01", "Pufe Seixo", "Redondo Ø 50", "50 × 50 × 42",
         ["1.240,00", "1.320,00", "1.460,00", "1.560,00", "2.010,00"], 3),
        ("SEI-02", "Pufe Seixo", "Redondo Ø 70", "70 × 70 × 42",
         ["1.690,00", "1.800,00", "1.990,00", "2.120,00", "2.730,00"], 3),
        ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90",
         ["5.290,00", "5.640,00", "6.180,00", "—", "7.350,00"], 5),
    ]
    for item in estofados:
        linhas += linhas_estofados(*item)

    # Página 4: mesas, cadeiras e aparadores (layout em lista, sem grade)
    pagina4 = [
        ("BAS-180", "Mesa de jantar Basalto", "Freijó", "180 × 90 × 76", "6.850,00"),
        ("BAS-180", "Mesa de jantar Basalto", "Nogueira", "180 × 90 × 76", "7.320,00"),
        ("BAS-180", "Mesa de jantar Basalto", "Laca off-white", "180 × 90 × 76", "6.240,00"),
        ("BAS-220", "Mesa de jantar Basalto", "Freijó", "220 × 100 × 76", "8.190,00"),
        ("BAS-220", "Mesa de jantar Basalto", "Nogueira", "220 × 100 × 76", "8.760,00"),
        ("BAS-220", "Mesa de jantar Basalto", "Laca off-white", "220 × 100 × 76", "7.450,00"),
        ("SAL-01", "Cadeira Sálvia", "Freijó, tecido Grade 1", "48 × 55 × 82", "1.890,00"),
        ("SAL-01", "Cadeira Sálvia", "Freijó, tecido Grade 2", "48 × 55 × 82", "2.040,00"),
        ("SAL-01", "Cadeira Sálvia", "Freijó, couro", "48 × 55 × 82", "2.380,00"),
        ("SAL-01", "Cadeira Sálvia", "Nogueira, tecido Grade 1", "48 × 55 × 82", "1.990,00"),
        ("SAL-01", "Cadeira Sálvia", "Nogueira, tecido Grade 2", "48 × 55 × 82", "2.140,00"),
        ("SAL-01", "Cadeira Sálvia", "Nogueira, couro", "48 × 55 × 82", "2.480,00"),
        ("QUA-45", "Mesa lateral Quartzo", "Mármore branco", "Ø 45 × 55", "2.480,00"),
        ("QUA-45", "Mesa lateral Quartzo", "Mármore Marquina", "Ø 45 × 55", "2.690,00"),
        ("QUA-45", "Mesa lateral Quartzo", "Travertino", "Ø 45 × 55", "2.350"),
        ("ALE-65", "Banqueta Alecrim", "Freijó (promoção até 31/01/2027)", "Assento a 65 cm", "1.390,00"),
        ("ALE-65", "Banqueta Alecrim", "Preto fosco", "Assento a 65 cm", "1.480,00"),
        ("ALE-75", "Banqueta Alecrim", "Freijó", "Assento a 75 cm", "1.720,00"),
        ("ALE-75", "Banqueta Alecrim", "Preto fosco", "Assento a 75 cm", "1.560,00"),
        ("ARD-160", "Aparador Ardósia", "Freijó", "160 × 45 × 80", "5.980,00"),
        ("ARD-160", "Aparador Ardósia", "Nogueira", "160 × 45 × 80", "6.420,00"),
        ("ARD-160", "Aparador Ardósia", "Laca colorida", "160 × 45 × 80", "sob consulta"),
        ("CAL-01", "Mesa de centro Calcário", "Freijó", "100 × 60 × 35", "3.780,00"),
        ("CAL-01", "Mesa de centro Calcário", "Travertino", "100 × 60 × 35", "4.250,00"),
    ]
    for codigo, produto, variacao, medidas, preco in pagina4:
        pagina = 5 if codigo == "CAL-01" else 4
        linhas.append(linha(codigo, produto, variacao, medidas, preco, pagina))
    return linhas


# Correções impressas na página 4: valem sobre os valores das tabelas.
CORRECOES = [
    # (codigo, trecho da variação, novo preço ou None, observação)
    ("CAM-01", "Couro", 7940.00,
     "Correção da página 4 aplicada: couro de R$ 7.490,00 para R$ 7.940,00"),
    ("QUA-45", "Travertino", None,
     "Sai de linha em 31/03/2027 (correção da página 4); pedidos até essa data"),
    ("ALE-65", "Freijó", None,
     "Promoção até 31/01/2027; depois volta a R$ 1.650,00 (correção da página 4)"),
]


def aplicar_correcoes(linhas):
    for codigo, trecho, novo_preco, obs in CORRECOES:
        for item in linhas:
            if item["codigo"] == codigo and trecho in item["variacao"]:
                if novo_preco is not None:
                    item["preco"] = novo_preco
                item["observacao"] = (item["observacao"] + " " + obs).strip()
    return linhas


def validar(linhas):
    """Marca exceções para conferência humana. Não corrige preço sozinho."""
    # Grades devem subir de preço: Grade 1 < 2 < 3 < 4 < Couro.
    por_config = {}
    for item in linhas:
        if "· Grade" in item["variacao"] or item["variacao"].endswith("· Couro"):
            chave = (item["codigo"], item["variacao"].split("·")[0].strip())
            por_config.setdefault(chave, []).append(item)
    for itens in por_config.values():
        precos = [i["preco"] for i in itens if i["preco"] is not None]
        for item in itens:
            if item["preco"] is None:
                continue
            menores = [p for p in precos if p < item["preco"]]
            # Preço muito abaixo do vizinho de grade indica dígito faltando.
            if precos and item["preco"] < 0.5 * max(precos):
                item["observacao"] = (
                    item["observacao"] +
                    " ANOMALIA: preço muito abaixo das outras grades do mesmo "
                    "item, provável dígito faltando na tabela. Confirmar com o "
                    "fornecedor antes de usar."
                ).strip()
    for item in linhas:
        if item["preco"] is None:
            rotulo = ("Indisponível nesta grade" if item["preco_original"] == "—"
                      else "Preço sob consulta no fornecedor")
            item["observacao"] = (item["observacao"] + " " + rotulo + ".").strip()
        elif item["preco"] <= 0:
            item["observacao"] = (item["observacao"] + " Preço inválido.").strip()
    return linhas


def gerar_planilha(linhas, destino):
    wb = Workbook()
    cabecalho = ["Código", "Produto", "Variação", "Medidas (cm)",
                 "Preço (R$)", "Página de origem", "Observação"]
    destaque = PatternFill("solid", fgColor="FFF3CD")

    def preencher(ws, itens):
        ws.append(cabecalho)
        for celula in ws[1]:
            celula.font = Font(bold=True)
        for item in itens:
            ws.append([item["codigo"], item["produto"], item["variacao"],
                       item["medidas_cm"], item["preco"], item["pagina"],
                       item["observacao"]])
            linha_atual = ws.max_row
            ws.cell(row=linha_atual, column=5).number_format = '#,##0.00'
            if item["observacao"]:
                for coluna in range(1, 8):
                    ws.cell(row=linha_atual, column=coluna).fill = destaque
        larguras = [10, 26, 38, 16, 13, 15, 62]
        for i, largura in enumerate(larguras, start=1):
            ws.column_dimensions[get_column_letter(i)].width = largura
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    ws = wb.active
    ws.title = "precos"
    preencher(ws, linhas)

    excecoes = [i for i in linhas if i["observacao"]]
    ws2 = wb.create_sheet("conferencia")
    preencher(ws2, excecoes)

    wb.save(destino)
    return len(linhas), len(excecoes)


def main():
    if "--exemplo" in sys.argv:
        linhas = dados_exemplo()
    elif len(sys.argv) > 1:
        texto = extrair_texto_pdf(sys.argv[1])
        # A normalização por layout/IA entra aqui na operação real.
        # Para o case, o caminho demonstrado é o do PDF de exemplo.
        Path("texto_extraido.txt").write_text(texto, encoding="utf-8")
        print("Texto extraído salvo em texto_extraido.txt "
              f"({len(texto)} caracteres). Rode com --exemplo para gerar "
              "a planilha do case.")
        return
    else:
        print(__doc__)
        return

    linhas = validar(aplicar_correcoes(linhas))
    total, excecoes = gerar_planilha(linhas, "planilha_precos.xlsx")
    print(f"{total} linhas produto/variação/preço geradas; "
          f"{excecoes} marcadas para conferência humana.")
    print(json.dumps([i for i in linhas if "ANOMALIA" in i["observacao"]],
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
