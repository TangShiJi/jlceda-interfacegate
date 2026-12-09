// Read-only CLI snippet. One schematic sheet only; abort on ambiguous scope.
const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
if (!Array.isArray(pages) || pages.length !== 1) throw Error('Expected exactly one schematic sheet');
const page = pages[0];
const tab = await eda.dmt_EditorControl.openDocument(page.uuid);
if (!tab) throw Error('Could not open schematic sheet');
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 8000);
if (ready === false || ready?.ok === false || ready?.ready === false) throw Error('Schematic not ready');
const state = await eda.sch_Document.waitForAllDocsConsistent({timeoutMs: 8000});
if (state === false || state?.ok === false || state?.ready === false) throw Error('Schematic inconsistent');
const f = await eda.sch_ManufactureData.getNetlistFile('interfacegate', 'EasyEDA');
if (!f || !f.name.endsWith('.enet')) throw Error('Expected .enet export');
return {sheet: {uuid: page.uuid, name: page.name}, enet: await f.text()};
