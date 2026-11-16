# Lab 06 — Human-in-the-Loop (HITL) na operação MLOps

**RMC AI Labs · 11/11/2026**

## O que aprenderemos

A partir das **decisões de investigação calculadas pelo Lab 05 com dados históricos reais anonimizados**, construir uma fila priorizada e um fluxo auditável de **revisão humana**. Não há retreinamento, deploy, alteração VMware nem APIs externas.

O script **não injeta anomalias** e não altera a regra do Lab 05: seleciona somente registros `decisao == INVESTIGAR` na última data do CSV real e os ordena pelo MAE de 7 dias. Os 22 casos são o resultado histórico do Lab 05, sujeito a recálculo quando seus arquivos forem modificados.

## Estrutura

- `executar_lab06_hitl.py`: leitura do Lab 05, validação, geração de fila e registro de decisões;
- `Laboratorio_06_HITL_Decisao_Humana.ipynb`: passo a passo didático e visualizações;
- `test_lab06.py`: testes com fixtures controladas (os **testes** criam dados mínimos sintéticos apenas para verificar as regras);
- `evidencias/`: saídas geradas pela execução; não misturar teste de software com medições reais.

## Pré-requisitos

Use o clone oficial `https://github.com/chykynho/mlops_mini`. O arquivo abaixo deve existir:

`posts/monitoramento_janelas_reais/evidencias_reais/metricas_vm_dia.csv`

**Nunca extraia o ZIP sobre o README raiz nem substitua os Labs 02–05.** Copie **somente** a pasta `posts/aprovacao_humana_lab06` para dentro de `posts/` no clone. A pasta `publicacao/` do ZIP contém materiais para redes sociais e pode permanecer fora do Git.

## Windows — PowerShell

```powershell
cd "$HOME\PythonProjects\LAB_POSTS\mlops\rmc-mlops-mini"
git status
# Se o projeto estiver limpo e a branch sincronizada:
git pull --ff-only origin main
cd posts\aprovacao_humana_lab06
conda activate mlops-mini
python -m pip install .
python executar_lab06_hitl.py
python -m unittest -v test_lab06
```

Se o repositório estiver em outra pasta, ajuste somente o `cd`. No VS Code, abra `Laboratorio_06_HITL_Decisao_Humana.ipynb`, selecione o kernel `mlops-mini` e use **Run All**.

## macOS — Terminal

```bash
cd ~/PythonProjects/mlops_mini
git status
# Atualize somente se não houver trabalho local a preservar:
git pull --ff-only origin main
cd posts/aprovacao_humana_lab06
conda activate mlops-mini
python -m pip install .
python executar_lab06_hitl.py
python -m unittest -v test_lab06
```

No macOS, o GitHub é a fonte de verdade; **não envie commits antigos do Mac**. Ajuste o clone local sem sobrescrever arquivos que devam ser preservados.

## Linux / WSL Ubuntu — Terminal

```bash
cd ~/PythonProjects/LAB_POSTS/mlops/rmc-mlops-mini
git status
# Se a branch estiver pronta para atualização:
git pull --ff-only origin main
cd posts/aprovacao_humana_lab06
conda activate mlops-mini
python -m pip install .
python executar_lab06_hitl.py
python -m unittest -v test_lab06
```

A atualização Git não é necessária caso o Lab 06 seja criado apenas localmente sobre o Lab 05 já atualizado; execute `git pull` somente quando estiver seguro de que não há alterações locais conflitantes.

## Resultado esperado

- `evidencias/fila_investigacao.csv`: uma linha por VM classificada como `INVESTIGAR` na última data, ordenada por MAE móvel;
- `evidencias/resumo_fila.json`: quantidade e data de referência, com `acoes_executadas: 0`;
- `evidencias/ranking_fila_hitl.png`: gráfico após executar notebook;
- `evidencias/revisoes_humanas.jsonl`: criado **apenas quando um analista registrar voluntariamente uma revisão real**.

## Regra de governança

`PROPOR_VALIDACAO_MODELO` **não é aprovação de retreinamento**. É encaminhamento para análise adicional. Toda modificação em modelo ou VM permanece fora do escopo e precisa de aprovação e procedimento específicos. Não declare decisões humanas já tomadas se ainda não ocorreram.

## Publicação segura no GitHub

Execute na raiz do clone **após validar**:

```bash
git status
git add posts/aprovacao_humana_lab06/README.md
git add posts/aprovacao_humana_lab06/pyproject.toml
git add posts/aprovacao_humana_lab06/executar_lab06_hitl.py
git add posts/aprovacao_humana_lab06/Laboratorio_06_HITL_Decisao_Humana.ipynb
git add posts/aprovacao_humana_lab06/test_lab06.py
git add posts/aprovacao_humana_lab06/.gitignore
git diff --cached --name-only
git diff --cached --check
git commit -m "feat: adiciona lab 06 HITL para alertas MLOps"
git push origin main
```

Não inclua as modificações locais pendentes do Lab 02, `publicacao/` ou arquivos ZIP sem revisão. **Não publique logs de decisão humana reais com identificadores pessoais**.
