# ⛪ Sistema de Gerenciamento Paroquial

Aplicação desktop desenvolvida em **Python e PySide6** para centralizar e facilitar o gerenciamento da **Paróquia Nossa Senhora de Fátima**.

O sistema funciona com uma interface principal (Launcher), reunindo diferentes módulos paroquiais em uma única aplicação, permitindo abrir cada funcionalidade de maneira independente, sem precisar executar os arquivos Python manualmente.

---

## 📋 Funcionalidades

- **Interface centralizada:** acesso aos diferentes módulos através de uma única janela.
- **Carregamento dinâmico:** os módulos Python são importados em tempo de execução, sem necessidade de gerar executáveis individuais.
- **Gerenciamento de janelas:** evita a abertura de múltiplas instâncias do mesmo módulo.
- **Data e hora em tempo real:** exibição automática da data, horário e saudação conforme o período do dia.
- **Interface gráfica:** desenvolvida com PySide6.
- **Recursos visuais:** utilização de imagens de fundo, identificação da paróquia e ícone personalizado.
- **Tratamento de erros:** mensagens informativas para arquivos ausentes ou falhas durante o carregamento dos módulos.

## 🧩 Módulos disponíveis

A aplicação principal disponibiliza acesso aos seguintes módulos:

| Módulo | Arquivo |
|---|---|
| 1ª Eucaristia | `1EUCARISTIA.py` |
| Batismo | `BATISMO.py` |
| Casamento | `CASAMENTO.py` |
| Confissões | `CONFISSOES.py` |
| Crisma | `CRISMA.py` |
| Dizimistas | `DIZIMISTAS.py` |

Cada módulo possui seu próprio arquivo Python e é carregado conforme a necessidade do usuário.

## 🖥️ Interface principal

A janela inicial apresenta:

- Identificação da Paróquia Nossa Senhora de Fátima.
- Imagem institucional.
- Botões de acesso aos módulos.
- Saudação automática (Bom dia, Boa tarde ou Boa noite).
- Data atual em português.
- Relógio digital atualizado a cada segundo.

## 📁 Estrutura do projeto

Os arquivos devem permanecer organizados no mesmo diretório:

```text
PROJETO_IGREJA/
│
├── IGREJA.py
│
├── 1EUCARISTIA.py
├── BATISMO.py
├── CASAMENTO.py
├── CONFISSOES.py
├── CRISMA.py
├── DIZIMISTAS.py
│
├── BG.png
├── NSDF.png
├── Cruz.ico
│
└── README.md
```

**Descrição dos arquivos:**

| Arquivo | Descrição |
|---|---|
| `IGREJA.py` | Aplicação principal e gerenciador dos módulos. |
| `BG.png` | Imagem de fundo da interface. |
| `NSDF.png` | Imagem institucional da paróquia. |
| `Cruz.ico` | Ícone da aplicação. |
| Demais `.py` | Módulos independentes do sistema. |

## ⚙️ Requisitos

- Python 3.x
- PySide6
- Sistema operacional Windows ou Linux.

### Dependências

Instale o PySide6 utilizando o pip:

```bash
pip install PySide6
```

Os demais módulos poderão possuir dependências próprias, que deverão ser instaladas conforme suas necessidades.

## 🚀 Instalação e execução

**1. Clone o repositório:**

```bash
git clone URL_DO_REPOSITORIO
```

**2. Acesse o diretório:**

```bash
cd PROJETO_IGREJA
```

**3. Instale as dependências:**

```bash
pip install PySide6
```

**4. Execute a aplicação:**

```bash
python IGREJA.py
```

A janela principal será inicializada e os módulos estarão disponíveis para utilização.

## 🔧 Funcionamento do carregamento dinâmico

Um dos principais recursos da aplicação é o carregamento dos módulos diretamente pelo Python, utilizando:

```python
importlib.util.spec_from_file_location()
```

Esse mecanismo permite importar arquivos `.py` em tempo de execução, sem precisar executar cada módulo por meio de subprocessos ou gerar arquivos `.exe` individuais.

O sistema também mantém um controle dos módulos já carregados e das janelas abertas.

### Compatibilidade dos módulos

Para que um módulo possa ser aberto pela aplicação principal, ele deve disponibilizar uma das seguintes estruturas:

**Opção 1 – Função `main()`:**

```python
def main():
    janela = MainWindow()
    return janela
```

**Opção 2 – Classe de janela:**

```python
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
```

Também são reconhecidas as classes:

- `MainWindow`
- `App`
- `JanelaPrincipal`

As classes devem disponibilizar uma janela compatível com QWidget ou um objeto que ofereça o método `show()`.

## ➕ Adicionando novos módulos

Para adicionar uma nova funcionalidade:

1. Desenvolva o novo módulo em um arquivo `.py`.
2. Salve o arquivo no mesmo diretório de `IGREJA.py`.
3. Adicione a identificação e o nome do arquivo ao dicionário `MODULOS`.
4. Inclua o botão correspondente na lista `posicoes` dentro de `_montar_interface()`.

Exemplo:

```python
MODULOS = {
    "SECRETARIA": "SECRETARIA.py",
}
```

Depois de incluído na configuração e na interface, o novo módulo poderá ser carregado pela aplicação principal.

## 🛠️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem de programação. |
| PySide6 | Desenvolvimento da interface gráfica. |
| importlib | Importação dinâmica dos módulos. |
| datetime | Controle de data e horário. |
| locale | Formatação da data conforme o idioma. |
| os / sys | Gerenciamento de arquivos, caminhos e execução. |
| QTimer | Atualização automática do relógio. |

## 📌 Observações

- Os arquivos dos módulos devem estar disponíveis no diretório da aplicação.
- As imagens institucionais são recursos externos e devem acompanhar o projeto.
- Cada módulo é responsável por suas próprias funcionalidades e dependências.
- O carregamento dinâmico elimina a necessidade de gerar executáveis individuais para os módulos.
- A aplicação principal mantém o gerenciamento das janelas abertas.

---

## 📄 Licença

Projeto desenvolvido para utilização no gerenciamento das atividades da **Paróquia Nossa Senhora de Fátima**.

A definição de licença de distribuição e utilização deverá ser estabelecida pelo responsável pelo projeto.
