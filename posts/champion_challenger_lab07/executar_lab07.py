"""Lab 07: comparação retrospectiva entre Champion e candidato de persistência.
Leitura das predições existentes no Lab 05; não altera ou promove modelos.
"""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
DEFAULT_INPUT=HERE.parent/'monitoramento_janelas_reais'/'evidencias_reais'/'metricas_vm_dia.csv'
DEFAULT_QUEUE=HERE.parent/'aprovacao_humana_lab06'/'evidencias'/'fila_investigacao.csv'
OUT=HERE/'evidencias'
REQUIRED={'cluster','vm','date','cpu_observada','pred_cpu'}

def comparar(arquivo=DEFAULT_INPUT, saida=OUT, data_inicio='2026-05-22', fila_path=DEFAULT_QUEUE):
    """Challenger: CPU do dia calendário anterior da MESMA VM, sem olhar o futuro.
    Datas separadas exatamente por 1 dia; avalia ambos no mesmo conjunto pareado.
    """
    arquivo=Path(arquivo); saida=Path(saida)
    if not arquivo.exists(): raise FileNotFoundError(f'Dados do Lab 05 não encontrados: {arquivo}')
    df=pd.read_csv(arquivo, dtype={'cluster':'string','vm':'string'},parse_dates=['date'])
    missing=REQUIRED-set(df.columns)
    if missing: raise ValueError(f'Colunas ausentes: {sorted(missing)}')
    if df.empty or df['date'].isna().any(): raise ValueError('Datas inválidas ou sem linhas')
    if df.duplicated(['cluster','vm','date']).any(): raise ValueError('Datas duplicadas por VM')
    for c in ['cpu_observada','pred_cpu']:
        df[c]=pd.to_numeric(df[c],errors='coerce')
    df=df.dropna(subset=['cpu_observada','pred_cpu']).sort_values(['cluster','vm','date']).copy()
    grupo=df.groupby(['cluster','vm'],dropna=False)
    df['cpu_anterior']=grupo['cpu_observada'].shift(1)
    df['data_anterior']=grupo['date'].shift(1)
    df['delta_dias']=(df['date']-df['data_anterior']).dt.days
    pares=df.loc[df['date'].ge(pd.Timestamp(data_inicio)) & df['delta_dias'].eq(1) & df['cpu_anterior'].notna()].copy()
    if pares.empty: raise ValueError('Sem pares válidos após o corte: não avaliar')
    pares['erro_champion_pp']=(pares['cpu_observada']-pares['pred_cpu']).abs()
    pares['erro_challenger_pp']=(pares['cpu_observada']-pares['cpu_anterior']).abs()
    mae_champ=float(pares['erro_champion_pp'].mean()); mae_chall=float(pares['erro_challenger_pp'].mean())
    delta=mae_chall-mae_champ
    por_vm=(pares.groupby(['cluster','vm'],as_index=False)
            .agg(observacoes=('date','size'),mae_champion_pp=('erro_champion_pp','mean'),mae_challenger_pp=('erro_challenger_pp','mean')))
    por_vm['delta_mae_pp']=por_vm['mae_challenger_pp']-por_vm['mae_champion_pp']
    por_vm=por_vm.sort_values('delta_mae_pp')
    pendentes=None
    fila_path=Path(fila_path)
    if fila_path.is_file():
        fila=pd.read_csv(fila_path,dtype={'cluster':'string','vm':'string'})
        if {'cluster','vm'}.issubset(fila.columns):
            pares_ids=fila[['cluster','vm']].drop_duplicates().assign(na_fila_hitl=True)
            por_vm=por_vm.merge(pares_ids,on=['cluster','vm'],how='left')
            por_vm['na_fila_hitl']=por_vm['na_fila_hitl'].fillna(False).astype(bool)
            pendentes=int(por_vm['na_fila_hitl'].sum())
    # Gate didático conservador; nenhum ganho estatisticamente demonstrado, nenhuma promoção.
    resumo={'fonte':'Lab 05: metricas_vm_dia.csv','origem':'medições VMware anonimizadas, predições do Lab 05',
      'data_inicio':str(pd.Timestamp(data_inicio).date()),'data_fim':str(pares['date'].max().date()),
      'n_pares':int(len(pares)),'n_vms':int(pares[['cluster','vm']].drop_duplicates().shape[0]),
      'mae_champion_pp':round(mae_champ,4),'mae_challenger_persistencia_pp':round(mae_chall,4),
      'delta_mae_challenger_menos_champion_pp':round(delta,4),
      'melhora_ou_igual_mae':bool(delta<=0),
      'vms_na_fila_hitl_com_pares':pendentes,
      'status':'ANALISE_OFFLINE_SEM_PROMOCAO', 'acoes_executadas':0,
      'observacao':'Challenger é baseline de persistência, não modelo novo. Avaliação retrospectiva pareada; não é validação de produção. A base de Lab 05 já é parte do período de avaliação.'}
    saida.mkdir(parents=True,exist_ok=True)
    pares[['cluster','vm','date','cpu_observada','pred_cpu','cpu_anterior','erro_champion_pp','erro_challenger_pp']].to_csv(saida/'predicoes_pareadas.csv',index=False)
    por_vm.to_csv(saida/'comparacao_por_vm.csv',index=False)
    (saida/'resumo_comparacao.json').write_text(json.dumps(resumo,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(8,5))
    vals=[mae_champ,mae_chall]
    bars=ax.bar(['Champion (Lab 05)','Challenger (última CPU)'],vals)
    for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+max(vals)*.02,f'{v:.3f} pp',ha='center')
    ax.set_ylim(0,max(vals)*1.22 if max(vals)>0 else 1)
    ax.set_ylabel('MAE (pontos percentuais)')
    ax.set_title('Comparação retrospectiva pareada — Lab 07')
    fig.tight_layout();fig.savefig(saida/'comparacao_mae.png',dpi=160);plt.close(fig)
    return pares,por_vm,resumo

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--entrada',type=Path,default=DEFAULT_INPUT)
    p.add_argument('--saida',type=Path,default=OUT)
    p.add_argument('--inicio',default='2026-05-22')
    p.add_argument('--fila',type=Path,default=DEFAULT_QUEUE)
    args=p.parse_args()
    _,_,resumo=comparar(args.entrada,args.saida,args.inicio,args.fila)
    print(json.dumps(resumo,ensure_ascii=False,indent=2))
    print('Nenhum modelo foi retreinado, promovido ou implantado.')
