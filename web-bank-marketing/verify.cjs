/* Verificación del contenido y controles en DOM simulado; no sustituye revisión visual. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),crypto=require('crypto');
const {JSDOM}=require('../tmp/site-qa/node_modules/jsdom');
const root=path.join(__dirname,'dist'),html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const dom=new JSDOM(html,{url:'http://localhost:8088/',runScripts:'outside-only',pretendToBeVisual:true});
const w=dom.window;w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=()=>{};w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute('open','')};w.HTMLDialogElement.prototype.close=function(){this.removeAttribute('open')};
w.eval(fs.readFileSync(path.join(root,'report-data.js'),'utf8'));w.eval(fs.readFileSync(path.join(root,'app.js'),'utf8'));
const D=w.REPORT, doc=w.document,$=id=>doc.getElementById(id),wait=ms=>new Promise(r=>setTimeout(r,ms)),checks=[];
function check(name,fn){fn();checks.push(name)}
async function route(hash){w.location.hash=hash;await wait(15)}
(async()=>{
check('18 apartados y 6 capítulos complementarios',()=>{assert.equal(D.chapters.filter(c=>c.number).length,18);assert.equal(D.chapters.length,24)});
let nImages=0,nTables=0,nCodes=0;
for(const c of D.chapters){await route(c.id);assert.equal($('chapter-title').textContent,c.title);assert.equal($('document').hidden,false);for(const b of c.blocks){if(b.type==='image'){assert(fs.existsSync(path.join(root,b.src)));nImages++}if(b.type==='table')nTables++;if(b.type==='code')nCodes++}}
check('Navegación completa; 21 imágenes y 22 tablas en orden',()=>{assert.equal(nImages,21);assert.equal(nTables,22);assert.equal(nCodes,15)});
await route('seccion-9');check('Figura ampliable y cierre',()=>{const b=doc.querySelector('#chapter-body figure button');b.click();assert($('lightbox').hasAttribute('open'));assert($('full-image').getAttribute('src'));$('close-lightbox').click();assert(!$('lightbox').hasAttribute('open'))});
check('Filtro de evidencias activable',()=>{$('toggle-evidence').click();assert(doc.body.classList.contains('evidence-only'))});
await route('seccion-1');check('Cambio de apartado restablece el contenido',()=>assert(!doc.body.classList.contains('evidence-only')));
await route('explorador');
for(const option of $('category').options){$('category').value=option.value;$('category').dispatchEvent(new w.Event('change'));const rows=D.data.categories.filter(r=>r.column===option.value);assert.equal($('category-chart').querySelectorAll('rect').length,rows.length);assert.equal($('category-table').querySelectorAll('tbody tr').length,rows.length)}
check('Tasas y denominadores para todas las variables categóricas',()=>{const s=D.data.categories.find(r=>r.column==='job'&&r.category==='student');assert.equal(Number(s.yes),275);assert.equal(Number(s.n),875)});
for(const option of $('numeric').options){$('numeric').value=option.value;$('numeric').dispatchEvent(new w.Event('change'));assert(!$('histogram-chart').innerHTML.includes('NaN'));assert.equal($('histogram-chart').querySelectorAll('rect').length,D.data.histograms.filter(r=>r.column===option.value).length)}
check('Histogramas de todas las variables sin valores SVG inválidos',()=>assert($('histogram-chart').querySelector('svg')));
$('hist-class').value='yes';$('hist-class').dispatchEvent(new w.Event('change'));check('Filtro por clase en distribución',()=>assert.equal($('histogram-chart').querySelectorAll('rect').length,D.data.histograms.filter(r=>r.column===$('numeric').value&&r.y==='yes').length));
for(const mod of ['LR','RF'])for(const op of ['default','validation_f1']){$('model').value=mod;$('operating').value=op;$('model').dispatchEvent(new w.Event('change'));const r=D.data.metrics.find(r=>r.model===mod&&r.operating_point===op);assert($('model-reading').textContent.includes(Number(r.TP).toLocaleString('es-PE')));assert.equal($('metrics').querySelectorAll('strong').length,5);assert($('matrix').textContent.includes(Number(r.TN).toLocaleString('es-PE')))}
check('Métricas y matrices de las cuatro configuraciones reales',()=>assert.equal($('metrics-table').querySelectorAll('tbody tr').length,D.data.metrics.length));
for(const mod of ['LR','RF']){$('threshold-model').value=mod;$('threshold-model').dispatchEvent(new w.Event('change'));for(let i=0;i<13;i++){$('threshold').value=i;$('threshold').dispatchEvent(new w.Event('input'));assert(!$('threshold-chart').innerHTML.includes('NaN'));assert($('threshold-reading').textContent.includes('32,873'))}}
check('26 puntos de umbral OOF; sin interpolaciones o reentrenamiento',()=>assert.equal($('threshold-table').querySelectorAll('tbody tr').length,13));
$('search').value='logico';$('search').dispatchEvent(new w.Event('input'));await wait(250);check('Búsqueda sin acentos',()=>assert($('matches').textContent.includes('Modelo lógico')));
$('search').value='zzzzinexistente';$('search').dispatchEvent(new w.Event('input'));await wait(250);check('Estado de búsqueda sin resultados',()=>assert($('search-count').textContent.startsWith('No hay coincidencias')));
check('Enlaces locales y descargas existentes',()=>{for(const el of doc.querySelectorAll('a[href],script[src],link[href]')){const attr=el.getAttribute(el.tagName==='SCRIPT'?'src':'href');if(!attr||attr.startsWith('#')||/^https?:/.test(attr))continue;assert(fs.existsSync(path.join(root,attr)),attr)}});
check('Word y ZIP sin modificaciones',()=>{for(const name of ['Informe_Big_Data_Bank_Marketing.docx','Evidencias_Big_Data.zip']){const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');assert.equal(sha(path.join(root,'downloads',name)),sha(path.join(__dirname,'../output',name)))}});
const report={passed:checks.length,checks,sections:18,images:nImages,tables:nTables,code_or_monospaced_blocks:nCodes,environment:'jsdom 26.1.0; comprobación funcional sin motor de renderizado',visual_review:'Pendiente: el navegador requiere una política de red de la aplicación',timestamp:new Date().toISOString()};fs.writeFileSync(path.join(root,'data/site-validation.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));w.close();
})().catch(error=>{console.error(error);w.close();process.exitCode=1});
