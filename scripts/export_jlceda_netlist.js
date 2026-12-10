// Read-only CLI snippet. One schematic sheet only; abort on ambiguous scope.
const projectPath = __CLI__.args?.projectPath;
if (!projectPath) throw Error('Expected explicit projectPath');
const normalize = value => String(value).replace(/\\+/g, '/').replace(/\/+/g, '/').replace(/\/+$/g, '').toLowerCase();
const requestedDirectory = normalize(projectPath).replace(/\/[^/]+$/, '');
// `open` returns before the new render has finished its initial project load.
if (await eda.dmt_Project.getReadyState(projectPath) === 'loading')
  await eda.dmt_Project.waitForReady(projectPath, 20000);
const current = await eda.dmt_Project.getCurrentProjectInfo();
const workspace = await eda.dmt_Workspace.getWorkspaceTree();
const matches = [];
for (const team of workspace?.teams || []) {
  for (const project of team.projects || []) {
    if (__CLI__.args?.projectId
      ? project.uuid === __CLI__.args.projectId
      : normalize(team.uuid + '/' + project.name) === requestedDirectory) matches.push(project);
  }
}
if (current && normalize(current.teamUuid + '/' + current.name) === requestedDirectory
    && (!__CLI__.args?.projectId || current.uuid === __CLI__.args.projectId)) {
  matches.splice(0, matches.length, current);
}
if (matches.length !== 1) throw Error('Select exactly one indexed project; pass projectId if names are ambiguous');
const projectId = matches[0].uuid;
if (current?.uuid !== projectId) await eda.dmt_Project.openProject(projectId);
if (!(await eda.dmt_Project.waitForReady(projectId, 20000))) throw Error('Project not ready');
const loaded = await eda.dmt_Project.getCurrentProjectInfo();
if (loaded?.uuid !== projectId) throw Error('Wrong project loaded');
if (normalize(loaded.teamUuid + '/' + loaded.name) !== requestedDirectory)
  throw Error('Loaded project does not match the requested directory');
const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
if (!Array.isArray(pages) || pages.length !== 1) throw Error('Expected exactly one schematic sheet');
const page = pages[0];
const tab = await eda.dmt_EditorControl.openDocument(page.uuid);
if (!tab) throw Error('Could not open schematic sheet');
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
if (ready === false || ready?.ok === false || ready?.ready === false) throw Error('Schematic not ready');
if (!(await eda.dmt_EditorControl.activateDocument(tab))) throw Error('Could not activate schematic');
const state = await eda.sch_Document.waitForAllDocsConsistent({timeoutMs: 20000});
if (state === false || state?.ok === false || state?.ready === false) throw Error('Schematic inconsistent');
const f = await eda.sch_ManufactureData.getNetlistFile('interfacegate', 'EasyEDA');
if (!f || typeof f.text !== 'function') throw Error('Netlist export not returned');
return {projectId, sheet: {uuid: page.uuid, name: page.name}, enet: await f.text()};
