import requests, json, os

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CANAL = os.environ.get("TELEGRAM_CANAL", "")
ARQUIVO = "enviados.json"

def enviar_telegram(texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    r = requests.post(url, data={"chat_id": CANAL, "text": texto})
    print(r.json())

def formatar_oferta(produto):
    return (
        f"🔥 {produto['nome']}\n\n"
        f"💰 R$ {produto['preco']}\n\n"
        f"🛒 Compre aqui: {produto['link']}"
    )

def carregar_enviados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return []

def salvar_enviados(lista):
    with open(ARQUIVO, "w") as f:
        json.dump(lista, f)

def buscar_produtos():
    # Por enquanto são exemplos. Depois vem da API da Shopee.
    return [
        {"nome": "Fone Bluetooth Sem Fio", "preco": "49,90", "link": "https://shopee.com.br/exemplo1"},
        {"nome": "Carregador Turbo 20W", "preco": "29,90", "link": "https://shopee.com.br/exemplo2"},
        {"nome": "Luminária LED de Mesa", "preco": "39,90", "link": "https://shopee.com.br/exemplo3"},
    ]

enviados = carregar_enviados()

for produto in buscar_produtos():
    if produto["link"] in enviados:
        continue
    enviar_telegram(formatar_oferta(produto))
    enviados.append(produto["link"])
    salvar_enviados(enviados)
    break

print("Fim da execução")
