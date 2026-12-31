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

def _ok(n):
    nome = n["productName"].lower()
    if any(x in nome for x in ("sapatênis","sapatenis","sapato social","mocassim","iate","ortopédico","ortopedico")):
        return False
    if "casual" in nome and "corrida" not in nome:
        return False
    if ("tênis" in nome or "tenis" in nome) and "corrida" not in nome:
        return False
    return True
def _categoria(nome):
    n = nome.lower()
    regras = [("calcados", ("tênis","tenis","chinelo","sandália","sandalia")),
              ("moda-intima", ("calcinha","lingerie","baby doll","pijama","camisola","cueca","sutiã","sutia")),
              ("moda-fitness", ("legging","fitness","academia","meia esportiva","shorts","top ")),
              ("esporte", ("corrida","ciclismo","esporte","creatina")),
              ("suplementos", ("creatina","whey","proteína","proteina","suplemento")),
              ("beleza", ("perfume","skincare","sérum","serum","argila","facial","maquiagem")),
              ("infantil", ("brinquedo","infantil","criança","crianca","bebê","bebe")),
              ("acessorios", ("relógio","relogio","smartwatch","fone","óculos","oculos","mochila","boné","bone")),
              ("casa-cozinha", ("air fryer","cafeteira","cozinha","organizador")),
              ("casa-conforto", ("casa","lençol","lencol","toalha"))]
    for cat, termos in regras:
        if any(t in n for t in termos):
            return cat
    return "ofertas"
# Busca diversificada: corrida/fitness em alta + outros públicos
palavras = ["placa de carbono", "tenis corrida evo marathon", "tenis corrida sola grossa", "tenis corrida carbon", "tenis esportivo academia treino corrida", "chunta", "qiaodan",
            "relogio masculino", "smartwatch", "relogio digital", "relogio pulso",
            "fone de ouvido bluetooth", "meia esportiva", "roupa fitness",
            "legging academia", "lingerie", "baby doll", "pijama feminino", "camisola", "calcinha",
            "air fryer", "perfume", "skincare", "brinquedo",
            "organizador casa", "creatina", "mochila"]
por_tema = []
for palavra in palavras:
    q = '{ productOfferV2(keyword: "%s", listType: 0, sortType: 1, page: 1, limit: 50) { nodes { itemId productName priceMin priceMax priceDiscountRate ratingStar sales imageUrl offerLink productLink shopName } } }' % palavra
    resp = chamar({"query": q})
    achados = (resp.get("data") or {}).get("productOfferV2", {}).get("nodes") or []
    boas_tema = [n for n in achados if _ok(n)
                 and float(n.get("ratingStar") or 0) >= (4.5 if any(x in palavra for x in ("relogio","smartwatch","lingerie","baby","pijama","camisola","calcinha")) else 4.7)]
    por_tema.append(boas_tema)
    print(palavra, len(boas_tema))
# Intercala os temas para diversificar, sem repetir produto
boas, vistos = [], set()
for rodada in range(20):
    for lista in por_tema:
        if rodada < len(lista) and lista[rodada]["itemId"] not in vistos:
            vistos.add(lista[rodada]["itemId"]); boas.append(lista[rodada])
if len(boas) < 80:
    for pagina in (1, 2, 3, 4, 5):
        q = "{ productOfferV2(listType: 0, sortType: 1, page: %d, limit: 50) { nodes { itemId productName priceMin priceMax priceDiscountRate ratingStar sales imageUrl offerLink productLink shopName } } }" % pagina
        resp = chamar({"query": q})
        for n in (resp.get("data") or {}).get("productOfferV2", {}).get("nodes") or []:
            if _ok(n) and float(n.get("ratingStar") or 0) >= 4.7 and n["itemId"] not in vistos:
                vistos.add(n["itemId"]); boas.append(n)
        if len(boas) >= 80:
            break
boas = boas[:80]
json.dump({"temas": palavras, "por_tema": [len(x) for x in por_tema], "selecionadas": len(boas)}, open("diagnostico.json", "w"), ensure_ascii=False)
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
    cards += f'''<article class="card" id="{slug}" data-auto="1" data-cat="{_categoria(nome)}" data-search="{_h.escape(nome.lower(), quote=True)}">
<a class="photo" href="{link}" rel="sponsored"><img src="{_h.escape(o["imageUrl"], quote=True)}" alt="{_h.escape(nome, quote=True)}" loading="lazy" />{f'<span class="badge">{o["priceDiscountRate"]}% OFF</span>' if o.get("priceDiscountRate") else ""}</a>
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
s = _re.sub(r'<article class="card".*?</article>\n?', "", s, flags=_re.S)
marca = '<section class="grid" id="grid" aria-label="Ofertas">'
s = s.replace(marca, marca + "\n" + cards, 1)
open("index.html", "w", encoding="utf-8").write(s)
print("cards automáticos inseridos:", cards.count('data-auto'))
