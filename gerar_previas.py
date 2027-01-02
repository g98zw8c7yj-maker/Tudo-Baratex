# Gera uma página por produto (oferta/<slug>/) com prévia (foto, título, preço)
# para WhatsApp/Facebook, a partir dos cards do index.html. Sem dependências.
import base64, html, os, re, urllib.request

BASE = "https://g98zw8c7yj-maker.github.io/Tudo-Baratex/"
s = open("index.html", encoding="utf-8").read()
cards = re.findall(r'<article class="card" id="([^"]+)"(.*?)</article>', s, re.S)
os.makedirs("fotos", exist_ok=True)
n = 0
for slug, body in cards:
    name_m = re.search(r'<h2 class="name"><a[^>]*>(.*?)</a>', body, re.S)
    price_m = re.search(r'<div class="now">(.*?)</div>', body, re.S)
    pix_m = re.search(r'<div class="pix">(.*?)</div>', body, re.S)
    link_m = re.search(r'href="(https://[^"]+)"', body)
    img_m = re.search(r'<img src="data:image/[^;]+;base64,([^"]+)"', body)
    img_url_m = re.search(r'<img src="(https://[^"]+)"', body)
    if not (name_m and link_m and (img_m or img_url_m)):
        print("pulado:", slug); continue
    name = html.unescape(re.sub(r"<[^>]+>", "", name_m.group(1))).strip()
    price = html.unescape(re.sub(r"<[^>]+>", "", price_m.group(1))).strip() if price_m else ""
    pix = html.unescape(re.sub(r"<[^>]+>", "", pix_m.group(1))).strip() if pix_m else ""
    link = html.unescape(link_m.group(1))
    if img_m:
        open(f"fotos/{slug}.jpg", "wb").write(base64.b64decode(img_m.group(1)))
    else:
        try:
            req = urllib.request.Request(html.unescape(img_url_m.group(1)), headers={"User-Agent": "Mozilla/5.0"})
            open(f"fotos/{slug}.jpg", "wb").write(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:
            print("foto falhou", slug, e)
    desc = (price + (" " + pix if pix else "")).strip()
    page = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} — Tudo Baratex</title>
