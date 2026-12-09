import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const SKILL=process.env.PRESENTATIONS_SKILL_DIR;
const MOD=process.env.RUNTIME_NODE_MODULES;
const PYTHON=process.env.RUNTIME_PYTHON;
if(!SKILL||!MOD||!PYTHON)throw new Error('Set the three documented runtime environment variables.');
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')));
const {PresentationFile,FileBlob}=await import(pathToFileURL(path.join(MOD,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const finalPath=path.join(ROOT,'presentation/MachineGuard_AI_Presentation.pptx');
const result=await finalizePresentation({
 workspaceDir:ROOT,candidatePath:path.join(ROOT,'.work/presentation/candidate-polished.pptx'),finalPath,
 pythonExecutable:PYTHON,
 integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),
 explicitTotalSlideCount:28,
 requiredNativeChartOwnerSlides:[4,9,14,16,26,28],requiredNativeTableOwnerSlides:[],
 nativeChartContracts:['4:1:percent-distribution'],materializeLiteralChartWorkbooks:false,
 layoutArgs:['--expected-slide-size-emu','18288000,10287000','--validate-bullet-geometry'],
 fontPolicy:{basis:'user_request',families:['Arial','Bahnschrift','Consolas'],
 requestQuote:'Titres : Space Grotesk, Manrope ou équivalent. Corps : Inter, Aptos ou équivalent. Code : JetBrains Mono ou équivalent.'},
 verifyArtifactToolImport:true,
 receiptPath:path.join(ROOT,`.work/presentation/validation-${Date.now()}.json`)
});
await fs.copyFile(result.receiptPath,path.join(ROOT,'.work/presentation/package_validation.json'));
console.log('Finalized:',result.finalPath);
// Round-trip the saved editable PowerPoint before producing the review PDF.
const reopened=await PresentationFile.importPptx(await FileBlob.load(finalPath));
console.log(`Reopened final PPTX: ${reopened.slides.items.length} slides. Use export_powerpoint.ps1 for native PDF and previews.`);
