import requests, json, os, time, hashlib

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CANAL = os.environ.get("TELEGRAM_CANAL", "")
APP_ID = os.environ.get("SHOPEE_APP_ID", "")
SECRET = os.environ.get("SHOPEE_SECRET", "")
URL = "https://open-api.affiliate.shopee.com.br/graphql"
ARQUIVO = "enviados.json"

def chamar_shopee(query):
    payload = json.dumps({"query": query})
    ts = str(int(time.time()))
    texto = APP_ID + ts + payload + SECRET
    assinatura = hashlib.sha256(texto.encode()).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={APP_ID}, Timestamp={ts}, Signature={assinatura}",
    }
    return requests.post(URL, headers=headers, data=payload).json()

def buscar_produtos():
    query = "{ productOfferV2(limit: 20) { nodes { productName price offerLink } } }"
    dados = chamar_shopee(query)
    try:
        nodes = dados["data"]["productOfferV2"]["nodes"]
    except (KeyError, TypeError):
        print("Erro da Shopee:", dados)
        return []
    return [
        {
            "nome": n["productName"],
            "preco": f"{float(n['price']):.2f}".replace(".", ","),
            "link": n["offerLink"],
        }
        for n in nodes
    ]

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
        json.dump(lista[-500:], f)

enviados = carregar_enviados()

for produto in buscar_produtos():
    if produto["nome"] in enviados:
        continue
    enviar_telegram(formatar_oferta(produto))
    enviados.append(produto["nome"])
    salvar_enviados(enviados)
    break

print("Fim da execução")