<meta name="description" content="{html.escape(name)} por {html.escape(desc)}. Oferta Shopee selecionada pelo Tudo Baratex, confira o preço atual e garanta a sua.">
<link rel="canonical" href="{BASE}oferta/{slug}/">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Tudo Baratex">
<meta property="og:title" content="{html.escape(name)}">
<meta property="og:description" content="{html.escape(desc)} — promoção sujeita a alteração a qualquer momento.">
<meta property="og:image" content="{BASE}fotos/{slug}.jpg">
<meta property="og:url" content="{BASE}oferta/{slug}/">
<meta name="twitter:card" content="summary_large_image">
<style>body{{font-family:system-ui,sans-serif;margin:0;background:#fff7f2;color:#222;text-align:center}}
main{{max-width:520px;margin:0 auto;padding:16px}}img{{width:100%;border-radius:16px}}
h1{{font-size:20px}}.preco{{font-size:26px;font-weight:800;color:#e5591c}}
a.btn{{display:block;background:#e5591c;color:#fff;font-weight:700;font-size:18px;
padding:16px;border-radius:14px;text-decoration:none;margin:16px 0}}
small{{color:#666}}</style></head><body><main>
<img src="{BASE}fotos/{slug}.jpg" alt="{html.escape(name)}">
<h1>{html.escape(name)}</h1>
<div class="preco">{html.escape(price)}</div><div>{html.escape(pix)}</div>
<a class="btn" href="{html.escape(link)}" rel="sponsored">Ver oferta na Shopee</a>
<a href="{BASE}">Ver todas as ofertas do Tudo Baratex</a>
<p><small>Divulgação de ofertas. Não somos o vendedor; preços e disponibilidade podem mudar. Link de afiliado, sem custo extra para você.</small></p>
</main><script data-goatcounter="https://tudobaratex.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>"""
    os.makedirs(f"oferta/{slug}", exist_ok=True)
    open(f"oferta/{slug}/index.html", "w", encoding="utf-8").write(page)
    n += 1
# Botões de copiar passam a usar a página do produto (com prévia)
s2 = s.replace('BASE + "#" + card.id', 'BASE + "oferta/" + card.id + "/"')
s2 = re.sub(r'(copy-anchor-btn.*?data-slug)', r'\1', s2)
if s2 != s:
    open("index.html", "w", encoding="utf-8").write(s2)
print(f"{n} páginas de produto geradas")

# Garante logo centralizada na vitrine
_s = open("index.html", encoding="utf-8").read()
if "logo-centralizada" not in _s:
    _s = _s.replace("</head>", "<style id=\"logo-centralizada\">.hero .logo{text-align:center!important;margin:0 auto!important}.hero .logo img{display:block;margin:0 auto!important}</style></head>", 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("logo centralizada aplicada")

# Atualiza a página sozinha quando houver oferta nova (sem fechar e abrir)
_s = open("index.html", encoding="utf-8").read()
if "auto-refresh" not in _s:
    script = """<script id="auto-refresh">
(function(){var atual=null;
function checar(){fetch(location.pathname+"?v="+Date.now(),{cache:"no-store"}).then(function(r){return r.text()}).then(function(t){
var m=t.match(/class="card"/g);var n=m?m.length:0;var h=n+"-"+t.length;
if(atual===null){atual=h}else if(h!==atual){location.reload()}}).catch(function(){})}
checar();setInterval(checar,120000);})();
</script>"""
    _s = _s.replace("</body>", script + "</body>", 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("auto-refresh aplicado")

_s = open("index.html", encoding="utf-8").read()
if "nome-produto" not in _s:
    _s = _s.replace("</head>", "<style id=\"nome-produto\">.card .name,.card .name a{color:#1a1a1a!important;opacity:1!important;font-weight:700!important}</style></head>", 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("nome do produto corrigido")

# Observação de transparência nos tênis de corrida (exceto Qiaodan oficial)
_s = open("index.html", encoding="utf-8").read()
if "Transparência: réplica" not in _s:
    _s = _s.replace(
        '"⚠️ Promoção sujeita a alteração a qualquer momento.";',
        '''((card.getAttribute("data-cat") === "calcados" && name.toLowerCase().indexOf("qiaodan") === -1)
                ? "ℹ️ Transparência: réplica importada de fábrica chinesa, não é original. No anúncio, confira e selecione a cor/variação certinha antes de fechar o pedido.\\n"
                : "") +
              "⚠️ Promoção sujeita a alteração a qualquer momento.";''', 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("observação de transparência aplicada")
import re as _re
_s = open("index.html", encoding="utf-8").read()
_bloco = r'\(\(card\.getAttribute\("data-cat"\) === "calcados".*?" : ""\) \+\s*'
_oc = _re.findall(_bloco, _s, flags=_re.S)
if len(_oc) > 1:
    for _extra in _oc[1:]:
        _s = _s.replace(_extra, "", 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("avisos duplicados removidos:", len(_oc)-1)

# Dedupe simples do aviso
_s = open("index.html", encoding="utf-8").read()
_linhas = _s.splitlines(True)
_visto = False; _out = []; _i = 0
while _i < len(_linhas):
    if 'data-cat") === "calcados"' in _linhas[_i]:
        if _visto:
            _i += 3; continue
        _visto = True
    _out.append(_linhas[_i]); _i += 1
open("index.html", "w", encoding="utf-8").write("".join(_out))
print("dedupe aviso ok")

# Contador de visitas GoatCounter
_s = open("index.html", encoding="utf-8").read()
if "goatcounter" not in _s:
    _s = _s.replace("</body>", '<script data-goatcounter="https://tudobaratex.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body>', 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("contador aplicado")

# Banner Feliz Ano Novo no topo
_s = open("index.html", encoding="utf-8").read()
if "feliz-ano-novo" not in _s:
    _banner = '<div id="feliz-ano-novo" style="text-align:center;padding:8px"><img src="image.png" alt="Feliz Ano Novo — Tudo Baratex" style="max-width:100%;height:auto;border-radius:16px"></div>'
    _s = _s.replace("</header>", "</header>" + _banner, 1) if "</header>" in _s else _s.replace("<body>", "<body>" + _banner, 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("banner aplicado")

_s = open("index.html", encoding="utf-8").read()
if 'src="feliz-ano-novo.png"' in _s:
    _s = _s.replace('src="feliz-ano-novo.png"', 'src="image.png"')
    open("index.html", "w", encoding="utf-8").write(_s)
    print("banner corrigido")


_s = open("index.html", encoding="utf-8").read()
if "Aviso importante: produto importado" in _s:
    _s = _s.replace("ℹ️ Aviso importante: produto importado inspirado no modelo original, vindo de fábrica chinesa. No anúncio, confira e selecione a cor/variação certinha antes de fechar o pedido.", "ℹ️ Transparência: réplica importada de fábrica chinesa, não é original. No anúncio, confira e selecione a cor/variação certinha antes de fechar o pedido.")
    open("index.html", "w", encoding="utf-8").write(_s)
    print("aviso atualizado")

import os as _os
_os.makedirs("oferta/cupons", exist_ok=True)
open("oferta/cupons/index.html","w",encoding="utf-8").write("""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cupons Shopee do dia | Tudo Baratex</title><meta property="og:title" content="Cupons Shopee do dia — Tudo Baratex"><meta property="og:description" content="Confira e resgate os cupons disponíveis hoje na Shopee antes de fechar a compra."><meta property="og:image" content="https://g98zw8c7yj-maker.github.io/Tudo-Baratex/image.png"><meta property="og:url" content="https://g98zw8c7yj-maker.github.io/Tudo-Baratex/oferta/cupons/"><meta name="twitter:card" content="summary_large_image"><style>body{font-family:system-ui,sans-serif;margin:0;background:#fff7f2;color:#1a1a1a;padding:24px}main{max-width:560px;margin:auto}h1{color:#e5591c;font-size:28px}a.btn{display:block;text-align:center;background:#e5591c;color:#fff;font-weight:700;font-size:20px;padding:16px;border-radius:14px;text-decoration:none;margin:20px 0}p{line-height:1.5}</style></head><body><main><h1>🎟️ Cupons Shopee do dia</h1><p>Antes de fechar a compra, confira os cupons disponíveis hoje e resgate os que servirem para o seu pedido:</p><a class="btn" href="https://s.shopee.com.br/5frY2Idx3y">Ver e resgatar cupons na Shopee</a><p>ℹ️ Resgate pelo botão “Eu quero” na página oficial da Shopee, sem código para digitar. Válido somente para produtos selecionados; confira as condições e a validade antes de usar.</p><p>⚠️ Quantidade limitada: resgatar não garante utilização. Promoção sujeita a alteração a qualquer momento.</p><p><a href="https://g98zw8c7yj-maker.github.io/Tudo-Baratex/">Ver todas as ofertas do Tudo Baratex</a></p><p style="font-size:13px;color:#666">Divulgação de ofertas. Links de afiliado, sem custo extra para você.</p></main><script data-goatcounter="https://tudobaratex.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>""")
print("pagina de cupons ok")

# Google: mapa do site, robots e descrição da vitrine
_s = open("index.html", encoding="utf-8").read()
if 'name="description"' not in _s:
    _s = _s.replace("</head>", '<meta name="description" content="Tudo Baratex: ofertas selecionadas da Shopee atualizadas 3 vezes ao dia — tênis de corrida, beleza, moda fitness, moda íntima, suplementos e cupons."><link rel="canonical" href="' + BASE + '"></head>', 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("descricao google aplicada")
_urls = [BASE, BASE + "oferta/cupons/"] + [BASE + f"oferta/{slug}/" for slug, _b in cards]
_sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(f"<url><loc>{u}</loc></url>" for u in _urls) + "\n</urlset>\n"
open("sitemap.xml", "w", encoding="utf-8").write(_sitemap)
open("robots.txt", "w", encoding="utf-8").write("User-agent: *\nAllow: /\nSitemap: " + BASE + "sitemap.xml\n")
print("sitemap e robots ok", len(_urls))

# Melhorias inspiradas no concorrente: canal, Facebook, marcas, selo top, avaliação
_s = open("index.html", encoding="utf-8").read()
if "melhorias-v2" not in _s:
    _bloco = '''<div id="melhorias-v2" style="text-align:center;padding:10px 12px 4px">
<a href="https://whatsapp.com/channel/0029VbEcP8tEwEk1kH1CTq3D" target="_blank" rel="noopener" style="display:inline-block;background:#25d366;color:#fff;font-weight:800;font-size:17px;padding:13px 22px;border-radius:999px;text-decoration:none;margin:4px">💬 Entrar no canal de ofertas</a>
<a href="https://www.facebook.com/profile.php?id=61556580971142" target="_blank" rel="noopener" style="display:inline-block;background:#1877f2;color:#fff;font-weight:800;font-size:17px;padding:13px 22px;border-radius:999px;text-decoration:none;margin:4px">📘 Seguir no Facebook</a>
<div id="marcas" style="margin:10px 0 2px"></div>
</div>
<style>.rating{background:#e5591c!important;color:#fff!important;font-weight:800;border-radius:8px;padding:4px 8px;display:inline-block}.selo-top{position:absolute;top:8px;left:8px;background:#111;color:#ffd54a;font-weight:800;padding:5px 10px;border-radius:999px;font-size:13px;z-index:2}.card{position:relative}.marca-chip{border:2px solid #e5591c;background:#fff;color:#e5591c;font-weight:700;border-radius:999px;padding:7px 14px;margin:3px;cursor:pointer}.marca-chip.ativa{background:#e5591c;color:#fff}</style>
<script>
(function(){
var marcas=["Qiaodan","Nike","Adidas","On","Chunta","WLGK"];
var box=document.getElementById("marcas");
function filtrar(m,btn){
 document.querySelectorAll(".marca-chip").forEach(function(b){b.classList.remove("ativa")});
 if(btn)btn.classList.add("ativa");
 document.querySelectorAll(".card").forEach(function(c){
   var nome=(c.querySelector(".name")?c.querySelector(".name").textContent:"").toLowerCase();
   c.style.display=(!m||nome.indexOf(m.toLowerCase())>=0)?"":"none";
 });
}
var todas=document.createElement("button");todas.className="marca-chip ativa";todas.textContent="Todas as marcas";
todas.onclick=function(){filtrar("",todas)};box.appendChild(todas);
marcas.forEach(function(m){
 var existe=false;
 document.querySelectorAll(".card .name").forEach(function(n){if(n.textContent.toLowerCase().indexOf(m.toLowerCase())>=0)existe=true});
 if(!existe)return;
 var b=document.createElement("button");b.className="marca-chip";b.textContent=m;
 b.onclick=function(){filtrar(m,b)};box.appendChild(b);
});
document.querySelectorAll(".card").forEach(function(c){
 var r=c.querySelector(".rating");if(!r)return;
 var m=r.textContent.replace(",",".").match(/([0-9.]+)/);
 if(m&&parseFloat(m[1])>=4.9&&!c.querySelector(".selo-top")){
  var s=document.createElement("div");s.className="selo-top";s.textContent="🏆 Top avaliado";c.appendChild(s);
 }
});
})();
</script>'''
    _s = _s.replace("</header>", "</header>" + _bloco, 1)
    open("index.html", "w", encoding="utf-8").write(_s)
    print("melhorias v2 aplicadas")
