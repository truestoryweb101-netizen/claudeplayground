// Boflex, colecao Produtos: repoe o prefixo dos links em relacionadosLista.
// Correr com o Wix MCP (ExecuteWixAPI, hasMutations true) no site Boflex.
// O campo guarda uma lista Markdown: "- [Tampa](/produtos-1/tampa)".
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
