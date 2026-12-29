// Boflex, colecao Produtos: links de relacionadosLista e categoriaUrl.
// Correr com o Wix MCP (ExecuteWixAPI, hasMutations true) no site Boflex.
// ESTADO a 29/12/2026: os links ficaram RELATIVOS, porque o site provisorio vive em /boflex
// e um link com "/" a frente sai da pasta do site (dava 404):
//   relacionadosLista: "- [Tampa](tampa)"   (relativo a pagina de produto, serve qualquer prefixo)
//   categoriaUrl:      "../caminhos-de-cabos"
// O codigo abaixo e a versao antiga, que escreve um prefixo absoluto. Para voltar a por relativo:
//   rel.replace(/\]\(\/[^\/)]+\/([^)]+)\)/g, "]($1)")  e  categoriaUrl = ".." + categoriaUrl
// PREFIX tem de ser o prefixo real da pagina de item (a pasta em pages/<prefixo>/[...]).
async () => {
  const PREFIX = "/produtos-1/";
  const q = await wix.request({
    method: "POST",
    url: "https://www.wixapis.com/wix-data/v2/items/query",
    body: {
      dataCollectionId: "Produtos",
      query: {
        paging: {
          limit: 100
        }
      }
    }
  });
  const items = q.data.dataItems || [];
  const slugs = new Set(items.map((x) => x.data.slug));
  const patches = [];
  const missing = [];
  for (const it of items) {
    const cur = it.data.relacionadosLista || "";
    const next = cur.replace(/\]\(\/[^\/)]+\/([^)]+)\)/g, (m, s) => {
      if (!slugs.has(s)) {
        missing.push(it.data.slug + " -> " + s);
      }
      return "](" + PREFIX + s + ")";
    });
    if (next !== cur) {
      patches.push({
        dataItemId: it.id,
        fieldModifications: [
          {
            fieldPath: "relacionadosLista",
            action: "SET_FIELD",
            setFieldOptions: {
              value: next
            }
          }
        ]
      });
    }
  }
  let ok = 0;
  const fails = [];
  // o bulk patch aceita poucos itens de cada vez: blocos de 10
  for (let i = 0; i < patches.length; i += 10) {
    const r = await wix.request({
      method: "POST",
      url: "https://www.wixapis.com/wix-data/v2/bulk/items/patch",
      body: {
        dataCollectionId: "Produtos",
        patches: patches.slice(i, i + 10)
      }
    });
    for (const x of r.data.results || []) {
      if (x.itemMetadata && x.itemMetadata.success) {
        ok++;
      } else {
        fails.push(JSON.stringify(x).slice(0, 200));
      }
    }
  }
  return {
    total: items.length,
    toPatch: patches.length,
    ok: ok,
    fails: fails.slice(0, 3),
    missingTargets: missing.slice(0, 10)
  };
}
