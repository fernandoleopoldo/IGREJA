############################################################
#################### FINALIZADO OK ####################
############################################################


import os, sys, locale, webbrowser
import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
from tkinter import ttk
from googleapiclient.discovery import build
from google.oauth2 import service_account
from datetime import datetime
import datetime
from dateutil import parser
import pytz


locale.setlocale(locale.LC_TIME, 'portuguese')

def resource_path(relative_path):
    ### Obtém o caminho absoluto para um recurso, levando em conta se estamos em um executável
    try:
        # PyInstaller cria um atributo especial para o caminho do executável
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def verificar_eventos_no_intervalo(service, start_time, end_time):
    # Formatar as datas para o formato correto com o fuso horário
    start_time_str = start_time.astimezone(pytz.timezone('America/Sao_Paulo')).isoformat()  # Convertendo para fuso horário correto
    end_time_str = end_time.astimezone(pytz.timezone('America/Sao_Paulo')).isoformat()     # Convertendo para fuso horário correto
    
    events_result = service.events().list(
        calendarId='fernandosoaresleopoldo@gmail.com',
        timeMin=start_time_str,  # Usando o horário formatado corretamente
        timeMax=end_time_str,    # Usando o horário formatado corretamente
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    eventos = events_result.get('items', [])
    return eventos

def cadastrar_uncao():
    
    meses = {
    "JANEIRO": "01",
    "FEVEREIRO": "02",
    "MARÇO": "03",
    "ABRIL": "04",
    "MAIO": "05",
    "JUNHO": "06",
    "JULHO": "07",
    "AGOSTO": "08",
    "SETEMBRO": "09",
    "OUTUBRO": "10",
    "NOVEMBRO": "11",
    "DEZEMBRO": "12",
    }
    
    # Configurações   
    filename = resource_path('SFXC.json')
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    # Autenticação
    creds = service_account.Credentials.from_service_account_file(filename, scopes=SCOPES)
    service = build('calendar', 'v3', credentials=creds)

    hora = HORA.get()
    minuto = MINUTO.get()
    ano = int(ano_confissao.get())
    mes = int(meses[mes_confissao.get().upper()])
    dia = int(dia_confissão.get())

    timezone = pytz.timezone('America/Sao_Paulo')

    # Criação do horário de início e término do evento
    event_start = datetime.datetime(ano, mes, dia, int(hora), int(minuto))
    event_end = event_start + datetime.timedelta(hours=1)

    # Tornar o datetime local timezone-aware
    event_start = timezone.localize(event_start)  # Torna o horário local ciente de seu fuso horário
    event_end = timezone.localize(event_end)      # Torna o horário de término ciente do fuso horário

    # Verifica se já existe um evento nesse horário
    evento_existente = verificar_eventos_no_intervalo(service, event_start, event_end)

    # Se houver eventos que colidem com o novo evento
    if evento_existente:
    
    # Acessando o primeiro evento e isolando o horário de término
        for evento in evento_existente:
            end_time = evento['end']['dateTime']  # Extrai o horário de término
            # Converter o horário de término para datetime e formatar
            end_time_obj = datetime.datetime.strptime(end_time, "%Y-%m-%dT%H:%M:%S%z")
            hora_disponivel = end_time_obj.strftime("%H:%M")

            messagebox.showinfo("SFXC - UNÇÃO DOS ENFERMOS",
                                f"Já existe um compromisso marcado para esse horário!\n\nPróximo horário disponível: {hora_disponivel}")
        
    else:
        # Definindo o evento
        event = {
            'summary': 'UNÇÃO DE ENFERMO',
            'location': f'{LOCAL.get().upper().strip()}',
            'description': f'{NOME.get().upper().strip()}',
            'start': {
                'dateTime': event_start.isoformat(),
                'timeZone': 'America/Sao_Paulo',
            },
            'end': {
                'dateTime': event_end.isoformat(),
                'timeZone': 'America/Sao_Paulo',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }

        # Adiciona o evento
        calendar_id = 'fernandosoaresleopoldo@gmail.com'
        event_result = service.events().insert(calendarId=calendar_id, body=event).execute()

        def abrir_mensagem():
            # Criando uma nova janela para o link clicável
            mensagem_ok = tk.Tk()

            ######################################### TAMANHO DA JANELA ###############################################
            LARGURA = 350
            ALTURA = 100

            ############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
            LARGURA_SCREEN = mensagem_ok.winfo_screenwidth()
            ALTURA_SCREEN = mensagem_ok.winfo_screenheight()
            POSX = LARGURA_SCREEN/2 - LARGURA/2
            POSY = ALTURA_SCREEN/2 - ALTURA/2

            mensagem_ok.title("SFXC - UNÇÃO DOS ENFERMOS")
            mensagem_ok.resizable(False, False)
            mensagem_ok.maxsize(LARGURA, ALTURA)
            mensagem_ok.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')

            # Criando um label que irá abrir o link ao ser clicado
            label = tk.Label(mensagem_ok, text="PRONTINHO VISITA PARA UNÇÃO MARCADA!!!\n\nClique aqui para verificar...", font=['Arial', '10', 'bold' ], cursor="hand2")
            label.pack(padx=20, pady=20)

            # Associando a função que abre o link ao clique
            label.bind("<Button-1>", lambda e: abrir_link())

            mensagem_ok.mainloop()

        def abrir_link():
            link = event_result.get('htmlLink')  # Recuperando o link do evento
            webbrowser.open(link)  # Abrindo o link no navegador

        abrir_mensagem()

def pesquisar():
    global g_event_id

    pesquisa = NOME.get().upper().strip()

    try:
        meses = {
        "01": "JANEIRO",
        "02": "FEVEREIRO",
        "03": "MARÇO",
        "04": "ABRIL",
        "05": "MAIO",
        "06": "JUNHO",
        "07": "JULHO",
        "08": "AGOSTO",
        "09": "SETEMBRO",
        "10": "OUTUBRO",
        "11": "NOVEMBRO",
        "12": "DEZEMBRO"
        }

        # Configurações
        filename = resource_path('SFXC.json')
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        # Autenticação
        creds = service_account.Credentials.from_service_account_file(filename, scopes=SCOPES)
        service = build('calendar', 'v3', credentials=creds)

        # Definir o intervalo de tempo para os eventos (por exemplo, eventos futuros)
        now = datetime.datetime.now().isoformat() + 'Z'  # 'Z' indica UTC time

        if pesquisa == '':
            messagebox.showwarning("SFXC - UNÇÃO DOS ENFERMOS", "INFORME O NOME!!!")
            return

        # Pesquisar eventos usando o parâmetro 'q' para o nome
        events_result = service.events().list(
            calendarId='fernandosoaresleopoldo@gmail.com',  # Usando o calendário principal do usuário
            timeMin=now,
            q = pesquisa,  # Buscar pelo nome ou parte do nome do evento
            maxResults=10,  # Limitar a quantidade de resultados
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])

        if not events:
            messagebox.showerror("SFXC - UNÇÃO DOS ENFERMOS", f"NENHUM HORÁRIO MARCADO PARA {pesquisa}...")
            return
        else:
            # Atribuindo o ID do primeiro evento encontrado
            g_event_id = events[0]['id']  # Obtém o ID do primeiro evento

            start = events[0]['start'].get('dateTime', events[0]['start'].get('date'))

            NOME.delete(0, 'end')
            NOME.insert(0, events[0]['description'])

            LOCAL.delete(0, 'end')
            LOCAL.insert(0, events[0]['location'])

            data_str = start
            if data_str:
                # Para eventos de data completa (sem hora), processa a data
                try:
                    # O formato da data para o Google Calendar é 'YYYY-MM-DD', mas você pode precisar ajustar para o seu formato
                    ano, mes, dia = data_str.split('T')[0].split('-')
                    dia_confissão.set(dia)
                    mes_confissao.set(meses.get(mes, ''))
                    ano_confissao.set(ano)

                    # Para eventos com hora, processa a hora também
                    horario = events[0]['start'].get('dateTime', events[0]['start'].get('date'))
                    if horario:
                        hora, minuto = horario.split('T')[1].split(':')[0:2]
                        HORA.set(f"{hora}")
                        MINUTO.set(f"{minuto}")
                except ValueError:
                    # Em caso de erro no formato da data, limpa os campos
                    dia_confissão.set('')
                    mes_confissao.set('')
                    ano_confissao.set('')
                    HORA.set('')
                    MINUTO.set('')
            
            else:
                # Caso o evento não tenha data válida, limpa os campos
                dia_confissão.set('')
                mes_confissao.set('')
                ano_confissao.set('')
                HORA.set('')
                MINUTO.set('')

    except Exception as e:
        messagebox.showerror("SFXC - UNÇÃO DOS ENFERMOS", str(e))

def excluir_uncao():
    global g_event_id

    try: 
        # Configurações
        filename = resource_path('SFXC.json')
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        # Autenticação
        creds = service_account.Credentials.from_service_account_file(filename, scopes=SCOPES)
        service = build('calendar', 'v3', credentials=creds)

        # Exclui o evento usando o ID do evento
        service.events().delete(calendarId='fernandosoaresleopoldo@gmail.com', eventId=g_event_id).execute()

        messagebox.showinfo("SFXC - UNÇÃO DOS ENFERMOS", f"Horario marcado para confissão excluida com sucesso!")
    except:
        messagebox.showerror("SFXC - UNÇÃO DOS ENFERMOS", f'Digite o nome da passoa e clique em PESQUISAR para verificar se há horario marcado!!!')


######################################################################################################
######################################## JANELA PRINCIPAL ############################################
######################################################################################################
UNCAOENFERMOS = Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 500
ALTURA = 400

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = UNCAOENFERMOS.winfo_screenwidth()
ALTURA_SCREEN = UNCAOENFERMOS.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
UNCAOENFERMOS.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
UNCAOENFERMOS.resizable(False, False)
UNCAOENFERMOS.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
UNCAOENFERMOS.title("SANTA FRANCISCA - UNÇÃO DOS ENFERMOS")

############################################### ICONE #####################################################
#icon_path = resource_path("Cruz.ico")
#CONFISSOES.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='                  UNÇÃO DOS ENFERMOS', font=["Verdana", "14", "bold"]).pack()
Label(text='').pack()

############################################### IMAGENS ###################################################
# CARREGAR IMAGEM E DEFINIR TAMANHO (LARGURA X ALTURA)
SFXC_IMG = Image.open(resource_path('SFXC.png')).resize((100, 150))
SFXC = ImageTk.PhotoImage(SFXC_IMG)
FRAME_IMG = LabelFrame(padx=5, pady=5)
FRAME_IMG.place(x=20,y=30)
IMG1 = Label(FRAME_IMG, image=SFXC)
IMG1.pack()


######################################################################################################
####################################### FORMULARIO DE CADASRO ########################################
######################################################################################################
FORMULARIO = LabelFrame(padx=10, text=' CADASTRO PARA UNÇÃO DE ENFERMO ')
FORMULARIO.place(x=150, y=90)

##### NOME #####
NOME_LABEL = LabelFrame(FORMULARIO, text=' NOME: ')
NOME_LABEL.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
NOME = tk.Entry(NOME_LABEL, width=45)
NOME.pack(padx=5, pady=5)

##### LOCAL #####
LOCAL_LABEL = LabelFrame(FORMULARIO, text=' LOCAL: ')
LOCAL_LABEL.grid(row=1, column=0, padx=5, pady=5, sticky='nw')
LOCAL = tk.Entry(LOCAL_LABEL, width=45)
LOCAL.pack(padx=5, pady=5)

##### DATA #####
DATA_DA_UNCAO = LabelFrame(FORMULARIO, text=' DATA: ')
DATA_DA_UNCAO.grid(row=2, column=0, padx=5, pady=5, sticky='nw')
#Adicionar combobox Atualização.
dia_confissão = StringVar()
DIA = ttk.Combobox(DATA_DA_UNCAO, width = 3, textvariable = dia_confissão)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, padx=(5,0), pady=4)

