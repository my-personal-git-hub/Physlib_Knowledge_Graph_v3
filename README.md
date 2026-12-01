# PhysKG — операциональный граф зависимостей Physlib (этап 1, переработанная версия)

Это реальный Python-проект, а не презентационная отрисовка. В нём большой исходный граф **11 258** Lean-деклараций и **27 413** типизированных рёбер Physlib представлен как направленный `NetworkX MultiDiGraph`, экспортируется в `GraphML` и RDF/Turtle, поддерживает математические запросы и выдачу контекста для AI-агента. Все рёбра остаются **кандидатами лексического извлечения**, пока не проведена проверка Lean/JIXIA.

## Что открыть для демонстрации

- `presentation/PhysKG_физика_в_графе.pptx` — переработанная научная презентация (проверена рендером).
- `presentation/PhysKG_физика_в_графе.pdf` — PDF-версия.
- `outputs/physkg_interactive.html` — интерактивный просмотр *большого графа*, поиск, переключение типов и направлений, окрестности 1–2 шага, экспорт текущего подграфа.
- `outputs/physlib.graphml` — **сам граф как переносимый математический объект**, пригодный для NetworkX/Gephi/Cytoscape/Neo4j-импорта (не интерфейс).
- `outputs/physkg_schema.ttl` — словарь классов и свойств RDF (схема/TBox-подобная часть).
- `outputs/physlib_ontology_data.ttl` — RDF-граф с минимальной SciLib-inspired онтологической моделью и метаданными происхождения рёбер. Подходит для rdflib, GraphDB и SPARQL.
- `docs/MODEL_AND_METHOD.md` — все определения и строгая математическая модель, по методологии научной статьи.
- `docs/SEMINAR_SCRIPT.md` — устный рассказ на 8–10 минут.

## Краткий результат

| Измеряемое свойство | Данные |
|---|---:|
| Исходный архив пользователя: 3 библиотеки | 28 558 объявлений, 70 116 кандидатных рёбер |
| Сфера текущей работы: `Physlib` | 11 258 объявлений, 27 413 рёбер |
| Из них usesInType / usesInValue | 12 735 / 14 678 |
| Модулей с объявлениями Physlib | 646 |
| RDF-тройки, **включая метаданные и повторные записи рёбер с provenance** | 374 418 |
| Контрольная лемма: прямые зависимости | 2 в формулировке, 3 в доказательстве |
| Двухшаговая достижимость леммы / индуцированный подграф | 15 вершин, 29 рёбер |
| Автоматические тесты | 11/11 пройдено |

**Важно:** число RDF-троек не равно числу рёбер в математическом графе, поскольку RDF также содержит классы, атрибуты, файлы, представления и рефицированные записи связей.

## Установка и команды

Необходим Python 3.11+, тестирован на 3.13. Нужен Graphviz (`dot`) только для повторного рисования одного графа; для запросов достаточно Python-пакетов.

```bash
python -m pip install -e .
python -m pip install pytest
pytest -q

physkg --graph data/source/graph.json stats
physkg --graph data/source/graph.json find energy_conservation_of_equationOfMotion

# Для однозначности используйте исходный id=725 (или полный UID):
physkg --graph data/source/graph.json dependencies 725 --hops 2 --limit 100
physkg --graph data/source/graph.json dependencies 725 --hops 1 --role usesInType
physkg --graph data/source/graph.json impact 697 --hops 1
physkg --graph data/source/graph.json path 725 697
physkg --graph data/source/graph.json agent-context 725 --hops 2 --limit 60

# Экспорт переносимых графовых представлений:
physkg --graph data/source/graph.json export-graphml outputs/physlib.graphml
physkg --graph data/source/graph.json export-rdf outputs/physlib_ontology_data.ttl

# Прямой ввод через stdio для подключения к AI-агенту:
echo '{"action":"premises","node":"725","hops":2}' | python -m physkg.agent_tool data/source/graph.json

# Пересоздать графы, примеры и RDF:
PYTHONPATH=src python scripts/build_outputs.py
PYTHONPATH=src python scripts/render_dot_context.py
PYTHONPATH=src python scripts/make_browser.py
```

### Пример Python API

```python
from physkg import PhyslibGraph
kg = PhyslibGraph.from_file("data/source/graph.json")
print(kg.stats())
print(kg.edges_of(725, relation="usesInValue"))
print(kg.neighborhood(725, hops=2, direction="out")["num_nodes"])  # 15
context = kg.agent_context(725, hops=2)
# context["typed_dependencies"] — типизированные кандидатные рёбра
# context["context_nodes"] — имена, модуль, URL оригинальной строки
```

### Пример SPARQL (исполняется на экспортированном Turtle)

