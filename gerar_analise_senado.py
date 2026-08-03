#!/usr/bin/env python3
"""Gera ANALISE_SENADO.html: análise autônoma da produção legislativa do Senado (2017-2026).
Timelines (aprovações e esforço por ano), materialidade (contagem x esforço) e navegação por tema
com accordion + busca. Sem qualquer menção a candidaturas. Dados embutidos."""
import json, glob, re, unicodedata, collections, os
SRC="/home/robertof/Documents/marinasilva/pesquisa_senado/dados"
ROOT=os.path.dirname(os.path.abspath(__file__))

SUB={"Projeto de Lei Ordinária","Projeto de Lei Complementar","Proposta de Emenda à Constituição",
 "Projeto de Decreto Legislativo","Medida Provisória","Projeto de Resolução","Projeto de Lei de Conversão"}
CURTO={"Projeto de Lei Ordinária":"PL","Projeto de Lei Complementar":"PLP","Proposta de Emenda à Constituição":"PEC",
 "Projeto de Decreto Legislativo":"PDL","Medida Provisória":"MPV","Projeto de Resolução":"PRS","Projeto de Lei de Conversão":"PLV"}
PESO={"Proposta de Emenda à Constituição":4,"Projeto de Lei Complementar":3,"Projeto de Lei Ordinária":2,
 "Medida Provisória":2,"Projeto de Lei de Conversão":2,"Projeto de Decreto Legislativo":1,"Projeto de Resolução":1}
APROVA=("APROVAD","TRANSFORMAD","NORMA JUR","REMETIDA À CÂMARA","ENVIADA À SANÇÃO","ENVIADA À CÂMARA","SANCIONAD","PROMULGAD")
def is_aprovada(s): s=(s or "").upper(); return any(k in s for k in APROVA)
def virou_norma(s): s=(s or "").upper(); return any(k in s for k in ("NORMA JUR","TRANSFORMAD","SANCIONAD","PROMULGAD"))
def norm(t): return unicodedata.normalize("NFKD",(t or "")).encode("ascii","ignore").decode().lower()
TEMAS=[("Comunicações (rádio e TV)",["radiodifusao","retransmissao","radio comunitaria"," tv "," radio ","servico de radio","outorga"]),
 ("Relações exteriores (tratados)",["aprova o texto do acordo","acordo entre","tratado","convencao internacional"," protocolo","cooperacao"]),
 ("Homenagens e datas",["denomina","institui o dia","data comemorativa","titulo de cidad","utilidade publica","capital nacional","comenda","dia nacional"]),
 ("Saúde",["saude","sus","medic","hospital","doenca","cancer","vacina","sanitar","farmac","enferm"]),
 ("Educação",["educac","escola","ensino","universidad","professor","estudante","creche"]),
 ("Segurança e justiça",["seguranca publica","crime","penal","pena","violencia","policia","armas","feminicidio","drogas"]),
 ("Trabalho e previdência",["trabalh","emprego","clt","sindical","previdenc","aposentad","salario","fgts"]),
 ("Tributário e economia",["tribut","imposto","fiscal","credito","financ","economi","empresa","microempres"]),
 ("Direitos e assistência",["assistencia social","bolsa","idoso","crianca","adolescente","deficienc","igualdade","direitos","mulher","racial","indigena","quilombol"]),
 ("Meio ambiente",["ambient","clima","floresta","agua","residuos","sustentab","amazonia","poluic"]),
 ("Infraestrutura e transporte",["transporte","rodovi","transito","mobilidade","saneamento","energia","portuari","aeroport","habitac","telecomunic"]),
 ("Agropecuária",["agropecuar","agricultura","rural","agronegoci","pesca"]),
 ("Administração pública",["servidor","administracao publica","carreira","autarqui","licitac","concurso publico"]),
 ("Defesa do consumidor",["consumidor","cobranca","tarifa","plano de saude","superendivid"]),]
def tema(e):
    e=norm(e)
    for nome,kws in TEMAS:
        if any(k in e for k in kws): return nome
    return "Outros"

