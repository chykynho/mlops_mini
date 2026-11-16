import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from executar_lab06_hitl import gerar_fila, registrar_revisao

class TestHITL(unittest.TestCase):
    def test_fila_e_registro_sem_acao(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); entrada=d/'metricas.csv'; saida=d/'fila.csv'
            pd.DataFrame([
                {'cluster':'orion','vm':'vm001','date':'2026-06-10','MAE7_VM':4.5,'dias_consecutivos':3,'decisao':'INVESTIGAR'},
                {'cluster':'orion','vm':'vm002','date':'2026-06-10','MAE7_VM':0.5,'dias_consecutivos':0,'decisao':'NORMAL'},
                {'cluster':'orion','vm':'vm003','date':'2026-06-09','MAE7_VM':8.0,'dias_consecutivos':4,'decisao':'INVESTIGAR'},
            ]).to_csv(entrada,index=False)
            fila,resumo=gerar_fila(entrada,saida)
            self.assertEqual(len(fila),1)
            self.assertEqual(fila.iloc[0]['vm'],'vm001')
            self.assertEqual(resumo['acoes_executadas'],0)
            self.assertEqual(fila.iloc[0]['status_revisao'],'PENDENTE')
            reg=registrar_revisao(str(fila.iloc[0]['caso_id']),'revisor_teste','ACOMPANHAR','Aguardar nova janela',saida,d/'revisoes.jsonl')
            self.assertFalse(reg['acao_executada'])
            self.assertEqual(len((d/'revisoes.jsonl').read_text().splitlines()),1)
    def test_rejeita_aprovacao_automatica(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); fila=d/'fila.csv'
            pd.DataFrame([{'caso_id':'HITL06-001','vm':'vm001','cluster':'orion'}]).to_csv(fila,index=False)
            with self.assertRaises(ValueError):
                registrar_revisao('HITL06-001','analista','RETREINAR_AGORA','sem evidencias',fila,d/'a.jsonl')
if __name__=='__main__': unittest.main()
