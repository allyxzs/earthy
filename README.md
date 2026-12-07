<div align="center">
  <img src="assets/earthy-logo.png" width="110" alt="Logo Earthy: planeta azul e verde com uma folha">
  <h1>Earthy</h1>
  <p><strong>Pequenos encontros. Um planeta inteiro.</strong><br>Seu diário pessoal para registrar a natureza ao redor.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-8dbd8e?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/Tkinter-desktop-274d40?style=for-the-badge" alt="Aplicativo desktop Tkinter">
    <img src="https://img.shields.io/badge/SQLite-local-f1cd79?style=for-the-badge" alt="Banco local SQLite">
    <img src="https://img.shields.io/badge/licença-MIT-8bc8c0?style=for-the-badge" alt="Licença MIT">
  </p>
</div>

<p align="center"><img src="assets/earthy-preview.png" alt="Prévia do caderno de campo Earthy" width="100%"></p>

## A natureza está mais perto do que parece

O **Earthy** transforma uma caminhada, uma visita ao parque ou um instante à beira d'água em um caderno de campo pessoal. Registre plantas, animais, fungos, água, clima e paisagens; anote o habitat e o lugar; e acompanhe os encontros que fazem parte da sua relação com o planeta.

<p align="center"><img src="assets/earthy-record-form.png" alt="Tela para registrar uma observação no Earthy" width="80%"></p>

<p align="center"><img src="assets/earthy-demo.gif" alt="Demonstração animada do formulário de observação Earthy" width="70%"></p>

## Um diário para o mundo vivo

| Recurso | Como funciona |
| --- | --- |
| Registro de campo | Salva nome ou descrição, categoria, habitat, data, local e notas. |
| Coordenadas opcionais | Anota latitude e longitude quando você quiser guardar um ponto de referência. |
| Pulso do lugar | Resume o total de registros, nomes diferentes e habitats observados. |
| Busca e filtros | Encontra observações por nome, categoria, habitat, lugar ou texto das notas. |
| Exportação CSV | Leva o caderno para uma planilha quando você quiser. |
| Armazenamento local | O diário usa SQLite no seu computador; o app não envia dados para serviços externos. |

## Comece seu caderno

Requer **Python 3.10 ou superior** e Tkinter. O Earthy usa apenas a biblioteca padrão do Python.

```bash
python main.py
```

No Linux, instale o pacote `python3-tk` se Tkinter não estiver presente na sua instalação do Python. No Windows, você também pode iniciar com `run.bat`; no macOS ou Linux, use `./run.sh`.

O caderno é criado em `~/.earthy/observations.sqlite3`. A primeira abertura começa vazia. Para adicionar um encontro, use **Nova observação**; selecione uma linha para editar ou remover, ou use **Exportar CSV** para criar uma cópia da coleção.

## Por que Python

Python com Tkinter e SQLite oferece uma experiência desktop simples e multiplataforma, com acesso local e persistência confiável, sem exigir servidor, conta ou dependências externas para começar.

## A família Sunny

Earthy faz parte da família de projetos de [@allyxzs](https://github.com/allyxzs), criada para ajudar você a explorar, organizar e cuidar do que importa.

<div align="center"><sub>🌱 Observe com atenção. A Terra sempre tem algo novo.</sub></div>

<sub>As imagens da prévia usam registros fictícios apenas para ilustrar a interface.</sub>
