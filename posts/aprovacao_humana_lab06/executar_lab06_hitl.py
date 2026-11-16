"""Lab 06: triagem HITL baseada nas evidências do Lab 05.
Somente leitura das métricas; decisões são registros locais e NÃO disparam ações.
"""
from pathlib import Path
import argparse
import json
from datetime import datetime, timezone
import pandas as pd

HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE.parent / "monitoramento_janelas_reais" / "evidencias_reais" / "metricas_vm_dia.csv"
DEFAULT_OUTPUT = HERE / "evidencias" / "fila_investigacao.csv"
REQUIRED = {"cluster", "vm", "date", "MAE7_VM", "dias_consecutivos", "decisao"}


def gerar_fila(arquivo=DEFAULT_INPUT, saida=DEFAULT_OUTPUT):
    arquivo, saida = Path(arquivo), Path(saida)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Faltam evidências do Lab 05: {arquivo}")
    df = pd.read_csv(arquivo, dtype={"vm":"string","cluster":"string","decisao":"string"}, parse_dates=["date"])
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Colunas ausentes no CSV de entrada: {sorted(missing)}")
    if df.empty or df["date"].isna().any():
        raise ValueError("Histórico vazio ou datas inválidas")
    # Uma observação por VM em cada data. Remover duplicatas sem investigação seria arriscado.
    if df.duplicated(["cluster","vm","date"]).any():
        raise ValueError("Registros duplicados por cluster/VM/data")
    ultimo_dia = df["date"].max()
    atuais = df.loc[df["date"].eq(ultimo_dia)].copy()
    # Aproveita a classificação de persistência calculada pelo Lab 05; não a reinventa.
    casos = atuais.loc[atuais["decisao"].str.upper().eq("INVESTIGAR").fillna(False)].copy()
    casos["MAE7_VM"] = pd.to_numeric(casos["MAE7_VM"], errors="coerce")
    casos["dias_consecutivos"] = pd.to_numeric(casos["dias_consecutivos"], errors="coerce")
    if casos["MAE7_VM"].isna().any():
        raise ValueError("Alguns casos INVESTIGAR não apresentam MAE7_VM numérico")
    casos = casos.sort_values(["MAE7_VM","vm"], ascending=[False,True])
    fila = pd.DataFrame({
        "caso_id": [f"HITL06-{i:03d}" for i in range(1, len(casos)+1)],
        "cluster": casos["cluster"].astype(str).to_numpy(),
        "vm": casos["vm"].astype(str).to_numpy(),
        "data_alerta": casos["date"].dt.strftime("%Y-%m-%d").to_numpy(),
        "mae7_vm_pp": casos["MAE7_VM"].round(4).to_numpy(),
        "dias_consecutivos": casos["dias_consecutivos"].to_numpy(),
        "motivo": ["Alerta persistente oriundo do Lab 05"] * len(casos),
        "status_revisao": ["PENDENTE"] * len(casos),
    })
    saida.parent.mkdir(parents=True,exist_ok=True)
    fila.to_csv(saida,index=False)
    resumo = {"data_corte":ultimo_dia.strftime("%Y-%m-%d"), "vms_alertadas":int(len(fila)),
              "casos_pendentes":int(len(fila)), "origem":str(arquivo),
              "regra":"decisao == INVESTIGAR na última data do Lab 05", "acoes_executadas":0}
    (saida.parent/"resumo_fila.json").write_text(json.dumps(resumo,indent=2,ensure_ascii=False),encoding="utf-8")
    return fila, resumo


def registrar_revisao(caso_id, revisor, decisao, justificativa, fila_path=DEFAULT_OUTPUT, registro_path=None):
    """Registra revisão sem executar retreinamento, mudança de VM ou ação externa."""
    permissoes={"INVESTIGAR_COLETA", "ACOMPANHAR", "PROPOR_VALIDACAO_MODELO", "DESCARTAR_COM_JUSTIFICATIVA"}
    if decisao not in permissoes: raise ValueError(f"Decisão inválida. Opções: {sorted(permissoes)}")
    if not all(isinstance(v,str) and v.strip() for v in (caso_id,revisor,justificativa)):
        raise ValueError("caso_id, revisor e justificativa devem ser preenchidos")
    fila_path=Path(fila_path)
    fila=pd.read_csv(fila_path, dtype={"caso_id":"string"})
    if int(fila["caso_id"].eq(caso_id).sum()) != 1: raise ValueError("Caso inexistente ou duplicado")
    caso=fila.loc[fila["caso_id"].eq(caso_id)].iloc[0]
    registro_path=Path(registro_path) if registro_path else fila_path.parent / "revisoes_humanas.jsonl"
    registro_path.parent.mkdir(parents=True,exist_ok=True)
    registro={"timestamp_utc":datetime.now(timezone.utc).isoformat(), "caso_id":caso_id,
              "vm":str(caso["vm"]),"cluster":str(caso["cluster"]),"revisor":revisor.strip(),
              "decisao":decisao,"justificativa":justificativa.strip(),
              "acao_executada":False,"tipo":"registro de decisão; nenhuma execução automática"}
    # Registro em append: decisões anteriores permanecem auditáveis.
    with registro_path.open("a",encoding="utf-8") as f: f.write(json.dumps(registro,ensure_ascii=False)+"\n")
    return registro


def main():
    p=argparse.ArgumentParser(description="Lab 06 HITL — fila de revisão humana")
    p.add_argument("--entrada",type=Path,default=DEFAULT_INPUT)
    p.add_argument("--saida",type=Path,default=DEFAULT_OUTPUT)
    args=p.parse_args()
    fila,resumo=gerar_fila(args.entrada,args.saida)
    print(json.dumps(resumo,ensure_ascii=False,indent=2))
    print("\nCasos prioritários (máximo 10):")
    print(fila.head(10).to_string(index=False))
    print("\nNenhuma alteração de infraestrutura ou modelo foi realizada.")

if __name__ == "__main__": main()
