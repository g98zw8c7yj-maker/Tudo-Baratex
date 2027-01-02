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
              ("moda-intima", ("calcinha","lingerie","baby doll","pijama","camisola", "biquini", "maio praia","cueca","sutiã","sutia")),
              ("moda-fitness", ("legging","fitness","academia","meia esportiva","shorts","top ")),
              ("suplementos", ("creatina","whey","proteína","proteina","suplemento")),
              ("acessorios", ("relógio","relogio","smartwatch","fone","óculos","oculos","mochila","boné","bone")),
              ("esporte", ("corrida","ciclismo","esporte")),
              ("beleza", ("perfume","skincare","sérum","serum","argila","facial","maquiagem")),
              ("infantil", ("brinquedo","infantil","criança","crianca","bebê","bebe")),
              ("acessorios", ("relógio","relogio","smartwatch","fone","óculos","oculos","mochila","boné","bone")),
              ("casa-cozinha", ("air fryer","cafeteira","cozinha","organizador")),
              ("casa-conforto", ("casa","lençol","lencol","toalha"))]
    for cat, termos in regras:
        if any(t in n for t in termos):
            return cat
    return "ofertas"
FIXOS = [{"itemId": "fixo1", "productName": "Qiaodan TG Xadrez Homens Tênis De Corrida Maratona Placa De Carbono", "shopName": "QIAODAN Official Store", "priceMin": 290.7, "priceMax": 306.0, "priceDiscountRate": 0, "ratingStar": 4.8, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mvlkimvxyfibef", "offerLink": "https://s.shopee.com.br/2qXLcHJVOC", "productLink": "https://s.shopee.com.br/2qXLcHJVOC"}, {"itemId": "fixo2", "productName": "Tênis de corrida maratona azul celeste resistente ao desgaste antiderrapante respirável", "shopName": "daoqiong01.br", "priceMin": 236.55, "priceMax": 249.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mwbyk64dqj2de2", "offerLink": "https://s.shopee.com.br/8fV8Z7PkVx", "productLink": "https://s.shopee.com.br/8fV8Z7PkVx"}, {"itemId": "fixo3", "productName": "Tênis de corrida EVO Marathon cano baixo preto branco resistente ao desgaste", "shopName": "daoqiong01.br", "priceMin": 241.49, "priceMax": 254.19, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mwlx8259tk3q58", "offerLink": "https://s.shopee.com.br/7VJBAzuBYT", "productLink": "https://s.shopee.com.br/7VJBAzuBYT"}, {"itemId": "fixo4", "productName": "Tênis de corrida maratona cinza prata cano baixo resistente ao desgaste", "shopName": "daoqiong01.br", "priceMin": 236.55, "priceMax": 249.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mwlw4dppkc9169", "offerLink": "https://s.shopee.com.br/9fNfkzpS3X", "productLink": "https://s.shopee.com.br/9fNfkzpS3X"}, {"itemId": "fixo5", "productName": "Tênis unissex casual moderno fitness sola grossa esportivo respirável", "shopName": "qdhxlsm1.br", "priceMin": 370.5, "priceMax": 390.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-8259c-mwvkyw6u6rrn33", "offerLink": "https://s.shopee.com.br/70Mua7hXWc", "productLink": "https://s.shopee.com.br/70Mua7hXWc"}, {"itemId": "fixo6", "productName": "Tênis de corrida para homens e mulheres WLGK", "shopName": "xasfy1.br", "priceMin": 330.6, "priceMax": 348.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825a4-mwvkxm6yfpc034", "offerLink": "https://s.shopee.com.br/6VQdzFDZTt", "productLink": "https://s.shopee.com.br/6VQdzFDZTt"}, {"itemId": "fixo7", "productName": "Tênis de sola grossa tênis de corrida respirável", "shopName": "GageFrmain.br", "priceMin": 237.81, "priceMax": 250.32, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825b1-mwwx90hwvxn65c", "offerLink": "https://s.shopee.com.br/AKdMYJKZXp", "productLink": "https://s.shopee.com.br/AKdMYJKZXp"}, {"itemId": "fixo8", "productName": "Tênis De Corrida Profissional Feminino Para Maratona Treinamento Ao Ar Livre Masculino", "shopName": "Lai Rong Tênis de corrida Mall", "priceMin": 132.17, "priceMax": 139.12, "priceDiscountRate": 0, "ratingStar": 4.9, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mx6k41ri1wd41b", "offerLink": "https://s.shopee.com.br/60UNONViwL", "productLink": "https://s.shopee.com.br/60UNONViwL"}, {"itemId": "fixo9", "productName": "NEXT% 3 10 cores sapatos esportivos tênis de corrida", "shopName": "jakobe.br", "priceMin": 297.83, "priceMax": 313.5, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825a6-mvwyr9ubdgjo96", "offerLink": "https://s.shopee.com.br/3qPsoRyPrj", "productLink": "https://s.shopee.com.br/3qPsoRyPrj"}, {"itemId": "fixo10", "productName": "Vom 9 cores masculino feminino sapatos esportivos tênis de corrida", "shopName": "kissmercurial.br", "priceMin": 315.88, "priceMax": 332.5, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825b5-mvad52u2zbphd3", "offerLink": "https://s.shopee.com.br/5qAxCBKnf6", "productLink": "https://s.shopee.com.br/5qAxCBKnf6"}, {"itemId": "fixo11", "productName": "Tênis De Corrida Unissex 2026 Treinamento Ao Ar Livre Com Amortecimento", "shopName": "FP4264.br", "priceMin": 185.19, "priceMax": 194.93, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825b6-mvxmkncp09af30", "offerLink": "https://s.shopee.com.br/115hRKcK8X", "productLink": "https://s.shopee.com.br/115hRKcK8X"}, {"itemId": "fixo12", "productName": "Calçados De Fitness Com Sola Grossa Tênis De Corrida Esportivos Respiráveis", "shopName": "godgod.br", "priceMin": 228.17, "priceMax": 240.17, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-8258p-mx1b940l62o3d7", "offerLink": "https://s.shopee.com.br/8poYlkyxpV", "productLink": "https://s.shopee.com.br/8poYlkyxpV"}, {"itemId": "fixo13", "productName": "Sapatos de sola baixa respirável para homens e mulheres", "shopName": "FP4253.br", "priceMin": 218.88, "priceMax": 230.4, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-82597-mvxmii849gjp1c", "offerLink": "https://s.shopee.com.br/80FRmGNObe", "productLink": "https://s.shopee.com.br/80FRmGNObe"}, {"itemId": "fixo14", "productName": "Tênis esportivos modernos e respiráveis", "shopName": "xu9999.br", "priceMin": 324.9, "priceMax": 342.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-82597-mx4zaim2pd07f8", "offerLink": "https://s.shopee.com.br/2qXLcpwZD5", "productLink": "https://s.shopee.com.br/2qXLcpwZD5"}, {"itemId": "fixo15", "productName": "Tênis De Corrida Respirável Esportivo Feminino Unissex Fashion Fitness", "shopName": "yrhge31.br", "priceMin": 227.41, "priceMax": 239.37, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825ba-mwvkls1sgjr55e", "offerLink": "https://s.shopee.com.br/8poYlvyv7X", "productLink": "https://s.shopee.com.br/8poYlvyv7X"}, {"itemId": "fixo16", "productName": "Tênis casuais e de treino sola macia tecido respirável", "shopName": "dasasssa17.br", "priceMin": 310.35, "priceMax": 326.68, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://g98zw8c7yj-maker.github.io/Tudo-Baratex/fotos/auto-tenis-de-corrida-maratona-azul-celeste-resistent.jpg", "offerLink": "https://s.shopee.com.br/1LiXqBdS1U", "productLink": "https://s.shopee.com.br/1LiXqBdS1U"}, {"itemId": "fixo17", "productName": "Unissex casual moda Fitness sola grossa masculino feminino tênis de corrida leve", "shopName": "mgv6jty1bgb0fce.br", "priceMin": 284.05, "priceMax": 299.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://g98zw8c7yj-maker.github.io/Tudo-Baratex/fotos/auto-tenis-de-corrida-maratona-azul-celeste-resistent.jpg", "offerLink": "https://s.shopee.com.br/907z06Z0xT", "productLink": "https://s.shopee.com.br/907z06Z0xT"}, {"itemId": "fixo18", "productName": "Unissex casual moda Fitness sola grossa tênis de corrida tricô envio imediato", "shopName": "mgv6jty1bgb0fce.br", "priceMin": 322.05, "priceMax": 339.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-82596-mx3jtouynfgycc", "offerLink": "https://s.shopee.com.br/7AgKpChxXK", "productLink": "https://s.shopee.com.br/7AgKpChxXK"}, {"itemId": "fixo19", "productName": "Unissex casual moda Fitness sola grossa tênis de corrida leve confortável 786", "shopName": "mgv6jty1bgb0fce.br", "priceMin": 281.2, "priceMax": 296.0, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://g98zw8c7yj-maker.github.io/Tudo-Baratex/fotos/auto-tenis-de-corrida-maratona-azul-celeste-resistent.jpg", "offerLink": "https://s.shopee.com.br/5AvGRYxQbj", "productLink": "https://s.shopee.com.br/5AvGRYxQbj"}, {"itemId": "fixo20", "productName": "Unissex casual moda Fitness sola grossa tênis de corrida envio imediato", "shopName": "xg6uk5dgg0ed.br", "priceMin": 322.81, "priceMax": 339.8, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-8257x-mx9rwu2jjim97b", "offerLink": "https://s.shopee.com.br/8AYs196WiU", "productLink": "https://s.shopee.com.br/8AYs196WiU"}, {"itemId": "fixo21", "productName": "Qiaodan Feiying PB7 Tênis De Corrida Maratona Placa De Carbono Lançamento", "shopName": "Qiaodan Official Store", "priceMin": 571.37, "priceMax": 621.05, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/cn-11134207-820l4-mwzco6hxmhohab", "offerLink": "https://s.shopee.com.br/3g6Tfd9Oow", "productLink": "https://s.shopee.com.br/3g6Tfd9Oow"}, {"itemId": "fixo22", "productName": "Tênis De Corrida 2026 Racing Rebound Com Absorção De Choque", "shopName": "FP4264.br", "priceMin": 178.03, "priceMax": 187.39, "priceDiscountRate": 0, "ratingStar": 0, "sales": 0, "imageUrl": "https://down-br.img.susercontent.com/file/sg-11134201-825bd-mvxmknl2kv0h15", "offerLink": "https://s.shopee.com.br/AKdOZCXiy9", "productLink": "https://s.shopee.com.br/AKdOZCXiy9"}]

import urllib.request as _ur
def _fixo_vivo(f):
    try:
        req=_ur.Request(f["offerLink"],headers={"User-Agent":"Mozilla/5.0"})
        with _ur.urlopen(req,timeout=20) as r:
            u=r.geturl(); return "/product/" in u or "/opaanlp/" in u
    except Exception:
        return True
FIXOS=[f for f in FIXOS if _fixo_vivo(f)]
print("fixos vivos:",len(FIXOS))

# Busca diversificada: corrida/fitness em alta + outros públicos
palavras = ["placa de carbono", "tenis corrida evo marathon", "tenis corrida sola grossa", "tenis corrida carbon", "tenis esportivo academia treino corrida", "chunta", "qiaodan",
            "relogio masculino", "smartwatch", "relogio digital", "relogio pulso",
            "fone de ouvido bluetooth", "meia esportiva", "roupa fitness",
            "legging academia", "lingerie", "baby doll", "pijama feminino", "camisola", "biquini", "maio praia", "calcinha",
            "air fryer", "perfume", "skincare", "brinquedo",
            "organizador casa", "creatina", "mochila"]
por_tema = []
for palavra in palavras:
    q = '{ productOfferV2(keyword: "%s", listType: 0, sortType: 1, page: 1, limit: 50) { nodes { itemId productName priceMin priceMax priceDiscountRate ratingStar sales imageUrl offerLink productLink shopName } } }' % palavra
    resp = chamar({"query": q})
    achados = (resp.get("data") or {}).get("productOfferV2", {}).get("nodes") or []
    boas_tema = [n for n in achados if _ok(n)
                 and float(n.get("ratingStar") or 0) >= (4.5 if any(x in palavra for x in ("relogio","smartwatch","lingerie","baby","pijama","camisola", "biquini", "maio praia","calcinha")) else 4.7)]
    por_tema.append(boas_tema)
    print(palavra, len(boas_tema))
# Intercala os temas para diversificar, sem repetir produto
boas, vistos, nomes_vistos = [], set(), set()
def _chave_nome(n):
    import re as _r, unicodedata as _u
    t = _u.normalize("NFKD", n["productName"].lower()).encode("ascii","ignore").decode()
    return " ".join(_r.findall(r"[a-z0-9]+", t)[:6])
for rodada in range(20):
    for lista in por_tema:
        if rodada < len(lista) and lista[rodada]["itemId"] not in vistos and _chave_nome(lista[rodada]) not in nomes_vistos:
            vistos.add(lista[rodada]["itemId"]); nomes_vistos.add(_chave_nome(lista[rodada])); boas.append(lista[rodada])
if len(boas) < 100:
    for pagina in (1, 2, 3, 4, 5):
        q = "{ productOfferV2(listType: 0, sortType: 1, page: %d, limit: 50) { nodes { itemId productName priceMin priceMax priceDiscountRate ratingStar sales imageUrl offerLink productLink shopName } } }" % pagina
        resp = chamar({"query": q})
        for n in (resp.get("data") or {}).get("productOfferV2", {}).get("nodes") or []:
            if _ok(n) and float(n.get("ratingStar") or 0) >= 4.7 and n["itemId"] not in vistos and _chave_nome(n) not in nomes_vistos:
                vistos.add(n["itemId"]); nomes_vistos.add(_chave_nome(n)); boas.append(n)
        if len(boas) >= 100:
            break
_rest=[b for b in boas if _chave_nome(b) not in {_chave_nome(f) for f in FIXOS}]
boas=[]
_fi=_ri=0
while _fi<len(FIXOS) or _ri<len(_rest):
    if _fi<len(FIXOS): boas.append(FIXOS[_fi]); _fi+=1
    for _ in range(3):
        if _ri<len(_rest): boas.append(_rest[_ri]); _ri+=1
boas = boas[:100]
json.dump({"temas": palavras, "por_tema": [len(x) for x in por_tema], "selecionadas": len(boas)}, open("diagnostico.json", "w"), ensure_ascii=False)
ofertas = []
for n in boas:
    origem = n.get("productLink") or n.get("offerLink")
    mut = {"query": "mutation($u:String!){ generateShortLink(input:{originUrl:$u, subIds:[\"tudobaratex\"]}){ shortLink } }",
           "variables": {"u": origem}}
    if str(n.get("itemId","")).startswith("fixo"):
        curto = origem
    else:
        try:
            r2 = chamar(mut)
            curto = ((r2.get("data") or {}).get("generateShortLink") or {}).get("shortLink") or origem
        except Exception:
            curto = origem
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
    nota = (str(o.get("ratingStar")).replace(".", ",") + " ★") if o.get("ratingStar") else "Novo na Shopee"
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