esf=json.load(open(f"{SRC}/esforco.json"))
matters=[]
for fp in sorted(glob.glob(f"{SRC}/processo_*.json")):
    for x in json.load(open(fp)):
        if x.get("tipoDocumento") not in SUB or not is_aprovada(x.get("situacaoAtual")): continue
        cod=str(x.get("codigoMateria")); ev=esf.get(cod,{})
        em=ev.get("emendas") or 0; rel=ev.get("relatorias") or 0
        ano=None
        try: ano=int((x.get("dataApresentacao") or "")[:4])
        except: pass
        # ano em que o Senado efetivamente deliberou/aprovou (distinto do ano de apresentação)
        ano_del=None
        try: ano_del=int((x.get("dataDeliberacao") or "")[:4])
        except: pass
        matters.append({"id":x.get("identificacao"),"a":ano,"ad":ano_del,"tp":CURTO.get(x["tipoDocumento"],"?"),
            "tm":tema(x.get("ementa")),"n":1 if virou_norma(x.get("situacaoAtual")) else 0,
            "em":em,"ef":em+rel+PESO.get(x["tipoDocumento"],1),
            "e":(x.get("ementa") or "").strip(),"u":x.get("urlDocumento")})

anos=list(range(2017,2027))
aprov=[sum(1 for m in matters if m["a"]==y) for y in anos]
delib=[sum(1 for m in matters if m["ad"]==y) for y in anos]
esfa=[sum(m["ef"] for m in matters if m["a"]==y) for y in anos]
tc=collections.Counter(m["tm"] for m in matters)
te=collections.Counter(); [te.__setitem__(m["tm"],te[m["tm"]]+m["ef"]) for m in matters]
temas=[{"nome":t,"n":tc[t],"ef":te[t]} for t in tc]
temas.sort(key=lambda x:-x["ef"])
GRP={"Procedimento e símbolo (rádio-TV, homenagens)":["Comunicações (rádio e TV)","Homenagens e datas"],
 "Substantivo social (saúde, educação, segurança, trabalho, direitos)":["Saúde","Educação","Segurança e justiça","Trabalho e previdência","Direitos e assistência","Defesa do consumidor"],
 "Econômico e tributário":["Tributário e economia"],
 "Relações exteriores (tratados)":["Relações exteriores (tratados)"],
 "Infraestrutura, ambiente, agro e administração":["Infraestrutura e transporte","Meio ambiente","Agropecuária","Administração pública"]}
TN=len(matters); TE=sum(m["ef"] for m in matters)
grupos=[]
for g,ts in GRP.items():
    n=sum(1 for m in matters if m["tm"] in ts); e=sum(m["ef"] for m in matters if m["tm"] in ts)
    grupos.append({"g":g,"pc":round(100*n/TN,1),"pe":round(100*e/TE,1)})
DATA={"anos":anos,"aprov":aprov,"delib":delib,"esf":esfa,"temas":temas,"grupos":grupos,
 "total":TN,"norma":round(100*sum(m["n"] for m in matters)/TN),
 "matters":sorted(matters,key=lambda m:(-m["ef"]))}
print(f"matérias: {TN} | temas: {len(temas)} | payload ~{len(json.dumps(DATA,ensure_ascii=False))//1024} KB")

