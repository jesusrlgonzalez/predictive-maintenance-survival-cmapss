# Tempo: ¿cambio la pieza por edad o por desgaste?

*[English](README.md) · Español · [Deutsch](README.de.md)*

**[Pruébalo](https://huggingface.co/spaces/JesusRLGonzalez/predictive-maintenance-survival-cmapss)** | **[Página del proyecto](https://jesusrlgonzalez.github.io/tempo-maintenance/)**

**La pregunta.** Un taller cambia piezas por calendario y muchas salen en buen estado. ¿Conviene esperar a que muestren desgaste?

**La respuesta: por desgaste, si medirlo sale barato.** En 100 motores **simulados** por la NASA, decidir por el desgaste cuesta 40 % menos que cambiarlos todos a la misma edad. Pero esa ventaja desaparece si cada inspección cuesta más de 1.9 % de un preventivo.

## Cómo lo pensé

1. **Lo que parecía.** Bastaba con encontrar la mejor edad para cambiar todos los motores.
2. **Lo que me detuvo.** Mi primer modelo parecía bueno (0.82), pero usaba datos posteriores al momento de decidir. Sin ellos quedó en 0.69, por debajo de usar solo la edad (0.71). Lo rehíce con el estado reciente de cada motor, sin mirar el futuro: 0.85.
3. **Contra qué lo comparé.** Contra dejar fallar, contra cambiar por edad y contra una decisión perfecta que nadie puede tomar.
4. **Lo que descarté.** Prometer 40 % en cualquier planta. Son motores simulados, y ese número supone que inspeccionar es gratis.
5. **Lo que haría.** Preguntar primero cuánto cuesta medir. Si lo hace un sensor, vale la pena probar. Si va una persona cada vez, quizá convenga seguir por edad.

La concordancia (0.85) dice en cuántas de cada 100 parejas el modelo acierta cuál fallará antes. Adivinar da 50.

## ¿Cuánto puede costar cada inspección?

El modelo revisa cada motor cada 5 ciclos. Este es el costo máximo por inspección para que decidir por desgaste siga ganando:

| Una falla cuesta | Ahorro si inspeccionar es gratis | Máximo por inspección | Si un preventivo cuesta 20,000 pesos |
|---|---:|---:|---:|
| 2 preventivos | 28 % | 1.0 % de un preventivo | 204 pesos |
| 5 preventivos | 31 % | 1.2 % | 248 pesos |
| 10 preventivos | 40 % | 1.9 % (entre 1.4 % y 2.2 %) | 384 pesos |
| 50 preventivos | 44 % | 3.1 % | 621 pesos |

En la demo, pestaña «Comparación de políticas», pones tus costos. No probé inspecciones menos frecuentes: costarían menos, pero el modelo vería menos.

## Qué haría falta en tu empresa

| Necesitas | Detalle |
|---|---|
| Órdenes de trabajo | Equipo, fecha y si fue correctiva o preventiva. No hacen falta sensores para empezar |
| Tres costos | Una falla, un preventivo y una inspección |
| Una persona | Quien decide qué equipo se detiene cada semana |

**¿Esto te pasa en tu trabajo?** [Escríbeme](https://jesusrlgonzalez.github.io/landing/productos/).

> **Procedencia.** Versión 2 de un proyecto propio de octubre de 2026. El repositorio cambió de nombre y conserva su historial.

---

# Detalle técnico

[![product-ci](https://github.com/jesusrlgonzalez/tempo-maintenance/actions/workflows/product-ci.yml/badge.svg)](https://github.com/jesusrlgonzalez/tempo-maintenance/actions/workflows/product-ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**¿Qué motores conviene intervenir ahora, y cuánto se ahorra frente a reemplazar por edad o dejar fallar?**

Con una falla 10 veces más cara que un preventivo, decidir por la **condición actual** de cada motor cuesta **40 % menos** que reemplazar toda la flota a una edad fija, con 1 falla en servicio de 100 motores y aprovechando el 91 % de su vida útil (frente al 50 %).

> Evidencia de portafolio sobre datos **simulados** por NASA. No es un sistema de producción ni una certificación aeronáutica. Los costos son ilustrativos.

![Costo por política con C_f/C_p = 10](reports/figures/policy_cost_ratio10.png)

## Resultados

### 1. El número de negocio: costo por política (100 motores, fuera de pliegue)

Costo en unidades del preventivo (C_p = 1, C_f = 10). Cada motor se evalúa con un modelo que no lo vio.

| Política | Costo / 1 000 ciclos | Fallas en servicio | Vida útil aprovechada |
|---|---:|---:|---:|
| Dejar fallar | 48.47 | 100 | 100 % |
| Reemplazo por edad t* (toda la flota) | 9.64 | 0 | 50 % |
| **Por condición (este modelo)** | **5.80** | **1** | **91 %** |
| Oráculo (cota teórica) | 4.92 | 0 | 98 % |

- Diferencia condición − edad: **−3.84** por 1 000 ciclos (IC 95 % −4.49 a −2.77, bootstrap por motor).
- La ventaja se mantiene con cualquier razón de costos probada (2 a 50): ahorro de 28 % a 45 % frente al reemplazo por edad. Ver [sensibilidad](reports/figures/policy_sensitivity.png).

### 2. ¿Ordena bien qué motor fallará primero? (conjunto de prueba oficial, RUL real)

| Modelo | Concordancia con RUL real | IC 95 % | RMSE (ciclos) |
|---|---:|---|---:|
| **Por condición (landmark)** | **0.85** | 0.80–0.89 | 26.9 |
| Solo edad (población) | 0.71 | 0.66–0.76 | 36.1 |
| Ventana temprana (SPEC-001) | 0.69 | 0.63–0.74 | 44.2 |

![Concordancia en prueba](reports/figures/test_concordance.png)

Las señales de los primeros 20 ciclos no aportan sobre la edad; la condición reciente sí. Brier de P(falla en ≤ 30 ciclos) en prueba: 0.034 frente a 0.188 de una predicción constante.

## Qué hace distinto este análisis

1. **Sin mirar el futuro.** En cada inspección `c` el modelo usa solo los últimos 20 ciclos hasta `c` (media, pendiente y edad) y predice la vida residual `T − c`. Una prueba automática reescribe los datos posteriores a `c` y comprueba que los rasgos no cambian.
2. **Corrige su propio error anterior.** SPEC-001 usaba pendientes sobre toda la trayectoria (C-index 0.78 y 0.82 contra RUL real, con fuga). Al quitar la fuga cayó a 0.46 contra RUL real; este repo documenta ese paso y lo resuelve con el enfoque *landmark* en vez de esconderlo.
3. **Incertidumbre en todo.** Validación cruzada agrupada 5 × 5 (ningún motor cruza pliegues), IC 95 % por bootstrap, Brier frente a tasa base y [calibración](reports/figures/calibration_p30.png).
4. **Mide la decisión, no solo el modelo.** Backtest *renewal-reward* de cuatro políticas, con el umbral de intervención ajustado por CV interna en motores de entrenamiento y un oráculo como techo.
5. **Dice lo que no sale bien.** El modelo sobrestima el riesgo cuando predice entre ~5 % y ~20 % (conservador para la decisión). Con corrección de Holm, el supuesto de riesgos proporcionales de SPEC-001 sí se sostiene; se reportan ambas lecturas.

## Úsalo con tus órdenes de trabajo (MVP)

El modo **«Tu flota»** de la aplicación convierte una exportación de mantenimiento (SAP PM, Maximo o Excel) en una lista semanal de intervención. No necesita sensores: solo equipo, fecha y tipo de orden, más el horómetro y la familia del equipo si existen.

1. **Órdenes → vidas.** Cada vida va de una intervención a la siguiente. Termina en falla si la orden que la cierra es correctiva; una preventiva la cierra como censurada (el equipo se intervino antes de fallar).
2. **Weibull por familia, con censura.** La política por edad solo se propone si el desgaste está demostrado (todo el intervalo de 95 % de β por encima de 1). Con β ≈ 1 las fallas son aleatorias y se recomienda inspección por condición en lugar de preventivo por calendario.
3. **Tus costos → intervalo óptimo** (reemplazo por edad) y ahorro anual contra el intervalo preventivo actual, más la carga semanal que ese intervalo exige al taller.
4. **Lista de la semana:** probabilidad de falla de cada equipo en los próximos 7 días, limitada por la capacidad del taller.
5. **Retrospectiva:** el modelo se reajusta con el histórico previo al último trimestre y, semana a semana, su lista se compara con las fallas que ocurrieron.

En el ejemplo incluido (40 montacargas simulados que se desgastan y 25 compresores con fallas aleatorias) recupera ambos regímenes: montacargas β = 2.48 (IC 95 % 2.26–2.70; real 2.5) con intervalo óptimo de 666 h contra 2,000 h actuales (−39 % de costo); compresores β = 1.11 (0.94–1.28), sin política por edad. En la retrospectiva la lista anticipa 23 % de las fallas contra 8 % al azar. En la demo publicada los archivos se procesan en el navegador del visitante. Protocolo de piloto: [`docs/MVP_PILOTO.md`](docs/MVP_PILOTO.md).

## Cómo ejecutar

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows · en macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
```

**App de decisión (funciona sin los datos NASA, en modo demo):**

```bash
streamlit run app/streamlit_app.py
```

Cuatro pestañas: decisión de la semana (qué motores intervenir), comparación de políticas, confiabilidad de la flota y explicación de un motor (esta última necesita los datos locales). La razón C_f/C_p se mueve en la barra lateral.

**Regenerar toda la evidencia desde los datos crudos** (no van en git; descárgalos de la fuente oficial de NASA):

```bash
python -m pm_survival extract --archive ruta/a/CMAPSSData.zip --out data/raw/cmapss
python -m pm_survival run   --raw-dir data/raw/cmapss   # baseline SPEC-001
python -m pm_survival study --raw-dir data/raw/cmapss   # SPEC-003, ~2 min
python tools/make_figures.py
python -m pm_survival.fleet_intake plantilla_ordenes.xlsx   # plantilla de órdenes para una flota real
pytest test/product                                      # 85 pruebas, sin datos NASA
```

**Docker:** `docker build -t pm-survival . && docker run -p 8501:8501 pm-survival` y abre `http://localhost:8501`.

**Publicar la demo (Streamlit Community Cloud):** New app → este repositorio → rama `main` → archivo `app/streamlit_app.py`. No hace falta subir datos: la app lee los artefactos derivados de `reports/demo/`.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Análisis narrado | [`notebooks/analisis_mantenimiento_por_condicion.ipynb`](notebooks/analisis_mantenimiento_por_condicion.ipynb) |
| Evaluación completa con IC | [`reports/landmark_FD001.md`](reports/landmark_FD001.md) |
| Model cards | [`models/MODEL_CARD_LANDMARK_FD001.md`](models/MODEL_CARD_LANDMARK_FD001.md), [`models/MODEL_CARD_FD001.md`](models/MODEL_CARD_FD001.md) |
| Código del modelo y las políticas | [`src/pm_survival/landmark.py`](src/pm_survival/landmark.py), [`policies.py`](src/pm_survival/policies.py), [`study.py`](src/pm_survival/study.py) |
| App | [`app/streamlit_app.py`](app/streamlit_app.py) |
| MVP: órdenes → lista semanal | [`fleet_intake.py`](src/pm_survival/fleet_intake.py), [`fleet.py`](src/pm_survival/fleet.py), [`fleet_report.py`](src/pm_survival/fleet_report.py), [`ui_flota.py`](src/pm_survival/ui_flota.py) |
| Pruebas de producto | [`test/product/`](test/product) |
| Especificaciones | [`SPEC-001`](docs/specs/SPEC-001-cmapss-survival-baseline.md), [`SPEC-002`](docs/specs/SPEC-002-dod-closure.md), [`SPEC-003`](docs/specs/SPEC-003-condition-based-impact.md) |
| Taxonomía L2 ↔ sensores | [`docs/taxonomy.md`](docs/taxonomy.md) |


## Monitoreo

[`monitoring.py`](src/pm_survival/monitoring.py) compara un lote nuevo de ciclos con un lote de referencia: PSI por sensor informativo (≥ 0.25 = alerta), sensores congelados y lecturas fuera del rango de referencia (> 5 % = alerta). Compara motores del mismo rango de edad: los motores jóvenes del conjunto de prueba se desvían frente a trayectorias completas de entrenamiento sin que nada esté mal. Las pruebas cubren un sensor desplazado, uno congelado y un lote sin cambios.

## Baseline de referencia (SPEC-001)

Weibull de flota con β ≈ 4.6 (desgaste), modelo Weibull AFT sobre los primeros 20 ciclos y política de reemplazo por edad: t* ≈ 105 ciclos con C_f/C_p = 10. Es la línea base contra la que se compara todo lo anterior ([evaluación](reports/eval_FD001.md)).

## Procedencia

Este repositorio parte de un único commit (0e1814a, 31 oct 2026). El trabajo anterior con C-MAPSS está en el historial publicado de [veto-quality-model](https://github.com/jesusrlgonzalez/veto-quality-model): el commit [02b27dd](https://github.com/jesusrlgonzalez/veto-quality-model/commit/02b27dd) (4 oct 2026) añadió una regresión de vida útil restante (LightGBM con variables calculadas solo con ciclos pasados y validación cruzada agrupada por motor; RMSE en el conjunto de prueba oficial de 17.2 en FD001 y 14.5 en FD002 contra la RUL con tope de 125, o 18.4 y 26.7 sin tope) y el commit [e4a84f0](https://github.com/jesusrlgonzalez/veto-quality-model/commit/e4a84f0) (15 oct 2026) la trasladó aquí, donde se rehízo como análisis de supervivencia con política de mantenimiento por condición. Esos commits se conservan como traza de esa decisión; las cifras vigentes son las de arriba.

## Límites

- FD001 tiene un solo régimen de operación y un solo modo de falla; FD002–FD004 exigen reentrenar y revalidar.
- Costos ilustrativos; la inspección se supone gratuita en las tablas de esta sección y con los últimos 20 ciclos de datos disponibles.
- Datos simulados: una planta real tiene ruido de medición, sensores caídos y mantenimientos imperfectos.
- El modelo no está promovido a producción.

## Aptitudes demostradas

| Aptitud | Evidencia |
|---|---|
| Survival analysis / Análisis de supervivencia | `src/pm_survival/models.py`, `src/pm_survival/study.py` (Weibull AFT, Cox) |
| Operations research / Investigación de operaciones | `src/pm_survival/fleet.py` (`weekly_list`: lista limitada por la capacidad del taller), `src/pm_survival/decision.py` |
| Predictive maintenance / Mantenimiento predictivo | `src/pm_survival/fleet.py`, `src/pm_survival/policies.py` |
| IATF 16949 | `src/pm_survival/fleet_report.py` (8.5.1.5) |
| Data visualization, Git, CI, testing / Visualización de datos, Git, integración continua, pruebas | `tools/make_figures.py`, `.github/workflows/`, `test/` |

## Licencia

Código bajo [MIT](LICENSE). Los datos NASA C-MAPSS no se redistribuyen; obténlos de la fuente oficial.