mes_confissao = StringVar()
MES = ttk.Combobox(DATA_DA_UNCAO, width = 10, textvariable = mes_confissao)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.datetime.now().year
ano_confissao = StringVar()
ANOS = list(range(ano_atual, ano_atual + 5))
ANO = ttk.Combobox(DATA_DA_UNCAO, width = 4, textvariable = ano_confissao)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, padx=(0,5), pady=4)

##### HORARIO #####
HORARIO = LabelFrame(FORMULARIO, text=' HORÁRIO: ')
HORARIO.grid(row=3, column=0, padx=5, pady=5, sticky='nw')
HORA = StringVar()
MINUTO = StringVar()
HORAS = ttk.Combobox(HORARIO, width = 2, textvariable = HORA)
HORAS['values'] = ('00','01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23')
HORAS.grid(row=0, column=0, padx=(5,0), pady=4, sticky='nw')
MINUTOS = ttk.Combobox(HORARIO, width = 2, textvariable = MINUTO)
MINUTOS['values'] = ('00','05','10','15','20','25','30','35','40','45','50','55')
MINUTOS.grid(row=0, column=1, padx=(0,5), pady=4, sticky='nw')

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################

#### Quando teclar enter vai executar botao destacado
def on_enter_key(e, action):
    action()

################################### COR FUNDO DOS BOTOES #############################################
#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(text="CADASTRAR", font=['Arial','11', 'bold'], command=cadastrar_uncao, bg='SystemButtonFace')
BT_CADASTRAR.place(y=350, x=40, width=100, height=30)
BT_CADASTRAR.bind("<Enter>", on_enter_cadastrar)
BT_CADASTRAR.bind("<Leave>", on_leave)

