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

# Insere as ofertas como cards no topo da vitrine (substituindo as automáticas anteriores)
import html as _h, re as _re, unicodedata as _u
def _slug(t):
    t = _u.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return _re.sub(r"-+", "-", _re.sub(r"[^a-z0-9]+", "-", t)).strip("-")[:48]
def _brl(v):
    return "R$ " + f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
cards = ""
for o in ofertas:
    if not o.get("linkAfiliado"):
        continue
    nome = o["productName"].strip()
    slug = "auto-" + _slug(nome)
    preco = _brl(o["priceMin"])
    if o.get("priceMax") and float(o["priceMax"]) != float(o["priceMin"]):
        preco += " a " + _brl(o["priceMax"])
    nota = str(o.get("ratingStar", "")).replace(".", ",")
    link = _h.escape(o["linkAfiliado"], quote=True)
    cards += f'''<article class="card" id="{slug}" data-auto="1" data-cat="ofertas" data-search="{_h.escape(nome.lower(), quote=True)}">
<a class="photo" href="{link}" rel="sponsored"><img src="{_h.escape(o["imageUrl"], quote=True)}" alt="{_h.escape(nome, quote=True)}" loading="lazy" /><span class="badge">{o["priceDiscountRate"]}% OFF</span></a>
<div class="body"><span class="cat">Oferta do dia</span>
<h2 class="name"><a href="{link}" rel="sponsored">{_h.escape(nome)}</a></h2>
<div class="store">Loja {_h.escape(o.get("shopName") or "")}</div>
<div class="rating">{nota}</div>
<div class="prices"><div class="now">{preco}</div></div>
<a class="btn" href="{link}" rel="sponsored">Ver oferta</a>
<button class="copy-msg-btn" type="button" data-emoji="🛍️">📋 Copiar mensagem do canal</button>
<button class="copy-btn" type="button" data-copy="{link}">Copiar link da Shopee</button>
<button class="copy-anchor-btn" type="button" data-slug="{slug}">Copiar link desta oferta</button>
</div></article>\n'''
s = open("index.html", encoding="utf-8").read()
s = _re.sub(r'<article class="card" id="auto-[^"]*" data-auto="1".*?</article>\n?', "", s, flags=_re.S)
marca = '<section class="grid" id="grid" aria-label="Ofertas">'
s = s.replace(marca, marca + "\n" + cards, 1)
open("index.html", "w", encoding="utf-8").write(s)
print("cards automáticos inseridos:", cards.count('data-auto'))
