import unittest
import tempfile
from pathlib import Path
import pandas as pd
from executar_lab07 import comparar

class TestLab07(unittest.TestCase):
    def test_sem_vazamento_e_erro_pareado(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta=Path(tmp)
            csv=pasta/'dados.csv'
            pd.DataFrame([
                {'cluster':'c','vm':'a','date':'2026-05-20','cpu_observada':10,'pred_cpu':9},
                {'cluster':'c','vm':'a','date':'2026-05-21','cpu_observada':12,'pred_cpu':11},
                {'cluster':'c','vm':'a','date':'2026-05-22','cpu_observada':14,'pred_cpu':13},
                {'cluster':'c','vm':'a','date':'2026-05-24','cpu_observada':90,'pred_cpu':90},
                {'cluster':'c','vm':'a','date':'2026-05-25','cpu_observada':91,'pred_cpu':90},
            ]).to_csv(csv,index=False)
            pares,_,res=comparar(csv,pasta/'out','2026-05-22',pasta/'inexistente.csv')
            self.assertEqual(len(pares),2)
            self.assertEqual(pares['cpu_anterior'].tolist(),[12.0,90.0])
            self.assertAlmostEqual(res['mae_champion_pp'],1)
            self.assertAlmostEqual(res['mae_challenger_persistencia_pp'],1.5)
            self.assertEqual(res['acoes_executadas'],0)
    def test_duplicados_falham(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); csv=p/'x.csv'
            pd.DataFrame([{'cluster':'c','vm':'a','date':'2026-05-22','cpu_observada':1,'pred_cpu':2}]*2).to_csv(csv,index=False)
            with self.assertRaises(ValueError): comparar(csv,p/'out')

if __name__=='__main__': unittest.main()