############ BT PESQUISAR ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_PESQUISA = tk.Button(text="PESQUISAR", font=['Arial','11', 'bold'], command=pesquisar, bg='SystemButtonFace')
BT_PESQUISA.place(y=350, x=150, width=100, height=30)
BT_PESQUISA.bind("<Enter>", on_enter_pesquisar)
BT_PESQUISA.bind("<Leave>", on_leave)

############ BT EXCLUIR ###########
def on_enter_exclur(e):
    e.widget.config(bg='#E52033')

BT_PESQUISA = tk.Button(text="EXCLUIR", font=['Arial','11', 'bold'], command=excluir_uncao, bg='SystemButtonFace')
BT_PESQUISA.place(y=350, x=260, width=100, height=30)
BT_PESQUISA.bind("<Enter>", on_enter_exclur)
BT_PESQUISA.bind("<Leave>", on_leave)

######################################################################################################
######################################## FOCO ENTRY E BOTOES #########################################
######################################################################################################
def enter_pressed(event):
    # Defina a sequência de foco entre os widgets
    actions = {
        NOME: LOCAL,
        LOCAL: DIA,
        DIA: MES,
        MES: ANO,
        ANO: HORAS,
        HORAS: MINUTOS,
        MINUTOS: BT_CADASTRAR
    }

    # Obtém o próximo widget na sequência
    action = actions.get(event.widget)
    if action:
        action.focus_set()  # Mover o foco para o próximo widget

# Vincular o evento de tecla Enter a cada entrada
inputs = [NOME, LOCAL, DIA, MES, ANO, HORAS, MINUTOS]

for widget in inputs:
    widget.bind("<Return>", enter_pressed)


UNCAOENFERMOS.mainloop()