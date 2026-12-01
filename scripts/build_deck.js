const pptxgen = require('pptxgenjs');
const { imageSizingContain, autoFontSize, warnIfSlideElementsOutOfBounds } = require('/home/oai/skills/slides/pptxgenjs_helpers');
const path = require('path');
const fs = require('fs');
const pptx = new pptxgen();
pptx.layout = 'LAYOUT_WIDE';
pptx.author='PhysKG research prototype';
pptx.subject='Математический граф зависимостей Physlib: модель, реализация, запросы';
pptx.title='PhysKG: от Lean к графу и онтологической проекции';
pptx.lang='ru-RU';
pptx.theme={headFontFace:'Arial',bodyFontFace:'Arial',lang:'ru-RU'};
const W=13.333333,H=7.5;
const C={NAVY:'1B2C48',BLUE:'2E6F9F',ORANGE:'C4773C',GREEN:'327C67',INK:'20324A',MUTED:'6F8094',BG:'F9FAFC',LINE:'DCE4ED',LBG:'EEF4FA',WHITE:'FFFFFF',TINT:'F4F7FA',PBLUE:'DCECF7',PINK:'F8EFE9'};
const ROOT=path.resolve(__dirname,'..');
const FIG=f=>path.join(ROOT,'figures',f);
const OUT=path.join(ROOT,'presentation','PhysKG_физика_в_графе.pptx');
const ST=pptx.ShapeType;
function addText(slide,text,x,y,w,h,options={}){
  const fs0=options.fontSize||15;
  slide.addText(text,{x,y,w,h,fontFace:'Arial',color:C.INK,margin:0,breakLine:false,
    valign:'mid',fontSize:fs0,fit:'shrink',...options});
}
function rounded(slide,x,y,w,h,fill=C.WHITE,border=C.LINE,r=0.15){
  slide.addShape(ST.roundRect,{x,y,w,h,rectRadius:r,fill:{color:fill},line:{color:border,width:.8},radius:r});
}
function notes(slide,text,urls=[]){
  slide.addNotes(`${text}\n\n[Sources]\n${urls.map(x=>x).join('\n')}`);
}
function base(title,section='РЕЗУЛЬТАТ',subtitle=''){
  const s=pptx.addSlide();s.background={color:C.BG};
  s.addShape(ST.rect,{x:0,y:0,w:W,h:.085,fill:{color:C.NAVY},line:{color:C.NAVY}});
  addText(s,section.toUpperCase(),.48,.27,5,.24,{fontSize:10,bold:true,color:C.ORANGE,charSpacing:2});
  addText(s,title,.48,.62,12.4,.65,{fontSize:26,bold:true,color:C.NAVY});
  if(subtitle)addText(s,subtitle,.51,1.29,12.12,.45,{fontSize:12.6,color:C.MUTED});
  s.addShape(ST.line,{x:.48,y:7.11,w:12.37,h:0,line:{color:C.LINE,width:1}});
  addText(s,'PHYSLIB  ·  Исследовательский прототип  ·  2026',.48,7.18,8,.16,{fontSize:8.5,color:C.MUTED});
  addText(s,`${pptx._slides.length}`,12.3,7.18,.5,.17,{fontSize:9,color:C.MUTED,align:'right'});
  return s;
}
function card(slide,x,y,w,h,heading,body,{fill=C.WHITE,headColor=C.NAVY,bodySize=14.5}={}){
  rounded(slide,x,y,w,h,fill,C.LINE);
  addText(slide,heading,x+.21,y+.17,w-.42,.48,{fontSize:17,bold:true,color:headColor});
  addText(slide,body,x+.21,y+.70,w-.42,h-.87,{fontSize:bodySize,color:C.INK,valign:'top',breakLine:false});
}
function code(slide,text,x,y,w,h,fs=14){
  rounded(slide,x,y,w,h,'F1F5FA','CBD8E5');
  addText(slide,text,x+.19,y+.14,w-.38,h-.28,{fontFace:'DejaVu Sans Mono',fontSize:fs,color:C.NAVY,valign:'top',breakLine:false});
}
function pill(slide,label,x,y,w,color=C.BLUE){
  rounded(slide,x,y,w,.42,'F3F6F9',color);
  addText(slide,label,x+.1,y+.03,w-.20,.33,{fontSize:12.5,color:color,bold:true,align:'center'});
}
// Title
{
 const s=pptx.addSlide();s.background={color:C.NAVY};
 s.addShape(ST.rect,{x:0,y:0,w:.14,h:H,fill:{color:C.ORANGE},line:{color:C.ORANGE}});
 addText(s,'ПЕРЕРАБОТАННЫЙ ПЕРВЫЙ ЭКСПЕРИМЕНТ',.57,.64,6.0,.3,{fontSize:12,bold:true,color:'F9C6A0',charSpacing:1.4});
 addText(s,'От исходников Lean к\nоперациональному графу\nзнаний Physlib',.57,1.27,6.55,2.5,{fontSize:33,bold:true,color:C.WHITE,breakLine:false});
 addText(s,'Типизированные зависимости • RDF • GraphML • запросы для AI-агентов',.60,4.16,5.8,1.05,{fontSize:15,color:'D1DFEE'});
 addText(s,'Физический пример: сохранение энергии гармонического осциллятора',.60,6.38,6.7,.52,{fontSize:13.4,color:'D5E1EC'});
 rounded(s,7.13,1.27,5.62,4.52,'FFFFFF','DDE7F0');
 s.addImage({path:FIG('case_5_edges.png'),...imageSizingContain(FIG('case_5_edges.png'),7.23,1.42,5.42,4.28)});
 notes(s,'Тезис: результат — не HTML, а исполняемый типизированный граф и онтологическая проекция, для которых построены операции и экспорты. Демо: Physlib, энергетическая лемма.',[
 'Physlib: https://github.com/leanprover-community/physlib',
 'User supplied: seminar-physlib-kg.zip, out/graph.json, physlib/Physlib/.../Basic.lean']);
}
// glossary
{
 const s=base('Что именно представляет собой объект в Lean 4','ТЕРМИНЫ','Сначала различим синтаксис формальной библиотеки и научное понятие.');
 const blocks=[
  ['def — определение','Именованное определение функции, величины или другой конструкции Lean.\nПример: `def energy` в Basic.lean:204.'],
  ['lemma / theorem','Именованные утверждения с формулировкой и доказательством; проверяются системой Lean.\nПример: лемма сохранения энергии:554.'],
  ['structure / class','Типы структур и классов типов. Пример: структура HarmonicOscillator:122.'],
  ['Научный концепт','«Энергия» — физическое понятие. Имя `energy` в Lean — его определённая формализация, не тождественная концепту сама по себе.'],
 ];
 blocks.forEach((x,i)=>card(s,.5+(i%2)*6.35,1.95+Math.floor(i/2)*2.42,6.05,2.15,x[0],x[1],{fill:i===3?'F5F2ED':'FFFFFF',bodySize:15}));
 notes(s,'Не смешивать слово, научное понятие и декларацию. В формальной системе theorem и lemma проверяются одним логическим ядром, различаются ролью/представлением.',[
 'Physlib source Basic.lean:122,204,554', 'Lean 4 manual: https://lean-lang.org/']);
}
// difference
{
 const s=base('Чем граф отличается от онтологии','ОПРЕДЕЛЕНИЯ','Граф — конкретные объекты и отношения; онтология — схема классов, ролей и ограничений.');
 card(s,.54,1.90,5.87,3.85,'Граф зависимостей','Вершина = конкретное объявление Lean.\n\nРебро = конкретная направленная связь A → B, читаем «A упоминает B».\n\nРёбра типизированы: usesInType, usesInValue.',{bodySize:17});
 card(s,6.90,1.90,5.86,3.85,'Онтологическая модель','Классы: Entity, Lemma, Theorem, Definition, Domain.\n\nСвойства: studiedIn, hasRepresentation, usesInType, usesInValue.\n\nЭкземпляры из Physlib связываются с этой схемой.',{bodySize:17});
 addText(s,'Важная граница: наш RDF реализует минимальную схему по мотивам SciLib, но не полную SciLib OWL 2 DL.',.65,6.12,11.85,.47,{fontSize:14,color:C.ORANGE,bold:true});
 notes(s,'Граф и онтология — разные уровни. Онтология TBox/схема; конкретные объекты и отношения ABox. Так объясняется реальная роль RDF в проекте.',[
 'Khalov, Ataeva, Tuchkova, Multi-Level Knowledge Graph for Formal Mathematics, pp.4-8']);
}
// paper comparison
{
 const s=base('Что уже сделано для Mathlib и что повторяем для Physlib','ЛИТЕРАТУРА','По статье Khalov–Ataeva–Tuchkova и презентации SciLibRu: не «красивый граф», а материализация знаний.');
 const cols=[
  ['1', 'Mathlib / JIXIA', 'Анализ элаборированных данных, типы утверждений и ссылки.'],
  ['2', 'SciLib OWL / RDF', 'Классы, области, формы представления, типизированные отношения.'],
  ['3', 'Запросы и агент', 'SPARQL, поиск окрестности, получение контекста для модели.'],
 ];
 cols.forEach((x,i)=>{
   const x0=.52+i*4.27; rounded(s,x0,2.08,4.03,2.8,'FFFFFF',C.LINE);
   addText(s,x[0],x0+.20,2.36,.58,.55,{fontSize:31,bold:true,color:C.ORANGE});
   addText(s,x[1],x0+.20,3.02,3.6,.5,{fontSize:19,bold:true,color:C.NAVY});
   addText(s,x[2],x0+.20,3.69,3.6,.81,{fontSize:15,color:C.MUTED,valign:'top'});
 });
 rounded(s,.55,5.30,12.18,.96,C.LBG,'C3D8E7');
 addText(s,'В PhysKG сейчас выполнены графовая модель + RDF + запросы. Анализ JIXIA / проверка Lean — ещё не выполнены.',.81,5.55,11.62,.46,{fontSize:16,bold:true,color:C.NAVY});
 notes(s,'В статье Mathlib вводится JIXIA, сопоставляются классы SciLib, строится RDF-граф и проверяется graph-structured premise retrieval. Наш результат пока ограничен источниками лексического экстрактора; нельзя выдавать аналог Mathlib за уже полностью выполненный.',[
 'Khalov, Ataeva, Tuchkova. Multi-Level Knowledge Graph for Formal Mathematics. Sec. 3-6.',
 'IPU_multi_Presentation_fin.pdf, slides 37-39 and 51-55.',
 'JIXIA: https://github.com/frenzymath/jixia']);
}
// task
{
 const s=base('Постановка задачи: вход → модель → проверяемый запрос','ПОСТАНОВКА','Цель — исполняемое и переносимое представление зависимостей физических объявлений.');
 card(s,.54,1.90,3.9,3.75,'Дано','Исходные данные Physlib на фиксированном коммите.\n\nLean-файлы, сохранённые метаданные объявлений и кандидатные ссылки.',{bodySize:16});
 card(s,4.70,1.90,3.9,3.75,'Построить','Типизированный G = (V,E,s,t,τ,α,ρ).\n\nДекларации с атрибутами и направленные ссылки двух типов.',{bodySize:16});
 card(s,8.86,1.90,3.9,3.75,'Показать','Практические операции: зависимости, обратная область влияния, путь, контекст агента, SPARQL.',{bodySize:16});
 addText(s,'Критерий первой сдачи: граф загружается как объект, запросы воспроизводимы, результат трассируется к исходнику.',.60,6.17,12,.52,{fontSize:15.6,bold:true,color:C.GREEN});
 notes(s,'Формальная постановка. Различать корректность программной работы и истинность всех рёбер: качество графа в научном смысле станет отдельным экспериментом.',[]);
}
// graph model
{
 const s=base('Математическая модель: направленный типизированный мультиграф','МОДЕЛЬ','GraphML и RDF сохраняют структуру; HTML лишь визуализирует её.');
 code(s,'G = (V, E, s, t, τ, α, ρ)',.72,1.93,6.2,.90,21);
 const rows=[
  ['V', 'объявления Lean: lemma, theorem, def, ...'],
  ['E', 'типизированные направленные рёбра'],
  ['s,t : E → V', 'начало и конец («использует»)'],
  ['τ : E → T', 'T = {usesInType, usesInValue}'],
  ['α', 'вид объекта, имя, модуль, строка'],
  ['ρ', 'статус доверия и способ извлечения'],
 ];
 rows.forEach((r,i)=>{
   addText(s,r[0],.83,3.0+i*.47,2.7,.34,{fontFace:'DejaVu Sans Mono',fontSize:15,bold:true,color:C.BLUE});
   addText(s,r[1],3.6,3.0+i*.47,7.95,.34,{fontSize:15,color:C.INK});
 });
 rounded(s,8.10,1.93,4.35,.91,'FFF7F0','E6C7AA');
 addText(s,'τ(e): usesInType / usesInValue',8.30,2.14,3.95,.49,{fontSize:16,bold:true,color:C.ORANGE});
 notes(s,'У нашего графа может существовать два ребра между одной парой объявлений — например ссылка в типе и в доказательстве. Поэтому MultiDiGraph, не обычный простой граф.',[
 'PhysKG implementation: src/physkg/model.py']);
}
// corpora
{
 const s=base('Исходные данные: не смешиваем три части репозитория','ДАННЫЕ','Фиксируем область, по которой будут сделаны результаты и выводы.');
 const dd=[['Physlib','11 258','27 413','основная физическая библиотека'],['PhyslibAlpha','14 801','—','экспериментальные материалы'],['QuantumInfo','2 499','—','квантовая информация']];
 dd.forEach((r,i)=>{
  const y=2.0+i*1.20;rounded(s,.65,y,12.0,1.02,i===0?'E6F2EF':'FFFFFF',i===0?'8CB5A7':C.LINE);
  addText(s,r[0],.90,y+.22,3.3,.48,{fontSize:21,bold:true,color:i===0?C.GREEN:C.NAVY});
  addText(s,r[1],4.55,y+.24,2.30,.38,{fontSize:20,bold:true,color:C.NAVY});
  addText(s,i===0?r[2]:'—',7.15,y+.24,1.6,.38,{fontSize:20,bold:true,color:C.NAVY});
  addText(s,r[3],8.55,y+.17,3.45,.60,{fontSize:13,color:C.MUTED});
 });
 addText(s,'По всему исходному архиву: 28 558 объявлений / 70 116 связей. В проекте ниже рассматриваем только Physlib.',.76,5.85,11.8,.57,{fontSize:16,bold:true,color:C.BLUE});
 notes(s,'Данные по трём репозиториям из исходного предоставленного пользователем graph.json и summary.json; числа рёбер по Physlib относятся к внутренним рёбрам, обе вершины которых лежат в Physlib.',[
 'User supplied seminar-physlib-kg.zip/out/summary.json and graph.json']);
}
// pipeline
{
 const s=base('Что делает код: от исходников Lean до запросов','РЕАЛИЗАЦИЯ','Повторный прогон по исходным файлам и полноценные операции над графом. Экстрактор лексический.');
 const steps=[['1','Исходный Lean','675 файлов *.lean +\nлексический extractor'],['2','Модель Python','NetworkX MultiDiGraph\nвершины и typed edges'],['3','Онтология RDF','Entity / Representation /\nResource / provenance'],['4','Использование','GraphML, SPARQL,\nagent_context, HTML']];
 steps.forEach((b,i)=>{const x=.47+i*3.22;rounded(s,x,2.26,2.99,2.43,i%2?'F0F5FA':'FFFFFF',C.LINE);
  addText(s,b[0],x+.21,2.49,.65,.42,{fontSize:26,bold:true,color:i===3?C.GREEN:C.ORANGE});
  addText(s,b[1],x+.18,3.02,2.65,.45,{fontSize:17,bold:true,color:C.NAVY});
  addText(s,b[2],x+.18,3.68,2.65,.72,{fontSize:13.7,color:C.MUTED,valign:'top'});
  if(i<3)addText(s,'→',x+2.98,3.31,.34,.5,{fontSize:21,bold:true,color:C.ORANGE,align:'center'});
 });
 rounded(s,.56,5.19,12.18,1.05,'FFF7F0','E7CFB8');
 addText(s,'Ограничение: этап получения ссылок НЕ использует Lean elaborator / JIXIA. Все 27 413 рёбер отмечены «кандидат».',.80,5.46,11.55,.52,{fontSize:16.4,bold:true,color:C.ORANGE});
 notes(s,'Скрипт src/build_graph.py из исходного архива делает лексический разбор. Мы повторно прогнали его по включённым 675 файлам Physlib, сравнили канонические множества вершин и рёбер с исходным графом — идентичны. Дальше реализованы графовые запросы и RDF. Переименование лексических рёбер в verified недопустимо.',[
 'User supplied seminar-physlib-kg.zip/src/build_graph.py']);
}
// Full reproducibility from actual source files
{
 const s=base('Проверка воспроизводимости: исходники Lean → граф','ВОСПРОИЗВОДИМОСТЬ','Повторили лексическое извлечение непосредственно по оригинальному коду Physlib.');
 const items=[
   ['675','файлов *.lean','Полные исходники Physlib\nиз архива пользователя'],
   ['11 258','вершин','Объявления совпадают\nпо каноническим ключам'],
   ['27 413','типизированных рёбер','Все связи совпадают\nпо источнику, цели и типу'],
 ];
 items.forEach((x,i)=>{
   let xx=.60+i*4.29;
   rounded(s,xx,2.06,4.03,2.61,i===2?'EAF3F0':'FFFFFF',i===2?'A3C9B9':C.LINE);
   addText(s,x[0],xx+.22,2.31,3.56,.66,{fontSize:32,bold:true,color:i===2?C.GREEN:C.NAVY});
   addText(s,x[1],xx+.22,3.17,3.47,.38,{fontSize:18,bold:true,color:C.INK});
   addText(s,x[2],xx+.22,3.69,3.44,.69,{fontSize:13.9,color:C.MUTED,valign:'top'});
 });
 rounded(s,.65,5.03,11.97,1.15,'F0F5FA','CEDDEB');
 addText(s,'Сравнение: (module, namespace, name, line) для узлов + (источник, цель, роль) для рёбер.',.89,5.23,11.37,.38,{fontSize:15.4,bold:true,color:C.BLUE});
 addText(s,'Полное совпадение наборов; числовые ID в двух запусках могут отличаться из-за порядка обхода.',.89,5.71,11.22,.25,{fontSize:12.5,color:C.MUTED});
 notes(s,'Отдельная новая независимая проверка: в ZIP включены исходные 675 Lean-файлов Physlib и сохранённый оригинальный лексический парсер. По этим файлам повторно пересчитан граф и сравнены наборы канонических деклараций и кандидатных рёбер. 11 258 и 27 413 совпали, что доказывает воспроизводимость лексического извлечения, а не семантическую правильность или Lean-kernel verification.',[
  'PhysKG scripts/verify_rebuild.py; outputs/rebuild_comparison.json',
  'Source files physlib/Physlib/**/*.lean; legacy/build_graph.py']);
}
// layers
{
 const s=base('Онтологическая модель: три слоя по логике SciLib','СХЕМА','Смысл ≠ запись на языке ≠ файл, где запись хранится.');
 const layers=[
  ['INTERPRETATION','Entity / Lemma / Definition / Domain','Сущность утверждения и типизированные связи',C.BLUE],
  ['REPRESENTATION','Lean representation','Форма выражения; в будущем RU/EN/LaTeX',C.ORANGE],
  ['RESOURCE','SourceResource / commit / module / line','Где находится версия исходного текста',C.GREEN],
 ];
 layers.forEach((b,i)=>{const y=1.90+i*1.49;rounded(s,.76,y,11.86,1.24,'FFFFFF',C.LINE);
    s.addShape(ST.rect,{x:.77,y:y+.01,w:.15,h:1.22,fill:{color:b[3]},line:{color:b[3]}});
    addText(s,b[0],1.08,y+.22,3.1,.29,{fontSize:14,bold:true,color:b[3],charSpacing:.6});
    addText(s,b[1],4.20,y+.17,3.43,.45,{fontSize:16,bold:true,color:C.NAVY});
    addText(s,b[2],7.57,y+.15,4.70,.86,{fontSize:13.8,color:C.MUTED});
 });
 addText(s,'Это наша минимальная TBox/ABox-проекция (374 418 RDF-троек), а не официальная SciLib OWL-онтология.',.83,6.64,11.7,.27,{fontSize:13.2,color:C.MUTED,italic:true});
 notes(s,'Аналогия с тремя уровнями SciLib из статьи. Только Lean-форма, без эмбеддингов и настоящей разметки понятий. Директории = техническая таксономия; не выдавать за семантическую специализацию.',[
 'Khalov, Ataeva, Tuchkova, Sec. 3.1–3.4, Fig. 1 and Fig. 2']);
}
// source
{
 const s=base('Реальный Lean 4: от формулировки к доказательству','КОНТРОЛЬНЫЙ ПРИМЕР','Лемма из Physlib/ClassicalMechanics/HarmonicOscillator/Basic.lean, строки 554–560.');
 s.addImage({path:FIG('source_lean_code.png'),...imageSizingContain(FIG('source_lean_code.png'),.65,1.76,12.0,4.75)});
 addText(s,'Это конкретный исходник. На следующем слайде — пять извлечённых рёбер именно этой леммы.',.87,6.43,11.5,.37,{fontSize:14,bold:true,color:C.GREEN});
 notes(s,'Вместо абстракции мы показываем настоящий код. Синий — формулировка (до := by); оранжевый — доказательство. Ссылки в формулировке: S.EquationOfMotion и S.energy; в теле: 3 имён. Проверено по полному исходнику Basic.lean, строка 554 (старый слайд давал неправильный номер 503).',[
 'Physlib pinned source: https://github.com/leanprover-community/physlib/blob/89365c87643c000fa95262a07a9cf8498afef719/Physlib/ClassicalMechanics/HarmonicOscillator/Basic.lean#L554']);
}
// graph 5
{
 const s=base('Результат №1: пять зависимостей одной леммы','ГРАФ','Каждое направленное ребро указывает на существующее объявление внутри Physlib.');
 s.addImage({path:FIG('case_5_edges.png'),...imageSizingContain(FIG('case_5_edges.png'),.58,1.83,12.08,4.93)});
 notes(s,'Реальные пять исходящих рёбер леммы 725: два usesInType, три usesInValue. Важен смысл направления: центральная лемма упоминает определения/леммы на концах. На рисунке только непосредственные связи выбранной леммы (хотя внутри множества могут быть дополнительные).',[
 'Data/source/graph.json, Physlib node id 725', 'Physlib source Basic.lean:554-560']);
}
// 2hop figure
{
 const s=base('Результат №2: подграф зависимостей глубины 2','ГРАФОВЫЕ ОПЕРАЦИИ','Это результат обхода G, не декоративная схема.');
 s.addImage({path:FIG('context_2hop_readable.png'),...imageSizingContain(FIG('context_2hop_readable.png'),.40,1.76,12.53,4.95)});
 addText(s,'15 достижимых вершин · 29 рёбер внутри индуцированного подграфа · лексические кандидаты',.70,6.56,11.9,.3,{fontSize:14,color:C.BLUE,bold:true});
 notes(s,'Этот подграф строится процедурой k-hop исходящих зависимостей в NetworkX и содержит 15 узлов, 29 индуцированных рёбер. Для подготовки контекста агенту представляется сам подграф, а не изображение. Отметить, что 29 — не число исходящих из основной леммы, их 5.',[
 'PhysKG: outputs/query_2hop.json generated by src/physkg/model.py']);
}
// operations
{
 const s=base('Какие операции над графом реально работают?','ПРИКЛАДНОЕ ИСПОЛЬЗОВАНИЕ','Не рендер, а исполняемые функции над V и E.');
 const zz=[
  ['dependencies(v, k)','Какие объявления нужны v?\nГрафовый k-hop обход по исходящим рёбрам.'],
  ['impact(v, k)','Кто зависит от данного определения?\nОбход по входящим рёбрам.'],
  ['dependency_path(a, b)','Есть ли цепочка A → ... → B?\nКратчайший ориентированный путь.'],
  ['agent_context(v, k)','Машинный объект для агента: имена, роли, файлы, строки, статус.'],
 ];
 zz.forEach((b,i)=>card(s,.55+(i%2)*6.27,1.93+Math.floor(i/2)*2.36,5.98,2.16,b[0],b[1],{bodySize:15.5,headColor:i===3?C.GREEN:C.NAVY}));
 notes(s,'Все функции реализованы в src/physkg/model.py. Они имеют определённые аргументы, направления, лимиты обхода и типы результата. Вырезки источника из JSON не надо путать с кодовым интерфейсом. Агентный выход — это tool-adapter без LLM.',[
 'PhysKG source src/physkg/model.py and src/physkg/agent_tool.py']);
}
// RDF
{
 const s=base('Результат №3: граф можно запросить через SPARQL','ОНТОЛОГИЯ И ДАННЫЕ','RDF/Turtle — переносимое представление свойств объектов и отношений между ними.');
 code(s,'PREFIX kg: <https://example.org/physkg/ontology#>\n\nSELECT ?targetName ?type WHERE {\n  ?source kg:leanName "energy_conservation_of_equationOfMotion" ;\n          kg:sourceModule "Physlib.ClassicalMechanics.HarmonicOscillator.Basic" .\n  VALUES ?type {kg:usesInType kg:usesInValue}\n  ?source ?type ?target .\n  ?target kg:leanName ?targetName .\n}',.63,1.82,7.36,4.39,11.6);
 rounded(s,8.32,1.82,4.32,4.39,'FFFFFF',C.LINE);
 addText(s,'Запрос возвращает',8.58,2.04,3.65,.49,{fontSize:19,bold:true,color:C.NAVY});
 addText(s,'2 × usesInType\n3 × usesInValue',8.62,2.73,3.47,.99,{fontSize:18,bold:true,color:C.BLUE});
 addText(s,'Тройки RDF включают классы, источники, версии и рефицированные статусы рёбер.\n\nЭто не запуск OWL reasoner.',8.58,4.0,3.55,1.55,{fontSize:14.8,color:C.MUTED,valign:'top'});
 addText(s,'Экспорт содержит 374 418 RDF-троек. Запрос проверен программным тестом.',.76,6.43,11.67,.31,{fontSize:14,bold:true,color:C.GREEN});
 notes(s,'Пояснить, что SPARQL-запрос идёт к реальному RDF, не к HTML. Query limit by sourceModule предотвращает неоднозначность имён. 374 418 triples не являются числом зависимостей: в каждой зависимости много описательных свойств.',[
 'PhysKG queries/02_premises_for_oscillator.rq; outputs/physlib_ontology_data.ttl']);
}
// agent context
{
 const s=base('Прикладной пример: контекст для AI-агента','AGENT INTEGRATION','Запрос готовит набор кандидатов перед поиском доказательства или объяснением леммы.');
 code(s,'physkg agent-context 725 --hops 2 --limit 60\n\n{\n  "query_name": "energy_conservation_of_equationOfMotion",\n  "source_library": "Physlib",\n  "extraction_status": "lexical_candidates_not_kernel_verified",\n  "context_nodes": [ ... 15 objects ... ],\n  "typed_dependencies": [ ... 29 edges ... ],\n  "truncated": false\n}',.67,1.84,7.34,4.58,13.2);
 card(s,8.32,1.84,4.28,4.58,'Зачем это агенту','Агент получает не произвольный текст, а структурированный список объектов для дальнейшей проверки.\n\nКаждый объект связан с модулем, строкой и исходным коммитом.\n\nLLM в этом эксперименте не запускалась.',{bodySize:15.5,fill:'F7FBF9'});
 notes(s,'Tool-интерфейс реализован как stdin/stdout JSON. Дальше можно связать с MCP/LangGraph, но мы не выдаём ещё не созданную интеграцию за эксперимент. Статус lexical_candidates обязателен, чтобы агент не считал данные удостоверенными Lean.',[
 'PhysKG: src/physkg/agent_tool.py and outputs/agent_context_2hop.json']);
}
// verification
{
 const s=base('Что проверено и что пока нельзя утверждать','ПРОВЕРКА','Счётчики не являются метриками научной точности связей.');
 card(s,.59,1.88,5.94,4.13,'Проверено программно','11/11 автоматических тестов проходят.\n\nGraphML можно загрузить обратно (11 258 вершин / 27 413 рёбер).\n\nSPARQL возвращает 5 связей контрольной леммы.\n\nСтроки Lean: 554–560.',{bodySize:16.4,headColor:C.GREEN});
 card(s,6.77,1.88,5.94,4.13,'Не проверено','Нет JIXIA и Lean elaboration.\n\nНет независимой оценки precision / recall / F1 на корпусе.\n\nНет экспертизы всех 27 413 рёбер.\n\nНет обучения LLM или измерения качества агента.',{bodySize:16.4,headColor:C.ORANGE});
 notes(s,'Чётко отделить инженерные тесты от научной достоверности. Учителю важно, что ограничения поняты. В реальном эксперимента следующая цель — получить gold labels, а не рисовать новые диаграммы.',[
 'PhysKG tests/test_physkg.py']);
}
// next
{
 const s=base('Следующий научный эксперимент — верифицировать граф Lean','ПЛАН','Перейти от лексических кандидатов к достоверным зависимостям, затем — к Ontology Learning.');
 const steps=[
  ['01','Lean / JIXIA','Собрать исходный проект, получить элаборированные ссылки и сравнить.'],
  ['02','Эталонная разметка','200–300 утверждений в разных физических разделах; независимые оценки.'],
  ['03','Сопоставление методов','Precision / recall / F1 по двум типам рёбер; анализ ошибок.'],
  ['04','Онтология и агент','Экспертно принятые концепты, RDF, измерение пользы premise retrieval.'],
 ];
 steps.forEach((r,i)=>{
  const y=1.81+i*1.21;rounded(s,.64,y,12.07,1.02,'FFFFFF',C.LINE);
  addText(s,r[0],.88,y+.24,.65,.35,{fontSize:22,bold:true,color:C.ORANGE});
  addText(s,r[1],1.66,y+.18,3.2,.44,{fontSize:18,bold:true,color:C.NAVY});
  addText(s,r[2],5.08,y+.13,7.25,.61,{fontSize:15,color:C.MUTED});
 });
 notes(s,'Сравнение B0 lex source, B1 elaborated JIXIA, B2 ontology, B3 LLM expert; не смешивать текущую инженерную демонстрацию с будущей гипотезой. JIXIA compiler versions must match Physlib toolchain.',[
 'JIXIA README https://github.com/frenzymath/jixia',
 'PhysKG docs/NEXT_EXPERIMENT.md']);
}
// conclusion references
{
 const s=base('Итог первой переработанной сдачи','ВЫВОДЫ','Мы реализовали исполняемую модель и запросы. Смысловая/формальная достоверность — следующая задача.');
 card(s,.57,1.94,5.91,3.67,'Что реально создано','Математический ориентированный мультиграф Physlib.\n\nGraphML + RDF: 374 418 троек.\n\nЗависимости, обратный обход, пути, agent context, SPARQL.',{bodySize:17,headColor:C.GREEN});
 rounded(s,6.77,1.94,5.94,3.67,'FFFFFF',C.LINE);
 addText(s,'Источники и воспроизводимость',6.99,2.14,5.44,.55,{fontSize:18,bold:true,color:C.NAVY});
 addText(s,'Physlib (commit 89365c87)\nKhalov–Ataeva–Tuchkova, Multi-Level Knowledge Graph for Formal Mathematics\nSciLibRu: presentation, слайды 37–39, 51–55\nJIXIA: frenzymath/jixia\nИсходные и производные данные в ZIP + README',7.02,2.83,5.25,2.35,{fontSize:14.2,color:C.MUTED,valign:'top'});
 addText(s,'Вывод: теперь у графа есть модель, типы, идентичность, операции и формат применения — не только картинка.',.79,6.23,11.63,.62,{fontSize:16.7,bold:true,color:C.BLUE});
 notes(s,'Это законченный инженерный прототип графовой модели на основе доступных данных, но не законченное исследование автоматического построения верифицированных научных онтологий. Литература честно указана.',[
 'Khalov, Ataeva, Tuchkova. Multi-Level Knowledge Graph for Formal Mathematics (user PDF).',
 'Physlib https://github.com/leanprover-community/physlib',
 'JIXIA https://github.com/frenzymath/jixia']);
}
for (const s of pptx._slides) warnIfSlideElementsOutOfBounds(s,pptx);
pptx.writeFile({fileName:OUT});