# ---------- HTML ----------
DATA_JS=json.dumps(DATA,ensure_ascii=False)
HTML=r"""<!doctype html><html lang=pt-BR><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Análise da produção legislativa do Senado Federal, 2017 a 2026</title>
<style>
:root{--g:#1f7a4d;--g2:#2e9e63;--ink:#1c2b22;--mut:#5b6b62;--bg:#f7f9f7;--card:#fff;--line:#e3ebe5;--amber:#b8702a}
*{box-sizing:border-box} body{margin:0;font:16px/1.6 -apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
header{background:linear-gradient(135deg,#16633d,#2e9e63);color:#fff;padding:30px 22px}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
header h1{margin:0 0 6px;font-size:1.7rem;letter-spacing:-.4px} header p{margin:0;opacity:.94}
.tabr{position:absolute;opacity:0;pointer-events:none}
.tabs{position:sticky;top:0;background:#fff;border-bottom:1px solid var(--line);z-index:9}
.tabs .wrap{display:flex;gap:2px;padding:0 20px}
.tab{font-weight:600;color:var(--mut);padding:14px 16px;cursor:pointer;border-bottom:3px solid transparent;user-select:none;white-space:nowrap}
.panel{display:none;padding:30px 0}
#t0:checked~.wrap #p0,#t1:checked~.wrap #p1,#t2:checked~.wrap #p2{display:block}
#t0:checked~.tabs label[for=t0],#t1:checked~.tabs label[for=t1],#t2:checked~.tabs label[for=t2]{color:var(--g);border-bottom-color:var(--g)}
h2{color:var(--g);font-size:1.4rem;margin:.2em 0 .5em} h3{font-size:1.08rem;margin:1.4em 0 .4em}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0}
.kpi{background:#eef6f1;border-radius:12px;padding:14px} .kpi b{display:block;font-size:1.7rem;color:var(--g)} .kpi span{font-size:.82rem;color:var(--mut)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:14px 0}
svg{width:100%;height:auto;display:block}
table{width:100%;border-collapse:collapse;margin:12px 0;font-size:.93rem}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left} th{color:var(--g);font-size:.78rem;text-transform:uppercase}
.acc{border:1px solid var(--line);border-radius:12px;margin:8px 0;background:#fff;overflow:hidden}
.acc>summary{padding:13px 16px;cursor:pointer;font-weight:600;display:flex;justify-content:space-between;gap:10px;list-style:none}
.acc>summary::-webkit-details-marker{display:none}
.acc>summary .meta{color:var(--mut);font-weight:400;font-size:.85rem;white-space:nowrap}
.mlist{padding:4px 12px 12px}
.matter{border-top:1px solid var(--line);padding:10px 4px}
.matter .h{display:flex;gap:8px;align-items:center;flex-wrap:wrap;font-size:.9rem}
.badge{background:#eef6f1;color:var(--g);border-radius:6px;padding:1px 7px;font-weight:600;font-size:.78rem}
.year{color:var(--mut)} .norma{background:#d9f0e3;color:#16633d;border-radius:6px;padding:1px 7px;font-size:.75rem}
.ef{color:var(--amber);font-size:.78rem} .matter p{margin:6px 0 4px;font-size:.92rem}
.matter a{color:var(--g);font-size:.85rem}
#busca{width:100%;padding:11px 14px;border:1px solid var(--line);border-radius:10px;font:inherit;margin:6px 0 12px}
.box{background:#fff;border:1px solid var(--line);border-left:4px solid var(--g2);border-radius:10px;padding:14px 16px;margin:14px 0}
.bars2 .row{display:flex;align-items:center;gap:8px;margin:6px 0;font-size:.85rem}
.bars2 .lab{width:220px;flex:none;text-align:right;color:var(--mut)}
.bars2 .b{height:15px;border-radius:3px}
footer{background:#16332a;color:#dfece6;padding:22px;margin-top:26px;font-size:.85rem}
small{color:var(--mut)}
@media(max-width:720px){
  header{padding:22px 16px} header h1{font-size:1.3rem}
  .tabs .wrap{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;gap:0;padding:0 10px}
  .tab{padding:11px 12px;font-size:.88rem;flex:0 0 auto}
  .wrap{padding:0 16px} .bars2 .lab{width:120px}
}
</style></head><body>
<input class=tabr type=radio name=tab id=t0 checked>
<input class=tabr type=radio name=tab id=t1>
<input class=tabr type=radio name=tab id=t2>
<header><div class=wrap>
<h1>Análise da produção legislativa do Senado Federal, 2017 a 2026</h1>
<p>O que o Senado aprova e como isso tange a realidade do brasileiro.</p>
</div></header>
<div class=tabs><div class=wrap>
<label class=tab for=t0>Panorama</label>
<label class=tab for=t1>Materialidade</label>
<label class=tab for=t2>Navegar por tema</label>
</div></div>
<div class=wrap>
<section class="panel" id=p0>
<h2>Panorama</h2>
<div class=kpis>
<div class=kpi><b id=kt></b><span>matérias substantivas aprovadas no período</span></div>
<div class=kpi><b id=kn></b><span>viraram norma jurídica</span></div>
<div class=kpi><b id=ktem></b><span>grandes temas</span></div>
</div>
<div class=box><b>Dois recortes diferentes do mesmo conjunto.</b> Uma matéria é <i>apresentada</i> num ano e
<i>deliberada</i> (aprovada) em outro, muitas vezes anos depois. Por isso os dois gráficos abaixo somam o mesmo
total, mas distribuem esse total ao longo do tempo de formas distintas: o primeiro responde "de que safra vem
o que foi aprovado", o segundo responde "quanto o Senado aprovou naquele ano".</div>
<div class=card><h3>1. Matérias aprovadas, por ano de <u>apresentação</u></h3><svg id=cAprov viewBox="0 0 640 260"></svg>
<small>Ano em que a matéria foi proposta &mdash; a aprovação pode ter ocorrido em qualquer ano posterior.
Os anos mais recentes ficam subestimados: parte das matérias ainda tramita e ainda não foi aprovada.</small></div>
<div class=card><h3>2. Matérias aprovadas, por ano da <u>deliberação</u></h3><svg id=cDelib viewBox="0 0 640 260"></svg>
<small>Ano em que o Senado efetivamente deliberou e aprovou a matéria &mdash; é a medida de produção do ano.
Como o recorte só inclui matérias apresentadas de 2017 em diante, 2017 e 2018 ficam subestimados: o que foi
aprovado nesses anos mas proposto antes de 2017 está fora da base.</small></div>
<div class=card><h3>3. Esforço legislativo por ano de apresentação</h3><svg id=cEsf viewBox="0 0 640 260"></svg>
<small>Esforço = emendas + relatorias + peso do tipo (PEC e PLP pesam mais). Mede deliberação, não apenas contagem.</small></div>
</section>

<section class="panel" id=p1>
<h2>Materialidade: contagem não é esforço</h2>
<p>Contar leis trata uma concessão de rádio, que entra e sai sem debate, igual a uma reforma que passa anos.
Medir por tempo também engana. A leitura honesta pondera pelo <b>esforço de deliberação</b> (emendas, relatorias
e peso do tipo). Comparando a fatia de cada grupo na contagem e no esforço:</p>
<div class=card><div class=bars2 id=grp></div></div>
<div class=box>Um terço do que o Senado aprova, pela contagem, é procedimento e símbolo (rádio, TV e homenagens).
Ponderado por esforço, esse peso cai bastante, e a legislação que toca o cotidiano do brasileiro
(saúde, educação, segurança, trabalho, direitos) e a pauta econômica passam a dominar o trabalho real.</div>
<h3>Por tema: contagem e esforço</h3>
<div class=tw><table><thead><tr><th>Tema</th><th>Aprovadas</th><th>% da contagem</th><th>% do esforço</th></tr></thead><tbody id=ttema></tbody></table></div>
</section>

<section class="panel" id=p2>
<h2>Navegar por tema</h2>
<p>Busque por palavra (ex.: "saúde", "imposto", "internet") ou abra um tema para ver as matérias aprovadas.</p>
<input id=busca placeholder="Buscar nas ementas e identificações...">
<div id=nav></div>
</section>
</div>
<footer><div class=wrap>
Fonte: dados abertos do Senado Federal. Recorte: proposições substantivas (PL, PLP, PEC, PDL, MPV, PRS)
com situação de aprovação, <b>apresentadas</b> entre 2017 e 2026 (a deliberação que as aprovou pode ter ocorrido
em qualquer ano do período). Classificação temática por palavras-chave na ementa.
</div></footer>
<script>
const D=__DATA__;
const fmt=n=>n.toLocaleString('pt-BR');
document.getElementById('kt').textContent=fmt(D.total);
document.getElementById('kn').textContent=D.norma+'%';
document.getElementById('ktem').textContent=D.temas.length;

function barChart(id,labels,values,color,escala){
  const W=640,H=260,ml=52,mr=12,mt=12,mb=34,n=values.length;
  const max=Math.max(1,escala||0,...values), bw=(W-ml-mr)/n*0.62, gap=(W-ml-mr)/n;
  const Y=v=>H-mb-(v/max)*(H-mt-mb);
  let s=`<line x1="${ml}" y1="${H-mb}" x2="${W-mr}" y2="${H-mb}" stroke="#ccc"></line>`;
  [0,.5,1].forEach(f=>{const v=max*f,y=Y(v);s+=`<line x1="${ml}" y1="${y}" x2="${W-mr}" y2="${y}" stroke="#eee"></line><text x="${ml-6}" y="${y+3}" font-size="10" text-anchor="end" fill="#5b6b62">${fmt(Math.round(v))}</text>`;});
  values.forEach((v,i)=>{const x=ml+gap*i+(gap-bw)/2,y=Y(v);s+=`<rect x="${x}" y="${y}" width="${bw}" height="${H-mb-y}" fill="${color}" rx="2"></rect><text x="${x+bw/2}" y="${H-mb+15}" font-size="10" text-anchor="middle" fill="#5b6b62">${labels[i]}</text><text x="${x+bw/2}" y="${y-4}" font-size="9" text-anchor="middle" fill="#1c2b22">${fmt(v)}</text>`;});
  document.getElementById(id).innerHTML=s;
}
// os dois primeiros gráficos compartilham a mesma escala do eixo Y, para comparação visual honesta
const maxAno=Math.max(...D.aprov,...D.delib);
barChart('cAprov',D.anos,D.aprov,'#2e9e63',maxAno);
barChart('cDelib',D.anos,D.delib,'#1f7a4d',maxAno);
barChart('cEsf',D.anos,D.esf,'#b8702a');

// materialidade
const gm=Math.max(...D.grupos.map(g=>Math.max(g.pc,g.pe)));
document.getElementById('grp').innerHTML='<div class=row><span class=lab></span><span style="font-size:.78rem;color:#5b6b62">contagem (verde) x esforço (âmbar)</span></div>'+
 D.grupos.map(g=>`<div class=row><span class=lab>${g.g}</span><span class=b style="width:${220*g.pc/gm}px;background:#2e9e63"></span><span>${g.pc}%</span></div>
 <div class=row><span class=lab></span><span class=b style="width:${220*g.pe/gm}px;background:#b8702a"></span><span>${g.pe}%</span></div>`).join('');
document.getElementById('ttema').innerHTML=D.temas.map(t=>`<tr><td>${t.nome}</td><td>${fmt(t.n)}</td><td>${(100*t.n/D.total).toFixed(1)}%</td><td>${(100*t.ef/D.temas.reduce((a,b)=>a+b.ef,0)).toFixed(1)}%</td></tr>`).join('');

// navegar por tema + busca
function matterHTML(m){return `<div class=matter><div class=h><span class=badge>${m.tp}</span><b>${m.id||''}</b><span class=year>${m.a||''}</span>${m.n?'<span class=norma>virou lei</span>':''}<span class=ef>esforço ${m.ef}</span></div><p>${(m.e||'').replace(/</g,'&lt;')}</p>${m.u?`<a href="${m.u}" target=_blank>ver no Senado</a>`:''}</div>`;}
const byTema={}; D.matters.forEach(m=>{(byTema[m.tm]=byTema[m.tm]||[]).push(m);});
function renderAccordion(){
  document.getElementById('nav').innerHTML=D.temas.map(t=>{
    const ms=byTema[t.nome]||[];
    return `<details class=acc><summary>${t.nome}<span class=meta>${fmt(t.n)} matérias</span></summary><div class=mlist>`+
      ms.slice(0,400).map(matterHTML).join('')+(ms.length>400?`<p><small>mostrando 400 de ${fmt(ms.length)}; refine pela busca</small></p>`:'')+`</div></details>`;
  }).join('');
}
function renderBusca(q){
  q=q.toLowerCase();
  const res=D.matters.filter(m=>(m.e||'').toLowerCase().includes(q)||(m.id||'').toLowerCase().includes(q));
  const nav=document.getElementById('nav');
  if(!res.length){nav.innerHTML='<p><small>Nada encontrado.</small></p>';return;}
  nav.innerHTML=`<p><small>${fmt(res.length)} matérias encontradas${res.length>400?' (mostrando 400)':''}</small></p>`+res.slice(0,400).map(matterHTML).join('');
}
renderAccordion();
let tmr; document.getElementById('busca').addEventListener('input',e=>{clearTimeout(tmr);const q=e.target.value.trim();
  tmr=setTimeout(()=>{ q.length? renderBusca(q) : renderAccordion(); },180);});
</script></body></html>"""
out=os.path.join(ROOT,"ANALISE_SENADO.html")
open(out,"w",encoding="utf-8").write(HTML.replace("__DATA__",DATA_JS))
print(f"-> {out} ({len(HTML)//1024} KB base + dados)")
