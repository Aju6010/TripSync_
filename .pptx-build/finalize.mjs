import path from 'node:path';
import { pathToFileURL } from 'node:url';
const workspaceDir = process.cwd();
const skillDir = 'C:/Users/ajuel/.codex/plugins/cache/openai-primary-runtime/presentations/26.1210.11222/skills/presentations';
const deps = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies';
const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, 'container_tools/artifact_tool_utils.mjs')).href);
const report = await finalizePresentation({
 workspaceDir,
 candidatePath: path.join(workspaceDir, '.pptx-build/candidate.pptx'),
 finalPath: path.join(workspaceDir, '.pptx-build/TripSync_Project_Presentation_Final.pptx'),
 pythonExecutable: path.join(deps, 'python/python.exe'),
 integrityValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs: ['--expected-slide-size-emu','12191695,6858000','--validate-bullet-geometry'],
 requestedContentSlideCount: 18,
 requiredNativeTableOwnerSlides: [],
 requiredNativeChartOwnerSlides: [],
 fontPolicy: {basis:'design',families:['Arial']},
 verifyArtifactToolImport: true,
 receiptPath: path.join(workspaceDir, 'docs/TripSync_Project_Presentation_Final.validation.json'),
});
console.log(JSON.stringify(report,null,2));

