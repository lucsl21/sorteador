# Sorteio Encontro Pharmic

Aplicativo Streamlit para sorteio de brindes sem repetição de ganhadores, com apresentação em telão e faixa de empresas doadoras abaixo do resultado.

## Executar localmente

```powershell
python -m pip install -r requirements.txt
python -m streamlit run sorteador.py
```

Recolha a barra lateral durante a apresentação no telão. O título e o ganhador usam fontes grandes que se ajustam à largura disponível; os controles permanecem menores. A faixa de logos fica no fluxo da página, abaixo do sorteio, e quebra em linhas quando necessário, sem sobrepor o resultado.

## Incluir as empresas doadoras

Para manter as logos na aplicação publicada, coloque os arquivos em `assets/patrocinadores/` e envie-os junto com o código para o repositório conectado ao Streamlit. Aceita PNG, JPG e WebP, até 5 MB por imagem. A faixa exibe somente as imagens, sem nomes ou legendas. Use os arquivos oficiais das empresas; fundos transparentes são exibidos sobre cartões brancos, sem distorcer a proporção da logo.

Também é possível enviar várias imagens em **Empresas doadoras → Adicionar logos**, na barra lateral. Esses envios duram somente a sessão atual e não alteram o repositório. Um envio com o mesmo nome de um arquivo do projeto substitui sua exibição nessa sessão. Arquivos inválidos são ignorados com um aviso na barra lateral.

A logo da Pharmic mantém a URL usada originalmente. Para evitar essa dependência durante o evento, coloque uma cópia oficial em `assets/pharmic.webp`; o aplicativo dará preferência a ela.

## Participantes e resultados

Envie um CSV com os nomes na primeira coluna. Aceita UTF-8 e Windows-1252, vírgula, ponto e vírgula ou tabulação, com ou sem cabeçalho `Nome`. A lista é carregada imediatamente. Linhas vazias são descartadas. Nomes repetidos são identificados sem distinguir maiúsculas de minúsculas e após normalizar espaços. Para pessoas com o mesmo nome, acrescente a matrícula ao nome na primeira coluna.

Cada clique em **Sortear nome** ou **Próximo sorteio** mostra uma roleta colorida, sem nomes, que gira e desacelera durante quatro segundos. Ao parar, a roleta desaparece e o ganhador aparece em destaque. O participante é escolhido aleatoriamente entre os restantes, sem repetição; a roleta é apenas a animação de apresentação.

Clique em **Limpar e carregar nova lista** para apagar os participantes e o resultado e importar outro CSV (inclusive o mesmo arquivo). As logos permanecem entre as rodadas. Não há exportação nem histórico. Os dados ficam somente na sessão do navegador: mantenha a mesma aba aberta durante a rodada, pois recarregar a página ou reiniciar o servidor pode apagar a sessão.

## Atualizar o aplicativo publicado

O ponto de entrada continua sendo `sorteador.py`. Envie também `sorteador_utils.py`, `requirements.txt` e a pasta de imagens para a branch configurada no Streamlit Community Cloud. Atualizações nessa branch são refletidas na publicação automaticamente. Evite atualizar durante um sorteio em andamento.

Esta alteração local não publica nada por si só. Para um ambiente reproduzível, fixe as versões exatas das dependências após validar na versão de Python configurada no Cloud.

## Verificação

```powershell
python -m unittest discover -s tests -v
```
