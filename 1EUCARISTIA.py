"""
1ª EUCARISTIA - versão PyQt5 integrada ao IGREJA_PyQt5.py

Integração:
    from 1EUCARISTIA import main
    janela = main()
    janela.show()

O módulo NÃO cria QApplication e NÃO chama app.exec_().
A QApplication pertence ao IGREJA_PyQt5.py.

Credenciais:
    Coloque o JSON da conta de serviço em service_account.json,
    na mesma pasta deste arquivo. Não incorpore chaves privadas ao código.
"""

import os
import sys
import importlib.util
import webbrowser
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap, QFont
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QComboBox, QCheckBox,
    QGroupBox, QMessageBox, QGridLayout, QHBoxLayout, QVBoxLayout,
    QApplication, QFrame
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CREDENCIAIS = os.path.join(BASE_DIR, "IGREJA.json")

SCOPES_SHEETS = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]
SCOPES_DRIVE = ["https://www.googleapis.com/auth/drive"]
SCOPES_DOCS = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive",
]

PASTA_PLANILHA_PESQUISA = "1WfNz_s-qr7gR7bAE3RFoqhqyV8Jv50an"
PASTA_PLANILHA_CADASTRO = "1JviEQPu_I0-4jE6gGMFMWgoSX82jOIl4"
DOCUMENTO_MODELO_ID = "1-siYS7pxj9jfmiT9si17hjDi0i8ghcEl5nRrKQfZ1kE"
PASTA_CERTIDOES_ID = "1d4DCnbXuyzVBk9_OBDmLebyxwycIOWkL"

MESES = [
    "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO",
    "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"
]
MESES_NUM = {mes: f"{i:02d}" for i, mes in enumerate(MESES, 1)}
MESES_NOME = {valor: chave for chave, valor in MESES_NUM.items()}


def resource_path(nome):
    return os.path.join(BASE_DIR, nome)


def obter_credenciais(scopes):
    if not os.path.isfile(ARQUIVO_CREDENCIAIS):
        raise FileNotFoundError(
            "Arquivo service_account.json não encontrado.\n"
            "Coloque o JSON da conta de serviço na mesma pasta do programa."
        )
    return Credentials.from_service_account_file(
        ARQUIVO_CREDENCIAIS, scopes=scopes
    )


def obter_planilha(nome, pasta_id, scopes=SCOPES_SHEETS):
    credenciais = obter_credenciais(scopes)
    cliente = gspread.authorize(credenciais)
    return cliente.open(title=nome, folder_id=pasta_id).get_worksheet(0)


class EucaristiaWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.copia_documento = None
        self.setWindowTitle("1ª EUCARISTIA")
        self.setFixedSize(800, 600)

        icone = resource_path("Cruz.ico")
        if os.path.isfile(icone):
            self.setWindowIcon(QIcon(icone))

        self._montar_interface()
        self._centralizar()

    # ------------------------------------------------------------------
    # Interface
    # ------------------------------------------------------------------

    def _montar_interface(self):
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(12, 8, 12, 8)
        raiz.setSpacing(5)

        titulo_paroquia = QLabel("PARÓQUIA NOSSA SENHORA DE FÁTIMA")
        titulo_paroquia.setAlignment(Qt.AlignCenter)
        titulo_paroquia.setFont(QFont("Verdana", 15, QFont.Bold))
        titulo_paroquia.setStyleSheet("color: blue;")
        raiz.addWidget(titulo_paroquia)

        titulo = QLabel("1ª EUCARISTIA")
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setFont(QFont("Verdana", 14, QFont.Bold))
        raiz.addWidget(titulo)

        topo = QHBoxLayout()
        imagem = QLabel()
        imagem.setFixedSize(105, 150)
        pixmap = QPixmap(resource_path("NSDF.png"))
        if not pixmap.isNull():
            imagem.setPixmap(pixmap.scaled(
                105, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))
        imagem.setAlignment(Qt.AlignCenter)
        topo.addWidget(imagem, 0, Qt.AlignTop)

        lado_direito = QVBoxLayout()
        grupo_pesquisa = QGroupBox("PESQUISAR")
        pesquisa_layout = QHBoxLayout(grupo_pesquisa)
        pesquisa_layout.addWidget(QLabel("CPF:"))

        self.buscar = QLineEdit()
        self.buscar.setPlaceholderText("Digite o CPF (com ou sem pontuação)")
        self.buscar.returnPressed.connect(self.pesquisar_cadastro)
        pesquisa_layout.addWidget(self.buscar, 1)

        self.bt_pesquisar = QPushButton("PESQUISAR")
        self.bt_pesquisar.clicked.connect(self.pesquisar_cadastro)
        pesquisa_layout.addWidget(self.bt_pesquisar)
        lado_direito.addWidget(grupo_pesquisa)
        lado_direito.addStretch()
        topo.addLayout(lado_direito, 1)
        raiz.addLayout(topo)

        formulario = QGroupBox("FORMULÁRIO DE CADASTRO")
        grid = QGridLayout(formulario)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)

        self.nome = self._campo(grid, "NOME:", 0, 0, 42)
        self.rg = self._campo(grid, "RG:", 0, 1, 16)
        self.cpf = self._campo(grid, "CPF:", 0, 2, 16)

        nascimento_box = QGroupBox("DATA DE NASCIMENTO:")
        nascimento_layout = QHBoxLayout(nascimento_box)
        nascimento_layout.setContentsMargins(5, 5, 5, 5)

        self.dia_nascimento = QComboBox()
        self.dia_nascimento.addItems([""] + [f"{i:02d}" for i in range(1, 32)])
        self.mes_nascimento = QComboBox()
        self.mes_nascimento.addItems([""] + MESES)
        self.ano_nascimento = QComboBox()
        ano_atual = datetime.now().year
        self.ano_nascimento.addItems(
            [""] + [str(i) for i in range(1960, ano_atual + 1)]
        )
        nascimento_layout.addWidget(self.dia_nascimento)
        nascimento_layout.addWidget(self.mes_nascimento)
        nascimento_layout.addWidget(self.ano_nascimento)
        grid.addWidget(nascimento_box, 0, 3)

        self.nome_mae = self._campo(grid, "NOME DA MÃE:", 1, 0, 42)
        self.nome_pai = self._campo(grid, "NOME DO PAI:", 1, 1, 42, 3)

        self.nome_pad_mad = self._campo(
            grid, "NOME DO PADRINHO/MADRINHA:", 2, 0, 42
        )
        self.rg_pad_mad = self._campo(grid, "RG:", 2, 1, 16)
        self.cpf_pad_mad = self._campo(grid, "CPF:", 2, 2, 16)

        documentos = QGroupBox("DOCUMENTAÇÃO")
        docs_grid = QGridLayout(documentos)
        docs_grid.addWidget(QLabel("LOCALIZAÇÃO:"), 0, 0)
        self.localizacao = QLineEdit()
        docs_grid.addWidget(self.localizacao, 0, 1, 1, 3)

        self.doc_rg = QCheckBox("RG")
        self.doc_cpf = QCheckBox("CPF")
        self.doc_nascimento = QCheckBox("CERTIDÃO DE NASCIMENTO")
        self.doc_batismo = QCheckBox("CERTIDÃO DE BATISMO")

        for coluna, checkbox in enumerate([
            self.doc_rg, self.doc_cpf, self.doc_nascimento, self.doc_batismo
        ]):
            docs_grid.addWidget(checkbox, 1, coluna)

        grid.addWidget(documentos, 3, 0, 1, 4)
        raiz.addWidget(formulario)

        botoes = QHBoxLayout()
        self.bt_cadastrar = QPushButton("CADASTRAR")
        self.bt_cadastrar.clicked.connect(self.cadastrar)
        self.bt_atualizar = QPushButton("ATUALIZAR")
        self.bt_atualizar.clicked.connect(self.atualizar_cadastro)
        self.bt_excluir = QPushButton("EXCLUIR")
        self.bt_excluir.clicked.connect(self.excluir_cadastro)
        self.bt_imprimir = QPushButton("IMPRIMIR EUCARISTIA")
        self.bt_imprimir.clicked.connect(self.imprimir_eucaristia)
        self.bt_relatorio = QPushButton("CRIAR RELATÓRIO")
        self.bt_relatorio.clicked.connect(self.abrir_relatorio)

        for botao in (
            self.bt_cadastrar, self.bt_atualizar, self.bt_excluir,
            self.bt_imprimir, self.bt_relatorio
        ):
            botao.setMinimumHeight(34)
            botoes.addWidget(botao)

        raiz.addStretch()
        raiz.addLayout(botoes)

        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                margin-top: 7px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 3px;
            }
            QPushButton {
                padding: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: lightgreen;
            }
        """)

        self.inputs = [
            self.nome, self.rg, self.cpf, self.nome_mae, self.nome_pai,
            self.nome_pad_mad, self.rg_pad_mad, self.cpf_pad_mad,
            self.localizacao
        ]
        for indice, campo in enumerate(self.inputs):
            campo.returnPressed.connect(
                lambda i=indice: self._proximo_campo(i)
            )

    def _campo(self, layout, titulo, linha, coluna, largura, colspan=1):
        grupo = QGroupBox(titulo)
        caixa = QVBoxLayout(grupo)
        caixa.setContentsMargins(5, 5, 5, 5)
        campo = QLineEdit()
        campo.setMinimumWidth(largura * 7)
        caixa.addWidget(campo)
        layout.addWidget(grupo, linha, coluna, 1, colspan)
        return campo

    def _centralizar(self):
        tela = QApplication.primaryScreen().availableGeometry()
        self.move(
            tela.x() + (tela.width() - self.width()) // 2,
            tela.y() + (tela.height() - self.height()) // 2
        )

    def _proximo_campo(self, indice):
        if indice + 1 < len(self.inputs):
            self.inputs[indice + 1].setFocus()
        elif indice == 2:
            self.bt_cadastrar.setFocus()

    # ------------------------------------------------------------------
    # Dados e mensagens
    # ------------------------------------------------------------------

    @staticmethod
    def _texto(campo):
        return campo.text().strip().upper()

    def _nascimento(self):
        dia = self.dia_nascimento.currentText()
        mes = self.mes_nascimento.currentText()
        ano = self.ano_nascimento.currentText()
        if not dia and not mes and not ano:
            return ""
        if not (dia and mes and ano):
            raise ValueError("Preencha dia, mês e ano do nascimento.")
        return f"{dia}/{MESES_NUM[mes]}/{ano}"

    def _documentos(self):
        return [
            "OK" if self.doc_rg.isChecked() else "PENDENTE",
            "OK" if self.doc_cpf.isChecked() else "PENDENTE",
            "OK" if self.doc_nascimento.isChecked() else "PENDENTE",
            "OK" if self.doc_batismo.isChecked() else "PENDENTE",
        ]

    def _dados_formulario(self):
        return [
            self._texto(self.nome),
            self._texto(self.rg),
            self._texto(self.cpf),
            self._nascimento(),
            self._texto(self.nome_mae),
            self._texto(self.nome_pai),
            self._texto(self.nome_pad_mad),
            self._texto(self.rg_pad_mad),
            self._texto(self.cpf_pad_mad),
            self._texto(self.localizacao),
            *self._documentos(),
        ]

    def _limpar_campos(self):
        for campo in [
            self.buscar, self.nome, self.rg, self.cpf, self.nome_mae,
            self.nome_pai, self.nome_pad_mad, self.rg_pad_mad,
            self.cpf_pad_mad, self.localizacao
        ]:
            campo.clear()

        for combo in [
            self.dia_nascimento, self.mes_nascimento, self.ano_nascimento
        ]:
            combo.setCurrentIndex(0)

        for checkbox in [
            self.doc_rg, self.doc_cpf, self.doc_nascimento, self.doc_batismo
        ]:
            checkbox.setChecked(False)

    def _preencher_formulario(self, registro):
        self._limpar_campos()
        self.nome.setText(str(registro.get("NOME", "")))
        self.rg.setText(str(registro.get("RG", "")))
        self.cpf.setText(str(registro.get("CPF", "")))
        self.nome_mae.setText(str(registro.get("NOME DA MAE", "")))
        self.nome_pai.setText(str(registro.get("NOME DO PAI", "")))
        self.nome_pad_mad.setText(str(registro.get("PADRINHO / MADRINHA", "")))
        self.localizacao.setText(str(registro.get("LOCALIZACAO DOS DOCS", "")))

        nascimento = str(registro.get("NASCIMENTO", "")).strip()
        if nascimento:
            try:
                dia, mes, ano = nascimento.split("/")
                self.dia_nascimento.setCurrentText(dia)
                self.mes_nascimento.setCurrentText(MESES_NOME.get(mes, ""))
                self.ano_nascimento.setCurrentText(ano)
            except ValueError:
                pass

        campos_documentos = [
            ("DOC RG", self.doc_rg),
            ("DOC CPF", self.doc_cpf),
            ("CERTIDAO NASCIMENTO DOC", self.doc_nascimento),
            ("CERTIDAO BATISMO DOC", self.doc_batismo),
        ]
        for chave, checkbox in campos_documentos:
            checkbox.setChecked(
                str(registro.get(chave, "")).upper() != "PENDENTE"
            )

    def _erro(self, titulo, erro):
        QMessageBox.critical(self, titulo, str(erro))

    # ------------------------------------------------------------------
    # Google Sheets - operações preservadas do script original
    # ------------------------------------------------------------------

    def pesquisar_cadastro(self):
        pesquisa = self._texto(self.buscar)
        if not pesquisa:
            QMessageBox.warning(
                self, "EUCARISTIA", "Informe o CPF para pesquisar."
            )
            return

        try:
            planilha = obter_planilha(
                "EUCARISTIA", PASTA_PLANILHA_PESQUISA
            )
            registros = planilha.get_all_records()
            # Compara somente os números, aceitando CPF com ou sem pontuação.
            cpf_pesquisa = "".join(caractere for caractere in pesquisa if caractere.isdigit())
            if not cpf_pesquisa:
                QMessageBox.warning(
                    self, "EUCARISTIA", "Informe um CPF válido para pesquisar."
                )
                return

            resultados = [
                registro for registro in registros
                if "".join(
                    caractere
                    for caractere in str(registro.get("CPF", ""))
                    if caractere.isdigit()
                ) == cpf_pesquisa
            ]

            if not resultados:
                QMessageBox.information(
                    self, "EUCARISTIA",
                    "NENHUM REGISTRO ENCONTRADO COM OS DADOS INFORMADOS!"
                )
                return

            if len(resultados) > 1:
                QMessageBox.information(
                    self, "EUCARISTIA",
                    "FOI ENCONTRADO MAIS DE UM CADASTRO COM ESSE CPF.\n\n"
                    "VERIFIQUE OS DADOS NA PLANILHA."
                )
                return

            self._preencher_formulario(resultados[0])

        except Exception as erro:
            self._erro("Erro na pesquisa", erro)

    def cadastrar(self):
        try:
            dados = self._dados_formulario()
            nome, rg = dados[0], dados[1]
            if not nome or not rg:
                QMessageBox.warning(
                    self, "EUCARISTIA", "NOME e RG são obrigatórios."
                )
                return

            planilha = obter_planilha(
                "EUCARISTIA", PASTA_PLANILHA_CADASTRO
            )
            registros = planilha.get_all_records()

            if any(str(r.get("RG", "")).strip() == rg for r in registros):
                QMessageBox.warning(
                    self, "EUCARISTIA",
                    "Já existe um cadastro com este RG!"
                )
                return

            if any(
                str(r.get("NOME", "")).strip().upper() == nome
                for r in registros
            ):
                QMessageBox.warning(
                    self, "EUCARISTIA",
                    "Já existe um cadastro com este nome!"
                )
                return

            planilha.append_row(dados)
            QMessageBox.information(
                self, "EUCARISTIA", "CADASTRO REALIZADO COM SUCESSO!"
            )

        except Exception as erro:
            self._erro("Erro ao cadastrar", erro)

    def excluir_cadastro(self):
        rg = self._texto(self.rg)
        if not rg:
            QMessageBox.warning(
                self, "EUCARISTIA", "Informe o RG para excluir."
            )
            return

        resposta = QMessageBox.question(
            self, "Confirmar exclusão",
            f"Confirma a exclusão do cadastro RG {rg}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if resposta != QMessageBox.Yes:
            return

        try:
            planilha = obter_planilha(
                "EUCARISTIA", PASTA_PLANILHA_PESQUISA
            )
            registros = planilha.get_all_records()
            linha = next(
                (
                    i for i, registro in enumerate(registros, start=2)
                    if str(registro.get("RG", "")).strip() == rg
                ),
                None
            )

            if linha is None:
                QMessageBox.warning(
                    self, "EUCARISTIA",
                    "Cadastro não encontrado para excluir!"
                )
                return

            planilha.delete_rows(linha)
            QMessageBox.information(
                self, "EUCARISTIA",
                f"Cadastro com RG {rg} excluído com sucesso!"
            )
            self._limpar_campos()

        except Exception as erro:
            self._erro("Erro ao excluir", erro)

    def atualizar_cadastro(self):
        try:
            dados = self._dados_formulario()
            rg = dados[1]
            if not rg:
                QMessageBox.warning(
                    self, "EUCARISTIA", "Informe o RG para atualizar."
                )
                return

            planilha = obter_planilha(
                "EUCARISTIA", PASTA_PLANILHA_PESQUISA
            )
            registros = planilha.get_all_records()
            linha = next(
                (
                    i for i, registro in enumerate(registros, start=2)
                    if str(registro.get("RG", "")).strip() == rg
                ),
                None
            )

            if linha is None:
                QMessageBox.warning(
                    self, "EUCARISTIA",
                    "Cadastro não encontrado para o RG!"
                )
                return

            planilha.update(
                f"A{linha}:N{linha}", [dados], value_input_option="USER_ENTERED"
            )
            QMessageBox.information(
                self, "EUCARISTIA", "Cadastro atualizado com sucesso!"
            )

        except Exception as erro:
            self._erro("Erro ao atualizar", erro)

    # ------------------------------------------------------------------
    # Google Docs - impressão do documento
    # ------------------------------------------------------------------

    def _copiar_documento(self):
        credenciais = obter_credenciais(SCOPES_DRIVE)
        drive = build("drive", "v3", credentials=credenciais)

        novo_nome = f"EUCARISTIA - {self._texto(self.nome)}"
        query = (
            f"name='{novo_nome}' and "
            f"'{PASTA_CERTIDOES_ID}' in parents and trashed=false"
        )
        existentes = drive.files().list(
            q=query, fields="files(id)"
        ).execute().get("files", [])

        for arquivo in existentes:
            drive.files().delete(fileId=arquivo["id"]).execute()

        metadata = {
            "name": novo_nome,
            "mimeType": "application/vnd.google-apps.document",
            "parents": [PASTA_CERTIDOES_ID],
        }
        self.copia_documento = drive.files().copy(
            fileId=DOCUMENTO_MODELO_ID, body=metadata
        ).execute()
        return self.copia_documento["id"]

    def imprimir_eucaristia(self):
        try:
            nascimento = self._nascimento()
            if not self._texto(self.nome):
                QMessageBox.warning(
                    self, "EUCARISTIA", "Informe o nome da pessoa."
                )
                return

            documento_id = self._copiar_documento()
            credenciais = obter_credenciais(SCOPES_DOCS)
            docs = build("docs", "v1", credentials=credenciais)

            agora = datetime.now()
            try:
                import locale
                locale_anterior = locale.setlocale(locale.LC_TIME)
                locale.setlocale(locale.LC_TIME, "pt_BR.UTF-8")
                mes_atual = agora.strftime("%B")
                locale.setlocale(locale.LC_TIME, locale_anterior)
            except Exception:
                mes_atual = MESES[agora.month - 1].lower()

            substituicoes = {
                "CHAVE_DATA": nascimento,
                "CHAVE_LOCAL": "Rua Manuel de Oliveira Falcão, 90 - Vila das Belezas",
                "CHAVE_CELEBRANTE": "Pe Vinicius Henrique Maciel",
                "CHAVE_PAROQUIA": "Paróquia Nossa Senhora de Fátima",
                "CHAVE_NOME": self._texto(self.nome),
                "CHAVE_NASCIMENTO": nascimento,
                "CHAVE_PAI": self._texto(self.nome_pai),
                "CHAVE_MAE": self._texto(self.nome_mae),
                "CHAVE_PADRINHO": "PADRINHO ESCOLHIDO",
                "CHAVE_LIVRO": "A",
                "CHAVE_FOLHA": "10",
                "CHAVE_NUMERO": "1",
                "CHAVE_DAT_ATUAL": agora.strftime("%d/%m/%Y"),
                "CHAVE_DIA": agora.strftime("%d"),
                "CHAVE_MES": mes_atual,
                "CHAVE_ANO": agora.strftime("%Y"),
            }

            requisicoes = [
                {
                    "replaceAllText": {
                        "containsText": {
                            "text": chave,
                            "matchCase": True
                        },
                        "replaceText": valor,
                    }
                }
                for chave, valor in substituicoes.items()
            ]

            docs.documents().batchUpdate(
                documentId=documento_id,
                body={"requests": requisicoes}
            ).execute()

            webbrowser.open(
                f"https://docs.google.com/document/d/{documento_id}/edit"
            )

        except Exception as erro:
            self._erro("Erro ao imprimir Eucaristia", erro)

    # ------------------------------------------------------------------
    # Relatório: importação no mesmo processo, sem subprocess
    # ------------------------------------------------------------------

    def abrir_relatorio(self):
        arquivo = resource_path("TABELA FILTRADA.py")
        if not os.path.isfile(arquivo):
            QMessageBox.warning(
                self, "Relatório",
                f"Arquivo não encontrado:\n{arquivo}"
            )
            return

        try:
            nome_modulo = "tabela_filtrada_eucaristia"
            modulo = sys.modules.get(nome_modulo)

            if modulo is None:
                spec = importlib.util.spec_from_file_location(
                    nome_modulo, arquivo
                )
                if spec is None or spec.loader is None:
                    raise ImportError("Não foi possível carregar o relatório.")
                modulo = importlib.util.module_from_spec(spec)
                sys.modules[nome_modulo] = modulo
                spec.loader.exec_module(modulo)

            funcao_main = getattr(modulo, "main", None)
            if not callable(funcao_main):
                raise RuntimeError(
                    "O arquivo TABELA FILTRADA.py precisa disponibilizar "
                    "uma função main() que retorne a janela PyQt5."
                )

            janela = funcao_main()
            if janela is None or not callable(getattr(janela, "show", None)):
                raise RuntimeError(
                    "A função main() do relatório deve retornar sua janela."
                )

            self._janela_relatorio = janela
            janela.show()
            janela.raise_()
            janela.activateWindow()

        except Exception as erro:
            self._erro("Erro ao abrir relatório", erro)


def main():
    """
    Ponto de entrada chamado pelo IGREJA_PyQt5.py.
    Retorna a janela sem iniciar outro event loop.
    """
    return EucaristiaWindow()


if __name__ == "__main__":
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    janela = main()
    janela.show()
    sys.exit(app.exec_())