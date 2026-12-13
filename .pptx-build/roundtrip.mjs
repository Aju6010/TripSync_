import { FileBlob, PresentationFile } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const src = 'docs/TripSync_Project_Presentation.pptx';
const out = '.pptx-build/TripSync_artifact_roundtrip.pptx';
const deck = await PresentationFile.importPptx(await FileBlob.load(src));
console.log('slides', deck.slides.items.length);
const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(out);
console.log('saved',out);

