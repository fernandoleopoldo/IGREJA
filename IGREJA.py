import os, sys, importlib.util, locale
from datetime           import datetime
from PyQt5.QtCore       import Qt, QTimer
from PyQt5.QtGui        import QPixmap, QIcon, QFont
from PyQt5.QtWidgets    import (QApplication, QMainWindow, QWidget, QLabel, QPushButton,
                                QVBoxLayout, QHBoxLayout, QMessageBox)


# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LARGURA = 500
ALTURA = 600

MODULOS = {
    "1ª EUCARISTIA": "1EUCARISTIA.py",
    "BATISMO": "BATISMO.py",
    "CASAMENTO": "CASAMENTO.py",
    "CONFISSÕES": "CONFISSOES.py",
    "CRISMA": "CRISMA.py",
    "DIZIMISTAS": "DIZIMISTAS.py",
}


def resource_path(nome_arquivo):
    """Retorna o caminho absoluto de um recurso ao lado deste script."""
    return os.path.join(BASE_DIR, nome_arquivo)


class IgrejaWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.modulos_carregados = {}
        self.janelas_abertas = {}

        self.setWindowTitle("PARÓQUIA NOSSA SENHORA DE FÁTIMA")
        self.setFixedSize(LARGURA, ALTURA)

        caminho_icone = resource_path("Cruz.ico")
        if os.path.isfile(caminho_icone):
            self.setWindowIcon(QIcon(caminho_icone))

        self._montar_interface()
        self._centralizar_janela()
        self._atualizar_informacoes()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._atualizar_relogio)
        self.timer.start(1000)

    # -------------------------------------------------------------------------
    # INTERFACE
    # -------------------------------------------------------------------------

    def _montar_interface(self):
        central = QWidget(self)
        self.setCentralWidget(central)

        self.fundo = QLabel(central)
        self.fundo.setGeometry(0, 0, LARGURA, ALTURA)
        self.fundo.lower()

        imagem_fundo = QPixmap(resource_path("BG.png"))
        if not imagem_fundo.isNull():
            self.fundo.setPixmap(imagem_fundo.scaled(LARGURA, ALTURA, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        else:
            central.setStyleSheet("background-color: white;")

        self.titulo = QLabel("PARÓQUIA\nNOSSA SENHORA DE FÁTIMA", central)
        self.titulo.setGeometry(0, 15, LARGURA, 65)
        self.titulo.setAlignment(Qt.AlignCenter)
        self.titulo.setFont(QFont("Arial Black", 20, QFont.Bold))
        self.titulo.setStyleSheet("color: blue; background: transparent;")

        self.imagem_igreja = QLabel(central)
        self.imagem_igreja.setGeometry(10, 130, 180, 270)
        pixmap_igreja = QPixmap(resource_path("NSDF.png"))
        if not pixmap_igreja.isNull():
            self.imagem_igreja.setPixmap(pixmap_igreja.scaled(180, 270, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.imagem_igreja.setText("Imagem NSDF.png não encontrada")
            self.imagem_igreja.setStyleSheet("color: red; background: transparent;")

        self.botoes = {}
        posicoes = [
            ("1ª EUCARISTIA", 120),
            ("BATISMO", 170),
            ("CASAMENTO", 220),
            ("CONFISSÕES", 270),
            ("CRISMA", 320),
            ("DIZIMISTAS", 370),
        ]

        for texto, y in posicoes:
            botao = QPushButton(texto, central)
            botao.setGeometry(200, y, 220, 35)
            botao.setCursor(Qt.PointingHandCursor)
            botao.setFont(QFont("Arial", 11, QFont.Bold))
            botao.setStyleSheet("""
                QPushButton {background-color: #efefef;
                            color: black;
                            border: 0px solid #999999;
                            border-radius: 3px;}

                QPushButton:hover {background-color: lightgreen;}

                QPushButton:pressed {background-color: #a8dca8;}""")
            
            botao.clicked.connect(lambda checked=False, nome=texto: self.abrir_modulo(nome))
            self.botoes[texto] = botao

        self.saudacao = QLabel(central)
        self.saudacao.setGeometry(0, 485, LARGURA, 30)
        self.saudacao.setAlignment(Qt.AlignCenter)
        self.saudacao.setFont(QFont("Arial", 15, QFont.Bold))
        self.saudacao.setStyleSheet("color: green; background: transparent;")

        self.data = QLabel(central)
        self.data.setGeometry(0, 515, LARGURA, 30)
        self.data.setAlignment(Qt.AlignCenter)
        self.data.setFont(QFont("Arial", 15, QFont.Bold))
        self.data.setStyleSheet("color: black; background: transparent;")

        self.hora = QLabel(central)
        self.hora.setGeometry(0, 545, LARGURA, 30)
        self.hora.setAlignment(Qt.AlignCenter)
        self.hora.setFont(QFont("Arial", 15, QFont.Bold))
        self.hora.setStyleSheet("color: blue; background: transparent;")

    def _centralizar_janela(self):
        tela = QApplication.primaryScreen().availableGeometry()
        x = tela.x() + (tela.width() - LARGURA) // 2
        y = tela.y() + (tela.height() - ALTURA) // 2
        self.move(x, y)

    # -------------------------------------------------------------------------
    # DATA E HORA
    # -------------------------------------------------------------------------

    def _atualizar_informacoes(self):
        hora_atual = datetime.now().hour

        if 5 <= hora_atual < 13:
            texto = "Bom dia"
        elif 13 <= hora_atual < 18:
            texto = "Boa tarde"
        else:
            texto = "Boa noite"

        self.saudacao.setText(texto)
        self._atualizar_data()
        self._atualizar_relogio()

    def _atualizar_data(self):
        agora = datetime.now()

        try:
            locale_anterior = locale.setlocale(locale.LC_TIME)
            locale.setlocale(locale.LC_TIME, "pt_BR.UTF-8")
            texto = agora.strftime("%A, %d de %B de %Y")
            locale.setlocale(locale.LC_TIME, locale_anterior)
        except (locale.Error, TypeError):
            # Alternativa independente da configuração de idioma do sistema.
            dias = ["segunda-feira", "terça-feira", "quarta-feira","quinta-feira", "sexta-feira", "sábado", "domingo"]
            meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho","julho", "agosto", "setembro", "outubro", "novembro","dezembro"]
            texto = (f"{dias[agora.weekday()]}, {agora.day:02d} de "f"{meses[agora.month - 1]} de {agora.year}")

        self.data.setText(texto)

    def _atualizar_relogio(self):
        self.hora.setText(datetime.now().strftime("%H:%M:%S"))

    # -------------------------------------------------------------------------
    # CARREGAMENTO DOS MÓDULOS
    # -------------------------------------------------------------------------

    def abrir_modulo(self, nome):
        arquivo = MODULOS[nome]
        caminho = resource_path(arquivo)

        if not os.path.isfile(caminho):
            QMessageBox.critical(self, "Arquivo não encontrado", f"Não foi possível localizar:\n{caminho}")
            return
        try:
            modulo = self.modulos_carregados.get(arquivo)

            if modulo is None:
                nome_interno = (
                    "modulo_" + os.path.splitext(arquivo)[0]
                    .replace(" ", "_")
                    .replace("-", "_")
                )

                spec = importlib.util.spec_from_file_location(nome_interno, caminho)
                
                if spec is None or spec.loader is None:
                    raise ImportError(f"Não foi possível carregar o módulo {arquivo}")

                modulo = importlib.util.module_from_spec(spec)
                sys.modules[nome_interno] = modulo
                spec.loader.exec_module(modulo)
                self.modulos_carregados[arquivo] = modulo

            janela_existente = self.janelas_abertas.get(arquivo)
            if janela_existente is not None:
                try:
                    janela_existente.show()
                    janela_existente.raise_()
                    janela_existente.activateWindow()
                    return
                except RuntimeError:
                    self.janelas_abertas.pop(arquivo, None)

            janela = self._criar_janela_modulo(modulo)

            if janela is not None:
                self.janelas_abertas[arquivo] = janela
                janela.destroyed.connect(lambda _=None, arq=arquivo: self.janelas_abertas.pop(arq, None))
                janela.show()
                janela.raise_()
                janela.activateWindow()
            else:
                QMessageBox.information(self,
                    "Módulo carregado",
                    f"O arquivo {arquivo} foi importado, mas não foi "
                    "encontrada uma janela para exibir.\n\n"
                    "Crie uma função main() que retorne uma janela PyQt5, "
                    "ou uma classe MainWindow/App que herde de QWidget.")

        except Exception as erro:
            QMessageBox.critical(self, "Erro ao abrir módulo", f"Falha ao abrir {arquivo}:\n\n{erro}")

    @staticmethod
    def _criar_janela_modulo(modulo):
        """Localiza e instancia a janela disponibilizada pelo módulo."""
        if callable(getattr(modulo, "main", None)):
            resultado = modulo.main()
            if isinstance(resultado, QWidget):
                return resultado
            if resultado is not None and callable(
                getattr(resultado, "show", None)
            ):
                return resultado

        for nome_classe in ("MainWindow", "App", "JanelaPrincipal"):
            classe = getattr(modulo, nome_classe, None)
            if isinstance(classe, type):
                instancia = classe()
                if isinstance(instancia, QWidget):
                    return instancia
                if callable(getattr(instancia, "show", None)):
                    return instancia

        return None


def main():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    janela = IgrejaWindow()
    janela.show()

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())