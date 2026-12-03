# Lab 07 — Champion vs. Challenger: avaliação offline antes da promoção

**RMC AI Labs | MLOps na Prática | 29/11/2026**

## Continuidade e finalidade

Labs 03/04: Data Drift e Concept Drift. Lab 05: PSI, MAE, persistência por VM com dados VMware anonimizados. Lab 06: fila HITL e decisões humanas auditáveis. **Lab 07**: comparar o preditor já publicado pelo Lab 05 (Champion) com uma alternativa simples (Challenger = CPU observada no dia anterior da mesma VM), sem treino, promoção, deploy ou modificação VMware.

**Importante:** o Challenger é uma *baseline de persistência*, não um novo modelo treinado. A conclusão de superioridade só pode ser escrita após rodar o script nos dados existentes. A separação é retrospectiva e não demonstra ganho de produção nem significância estatística. O Lab 05 gerou `pred_cpu` usando treino anterior ao período de avaliação.

## Dados necessários

- `../monitoramento_janelas_reais/evidencias_reais/metricas_vm_dia.csv` (Lab 05, já versionado)
- `../aprovacao_humana_lab06/evidencias/fila_investigacao.csv` (opcional: execute Lab 06 localmente primeiro para marcar os casos HITL; não inventa decisões)

O script não altera esses arquivos. Não duplica nem injeta anomalias. A análise usa um corte a partir de **22/05/2026**, de modo que o Challenger tenha observações anteriores e um mesmo par de previsões e alvos; cada par exige exatamente **um dia calendário** entre registros da mesma VM, para impedir usar observação desatualizada. O corte é didático e pode ser alterado explicitamente. O MAE é expresso em pontos percentuais de CPU.

## Windows (PowerShell)

Abra o clone oficial em seu caminho real, por exemplo:

```powershell
cd "$HOME\PythonProjects\LAB_POSTS\mlops\rmc-mlops-mini"
git status
# Atualize com git pull --ff-only origin main somente se não houver conflitos locais.
conda activate mlops-mini
cd posts\champion_challenger_lab07
python -m pip install .
python executar_lab07.py
python -m unittest -v test_lab07
```

## macOS Intel Monterey (Terminal)

```bash
cd ~/PythonProjects/mlops_mini
git status
# Se estiver limpo e sincronizado, git pull --ff-only origin main.
conda activate mlops-mini
cd posts/champion_challenger_lab07
python -m pip install .
python executar_lab07.py
python -m unittest -v test_lab07
```

## Linux / WSL Ubuntu (Terminal)

```bash
cd ~/PythonProjects/LAB_POSTS/mlops/rmc-mlops-mini
git status
# Se seguro, git pull --ff-only origin main.
conda activate mlops-mini
cd posts/champion_challenger_lab07
python -m pip install .
python executar_lab07.py
python -m unittest -v test_lab07
```

No VS Code, selecione o kernel **mlops-mini** e use **Run All** em `Laboratorio_07_Champion_Challenger.ipynb`. O notebook chama o mesmo script; não duplica lógica.

## Como interpretar

- `resumo_comparacao.json`: métricas observadas, contagens e sem promoção.
- `predicoes_pareadas.csv`: observado, Champion, Challenger e dois erros, linha a linha.
- `comparacao_por_vm.csv`: médias por VM e, se a fila HITL estiver disponível, vínculo com casos sinalizados.
- `comparacao_mae.png`: comparação visual da média dos erros no mesmo conjunto de linhas.

Se MAE do Challenger for menor, isso **não implica** que devemos substituí-lo automaticamente. É uma única janela histórica; verificar subgrupos, vazamento, estabilidade temporal, custo, segurança e obter aprovação humana antes de qualquer experimento de deploy.

## Reprodutibilidade e divulgação

Os testes unitários usam dados mínimos **fictícios**, separados das evidências reais. **Não publicar números de ganho como se fossem resultados VMware antes de executar e conferir os artefatos.** O GitHub continua fonte oficial. Nunca dar `git add .` ou modificar pastas anteriores para publicar o Lab 07.

## Publicação restrita ao Lab 07 (após teste completo)

```bash
cd ~/PythonProjects/LAB_POSTS/mlops/rmc-mlops-mini
git status
git add posts/champion_challenger_lab07/README.md posts/champion_challenger_lab07/pyproject.toml
git add posts/champion_challenger_lab07/executar_lab07.py posts/champion_challenger_lab07/test_lab07.py
git add posts/champion_challenger_lab07/Laboratorio_07_Champion_Challenger.ipynb posts/champion_challenger_lab07/.gitignore
git diff --cached --name-only
git diff --cached --check
git commit -m "feat: adiciona lab 07 champion challenger offline com dados VMware"
git push origin main
```
