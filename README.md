# Dashboard Interactivo: Análisis de Rotación de Personal (IBM HR Analytics)

Aplicación web interactiva construida con **Streamlit** para explorar los patrones de rotación de personal (*Attrition*) a partir del dataset **IBM HR Analytics Employee Attrition & Performance** (`WA_Fn-UseC_-HR-Employee-Attrition.csv`, 1,470 registros y 35 variables).

## Enlace en vivo

* **Dashboard en Streamlit Community Cloud:** https://dashboard-rotacion-hr-fwvrzhbqmy5jsueatbdwur.streamlit.app/

## Funcionalidades principales

1. **Filtros dinámicos en barra lateral (`sidebar`):** permite filtrar por departamento (`Department`), estado de rotación (`Attrition`), horas extra (`OverTime`), rango de ingreso mensual (`MonthlyIncome`) y rango de edad (`Age`), con aviso automático si una combinación de filtros no devuelve registros.
2. **Exploración de datos:** calcula métricas clave sobre los datos filtrados (conteo de registros, media y desviación estándar de la variable numérica seleccionada, y tasa de rotación) junto con una tabla filtrable de colaboradores.
3. **Visualizaciones interactivas:** incluye gráficos conectados a los filtros activos (tasa de rotación por departamento, distribución del ingreso mensual por rotación y volumen de colaboradores según horas extra y rotación).
4. **Validación estadística:** presenta los resultados de la prueba *t* de Welch para el ingreso mensual entre quienes salen y quienes permanecen, y de la prueba chi-cuadrado para la relación entre horas extra y rotación, acompañadas de una interpretación en lenguaje sencillo.
5. **Resumen ejecutivo para toma de decisiones:** resume el análisis respondiendo en orden *¿Qué analicé?*, *¿Qué encontré?*, *¿Qué significa?* y *¿Qué se recomendaría?*, respaldado por gráficos ejecutivos.

## Archivos del proyecto

* `app.py`: código principal del dashboard interactivo en Streamlit.
* `requirements.txt`: dependencias de Python necesarias para ejecutar la aplicación.
* `WA_Fn-UseC_-HR-Employee-Attrition.csv`: conjunto de datos utilizado para el análisis.
* `README.md`: documentación general del proyecto.

## Ejecución local (opcional)

pip install -r requirements.txt
streamlit run app.py