```python
from rdflib import Graph
store = Graph().parse("outputs/physlib_ontology_data.ttl", format="turtle")
q = open("queries/02_premises_for_oscillator.rq", encoding="utf-8").read()
for row in store.query(q):
    print(row.targetName, row.type)
```

Результат: пять зависимостей леммы об энергии (2 × `usesInType`, 3 × `usesInValue`).

## Воспроизводимость от исходного Lean-кода до графа

В архив теперь включены **675 оригинальных файлов `.lean`** выбранной пользовательской копии Physlib (`physlib/Physlib/**/*.lean` и `physlib/Physlib.lean`, а также `lean-toolchain`), исходный статический экстрактор в `legacy/build_graph.py`, и сохранённый повторный результат в `out/`. **Компилятор Lean для этого запуска не требовался и не вызывался.**

```bash
# В корне распакованного проекта, без скачивания Physlib:
python legacy/build_graph.py
python scripts/verify_rebuild.py

# После установки зависимостей Python:
python -m pip install -e .
pytest -q
```

Результат независимого повторного лексического прогона по прилагаемым исходникам: **11 258 вершин и 27 413 типизированных рёбер**. Сравнение со старым сохранённым графом показало **полное совпадение канонических множеств вершин и рёбер** — см. `outputs/rebuild_comparison.json`. Канонический ключ — `(module, namespace, name, line)`; исходные целочисленные идентификаторы из-за порядка обхода файлов **могут различаться**, и это не означает различие графов.

Это проверяет **воспроизводимость лексического метода**, но не правильность каждой зависимости по семантике Lean. Исходный парсер (`legacy/build_graph.py`) сохранён для аудита как baseline, а не как полноценный Lean-парсер.

## Что было исправлено относительно старой сдачи

1. **Данные:** исходные 675 Lean-файлов Physlib восстановлены из архива пользователя; граф из них повторно извлечён и канонически совпал с сохранённой базовой выборкой, вместо прежних 31 вручную отобранного объявления.
2. **Терминология:** `def`, `lemma`, `theorem`, `structure`, `instance`, научный концепт, граф, онтология отделены друг от друга.
3. **Строгая модель:** формально определён типизированный граф, есть исполняемые алгоритмы и API.
4. **Онтологическая проекция:** разделены Entity / Representation / Resource; добавлены таксономия каталогов и метаданные доверия в RDF.
5. **Проверка:** тесты загружают GraphML, исполняют SPARQL, сравнивают полный повторный лексический граф с исходной базой и проверяют исходные строки Lean; теперь используется верная строка 554.
6. **Применение:** можно подготовить контекст кандидатов для агента, а не только щёлкать по картинке.

## Проверенный пример SPARQL

Пять строк реального SPARQL-результата сохранены в `outputs/sparql_example_result.json`. Это результат исполнения `queries/02_premises_for_oscillator.rq` по `physlib_ontology_data.ttl`, не таблица, нарисованная вручную.

## Научные ограничения

- **Наш baseline — лексический.** Он не эквивалентен элаборации Lean, может ошибаться при перегрузках, тактиках, скрытых аргументах и импортированных объявлениях Mathlib.
- **JIXIA/Lean не запускались**, никакой `lean_verified` статус не установлен.
- **Наша RDF-схема — упрощённая собственная проекция по мотивам SciLib**, не заменяет официальные модульные онтологии SciLib и не вычисляет логических выводов OWL 2 DL.
- **Интерактивный HTML — только вид**, а `MultiDiGraph`, GraphML и RDF — сами операциональные представления графа.
- **Никакая LLM не использовалась для извлечения концептов** и не измерялась успешность агента.

Следующий научно добросовестный шаг расписан в `docs/NEXT_EXPERIMENT.md`.

## Откуда взяты данные

- Исходный прикреплённый архив `seminar-physlib-kg.zip`, каталоги `physlib/`, `out/graph.json`, `src/build_graph.py`, `out/summary.json`; все 675 Lean-файлов основной Physlib включены в пакет для повторного лексического расчёта.
- Physlib community. [Physlib — Lean physics library](https://github.com/leanprover-community/physlib), commit `89365c87643c000fa95262a07a9cf8498afef719`.
- A. Khalov, O. Ataeva, N. Tuchkova. *Multi-Level Knowledge Graph for Formal Mathematics* (PDF пользователя `LobachevskiiItog.pdf`), разделы 3–4.
- *Создание мультимодального датасета для семантической библиотеки SciLibRu с применением языковой модели* (`IPU_multi_Presentation_fin.pdf`), слайды 37–39 и 51–55.
- [JIXIA: a static analysis tool for Lean 4](https://github.com/frenzymath/jixia). Версию необходимо согласовать с `lean-toolchain` Physlib.

Сопроводительные материалы являются исследовательским прототипом. Исходный код Physlib распространяется согласно приложенной лицензии `data/source/PHYSLIB_LICENSE.txt`.
