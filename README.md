# analise_senado — HTML autônomo sobre a produção legislativa do Senado (2017–2026)

Análise independente (sem qualquer menção a candidaturas) do que o Senado aprovou e como isso
tange a realidade do brasileiro.

- `ANALISE_SENADO.html` — arquivo único e autocontido (dados embutidos). Três abas:
  1. **Panorama** — matérias aprovadas por ano e esforço legislativo por ano.
  2. **Materialidade** — contagem × esforço por grupo e por tema.
  3. **Navegar por tema** — accordion por tema, expansível até as matérias (PLs), com caixa de busca.
- `gerar_analise_senado.py` — gera o HTML a partir dos dados do estudo (`../pesquisa_senado/dados`).

Fonte: dados abertos do Senado Federal. Recorte: proposições substantivas com situação de aprovação,
2017–2026. Esforço = emendas + relatorias + peso do tipo.
