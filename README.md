<div align="center">
  <img src="assets/earthy-logo.png" width="110" alt="Logo Earthy: planeta azul e verde com uma folha">
  <h1>Earthy 2.0 🌱</h1>
  <p><strong>Pequenos encontros. Um planeta inteiro.</strong><br>Um diário pessoal para observar, lembrar e redescobrir a natureza.</p>
  <p><img src="https://img.shields.io/badge/Python-3.10%2B-8dbd8e?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"> <img src="https://img.shields.io/badge/Tkinter-desktop-274d40?style=for-the-badge" alt="Tkinter"> <img src="https://img.shields.io/badge/SQLite-local-f1cd79?style=for-the-badge" alt="SQLite"> <img src="https://img.shields.io/badge/versão-2.0.0-8bc8c0?style=for-the-badge" alt="Versão 2.0.0"></p>
</div>

![Prévia ilustrativa do caderno de campo Earthy](assets/earthy-preview.png)

O **Earthy** ajuda você a registrar plantas, animais, fungos, água, clima e paisagens encontrados pelo caminho. Cada observação pode ter data, habitat, lugar, coordenadas e notas. Tudo fica guardado no seu próprio computador.

## O que chegou na atualização 2.0

| Novidade | O que você pode fazer |
| --- | --- |
| **Atlas de encontros** | Ver em uma grade latitude/longitude todos os registros com coordenadas e clicar em cada ponto para ler os detalhes. |
| **Descobertas** | Ver a quantidade de favoritos, registros por mês e habitats mais visitados. |
| **Favoritos** | Marcar observações com uma estrela e filtrar o caderno para mostrar apenas as favoritas. |
| **Backup JSON** | Salvar observações completas, incluindo coordenadas, notas e favoritos, em um arquivo portátil. |
| **Restauração JSON** | Importar registros de um backup 2.0, ignorando os que já existem sem apagar o caderno atual. |
| **Banco preparado** | Migração automática da coluna de favoritos e índices para datas e categorias. |

### Atlas e descobertas

![Prévia ilustrativa do atlas de coordenadas](assets/earthy-atlas-v2.svg)

![Prévia ilustrativa das descobertas por mês e habitat](assets/earthy-discoveries-v2.svg)

O atlas usa uma **projeção esquemática** de latitude e longitude com grade de coordenadas; ele não desenha costas, estradas nem mapas cartográficos. Uma observação só aparece ali quando latitude e longitude foram informadas juntas.

### Registro de campo

![Prévia ilustrativa do formulário de observação](assets/earthy-record-form.png)

![GIF ilustrativo do formulário de observação Earthy](assets/earthy-demo.gif)

## O diário em detalhes

- **Registros:** nome ou descrição, categoria, habitat, data, local, latitude/longitude opcionais e notas.
- **Busca:** consulta nome, habitat, lugar e notas; o filtro por categoria pode ser combinado com “Só favoritos”.
- **Pulso do lugar:** total de registros, nomes diferentes, habitats e categorias mais observadas.
- **CSV:** exporta a coleção completa para planilhas.
- **JSON:** faz backup completo e restaura dados entre computadores com validação prévia.
- **Armazenamento local:** usa SQLite e não exige conta nem servidor.

## Comece seu caderno

Requer **Python 3.10 ou superior** com Tkinter. O projeto usa apenas a biblioteca padrão do Python.

```bash
python main.py
```

No Linux, talvez seja necessário instalar `python3-tk`. No Windows, `run.bat` também inicia o programa; no macOS e Linux, use `./run.sh`. O banco fica em `~/.earthy/observations.sqlite3` e é criado na primeira abertura.

### Fluxo de uso

1. Clique em **Nova observação** e registre o que encontrou.
2. Se informar coordenadas, abra **Atlas** para localizar o ponto na grade.
3. Selecione uma linha e use **♡ Favorito** para destacá-la; combine os filtros conforme quiser.
4. Abra **Descobertas** para acompanhar meses e habitats.
5. Use **Backup JSON** para guardar uma cópia completa e **Restaurar JSON** para acrescentar registros de outro caderno.

## Seus dados na atualização

Ao abrir a versão 2.0, o Earthy adiciona a coluna `is_favorite` ao banco existente, com valor inicial `0` para os registros antigos. A migração preserva as observações já salvas. O backup JSON usa `format: earthy-backup` e `version: 2`; arquivos incompatíveis ou com dados inválidos são recusados antes da importação.

A restauração **mescla** o backup ao caderno atual e ignora registros idênticos. O arquivo pode ter no máximo 10 MB e 50.000 observações. O CSV permanece disponível para compartilhar com planilhas; use JSON quando quiser preservar todos os campos do Earthy, inclusive favoritos.

## Estrutura do projeto

```text
main.py          interface Tkinter, SQLite, atlas e descobertas
earthy_tools.py  validação, exportação e importação de backups JSON
assets/          logo e demonstrações visuais
run.sh / run.bat atalhos para iniciar o app
```

## Privacidade e limitações

O Earthy não envia registros para serviços externos. O mapa é uma visualização local de coordenadas, sem mapas base ou geocodificação. O banco SQLite não é sincronizado automaticamente entre computadores; transfira um backup JSON quando quiser levar seu caderno para outra máquina.

Distribuído sob licença [MIT](LICENSE).

<div align="center"><sub>🌱 Observe com atenção. A Terra sempre tem algo novo.</sub></div>

<sub>As prévias do README usam registros fictícios para ilustrar a interface.</sub>
