# Busca ofertas na Shopee Affiliate Open API usando as chaves dos Secrets.
# Teste: grava ofertas.json com poucas ofertas e links de afiliado gerados.
import hashlib, json, os, time, urllib.request

APP_ID = os.environ["SHOPEE_APP_ID"].strip()
SECRET = os.environ["SHOPEE_APP_SECRET"].strip()
URL = "https://open-api.affiliate.shopee.com.br/graphql"

def chamar(payload):
    corpo = json.dumps(payload).encode()
    ts = str(int(time.time()))
    assinatura = hashlib.sha256((APP_ID + ts + corpo.decode() + SECRET).encode()).hexdigest()
    req = urllib.request.Request(URL, data=corpo, headers={
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={APP_ID}, Timestamp={ts}, Signature={assinatura}",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

nodes = []
tentativas = []
for list_type in (0, 1, 2):
    for sort_type in (1, 2, 5):
        busca = {"query": "{ productOfferV2(listType: %d, sortType: %d, page: 1, limit: 50) { nodes { itemId productName priceMin priceMax priceDiscountRate ratingStar sales imageUrl offerLink productLink shopName } } }" % (list_type, sort_type)}
        resp = chamar(busca)
        achados = (resp.get("data") or {}).get("productOfferV2", {}).get("nodes") or []
        tentativas.append({"listType": list_type, "sortType": sort_type, "quantos": len(achados),
                           "erros": resp.get("errors")})
        if achados:
            nodes = achados
            break
    if nodes:
        break
json.dump({"tentativas": tentativas}, open("diagnostico.json", "w"), ensure_ascii=False)
boas = [n for n in nodes
        if (n.get("priceDiscountRate") or 0) >= 20
        and float(n.get("ratingStar") or 0) >= 4.8][:5]
ofertas = []
for n in boas:
    origem = n.get("productLink") or n.get("offerLink")
    mut = {"query": "mutation($u:String!){ generateShortLink(input:{originUrl:$u, subIds:[\"tudobaratex\"]}){ shortLink } }",
           "variables": {"u": origem}}
    r2 = chamar(mut)
    curto = ((r2.get("data") or {}).get("generateShortLink") or {}).get("shortLink")
    ofertas.append({**n, "linkAfiliado": curto})
    print(n.get("productName"), n.get("priceDiscountRate"), curto)
json.dump(ofertas, open("ofertas.json", "w"), ensure_ascii=False, indent=1)
print(f"{len(ofertas)} ofertas gravadas em ofertas.json")
