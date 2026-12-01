import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import streamlit as st

st.set_page_config(
    page_title="Rotación de Personal | IBM HR Analytics",
    page_icon="📊",
    layout="wide",
)

sns.set_theme(style="whitegrid")


@st.cache_data
def load_data(path: str = "WA_Fn-UseC_-HR-Employee-Attrition.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Attrition_Flag"] = df["Attrition"].map({"Yes": 1, "No": 0})
    return df


df = load_data()

# --- Título principal ---
st.title("Dashboard Interactivo: Análisis de Rotación de Personal (IBM HR Analytics)")
st.caption(
    "Herramienta ejecutiva para explorar patrones de salida del talento humano, "
    "validar diferencias clave y priorizar acciones de retención."
)

# --- Sidebar con filtros dinámicos ---
st.sidebar.header("Filtros del análisis")

dept_options = sorted(df["Department"].unique().tolist())
selected_depts = st.sidebar.multiselect(
    "Departamento (Department)",
    options=dept_options,
    default=dept_options,
)

attr_options = ["All", "Yes", "No"]
selected_attr = st.sidebar.selectbox(
    "Estado de rotación (Attrition)",
    options=attr_options,
    index=0,
)

overtime_options = sorted(df["OverTime"].unique().tolist())
selected_overtime = st.sidebar.multiselect(
    "Horas extra (OverTime)",
    options=overtime_options,
    default=overtime_options,
)

min_inc, max_inc = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
income_range = st.sidebar.slider(
    "Ingreso mensual (MonthlyIncome)",
    min_value=min_inc,
    max_value=max_inc,
    value=(min_inc, max_inc),
    step=250,
)

min_age, max_age = int(df["Age"].min()), int(df["Age"].max())
age_range = st.sidebar.slider(
    "Edad del colaborador (Age)",
    min_value=min_age,
    max_value=max_age,
    value=(min_age, max_age),
    step=1,
)

# Aplicar filtros
filtered_df = df[
    (df["Department"].isin(selected_depts))
    & (df["OverTime"].isin(selected_overtime))
    & (df["MonthlyIncome"].between(income_range[0], income_range[1]))
    & (df["Age"].between(age_range[0], age_range[1]))
]
if selected_attr != "All":
    filtered_df = filtered_df[filtered_df["Attrition"] == selected_attr]

# --- Sección 1: Exploración de datos ---
st.header("1. Exploración de datos")

if filtered_df.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados. Ajusta los filtros en el panel lateral.")
    st.stop()

metric_col = st.selectbox(
    "Selecciona la variable numérica para calcular Media y Desviación Estándar:",
    options=["MonthlyIncome", "Age", "YearsAtCompany", "DistanceFromHome", "TotalWorkingYears"],
    index=0,
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Conteo de registros", f"{len(filtered_df):,}")
c2.metric(f"Media ({metric_col})", f"{filtered_df[metric_col].mean():,.2f}")
c3.metric(f"Desviación estándar ({metric_col})", f"{filtered_df[metric_col].std():,.2f}")
rot_pct = filtered_df["Attrition_Flag"].mean() * 100
c4.metric("Tasa de rotación (Attrition = Yes)", f"{rot_pct:.2f}%")

st.subheader("Tabla filtrable de colaboradores")
display_cols = [
    "EmployeeNumber",
    "Department",
    "JobRole",
    "Age",
    "MonthlyIncome",
    "OverTime",
    "YearsAtCompany",
    "Attrition",
]
st.dataframe(filtered_df[display_cols], use_container_width=True, height=300)

# --- Sección 2: Visualizaciones (conectadas a filtros) ---
st.header("2. Visualizaciones interactivas")

col_v1, col_v2 = st.columns(2)

with col_v1:
    st.subheader("Tasa de rotación por departamento (%)")
    dept_summary = (
        filtered_df.groupby("Department", observed=False)["Attrition_Flag"]
        .agg(total="count", exits="sum")
        .reset_index()
    )
    dept_summary["tasa_rotacion"] = np.where(
        dept_summary["total"] > 0,
        dept_summary["exits"] / dept_summary["total"] * 100,
        0.0,
    )
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.barplot(
        data=dept_summary,
        x="Department",
        y="tasa_rotacion",
        hue="Department",
        palette="Blues_d",
        legend=False,
        ax=ax1,
    )
    ax1.set_ylabel("Tasa de rotación (%)")
    ax1.set_xlabel("Departamento")
    ax1.set_title("Rotación según departamento (según filtro activo)")
    for container in ax1.containers:
        ax1.bar_label(container, fmt="%.1f%%", padding=3)
    plt.tight_layout()
    st.pyplot(fig1)

with col_v2:
    st.subheader("Distribución de ingreso mensual por rotación")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    if filtered_df["Attrition"].nunique() > 0:
        order_vals = [x for x in ["No", "Yes"] if x in filtered_df["Attrition"].unique()]
        sns.boxplot(
            data=filtered_df,
            x="Attrition",
            y="MonthlyIncome",
            hue="Attrition",
            order=order_vals,
            palette={"No": "#4C72B0", "Yes": "#DD8452"},
            legend=False,
            ax=ax2,
        )
    ax2.set_xlabel("Rotación (Attrition)")
    ax2.set_ylabel("Ingreso mensual (MonthlyIncome)")
    ax2.set_title("Ingreso mensual según permanencia o baja")
    plt.tight_layout()
    st.pyplot(fig2)

st.subheader("Volumen de colaboradores por horas extra y rotación")
fig3, ax3 = plt.subplots(figsize=(8, 3.8))
sns.countplot(
    data=filtered_df,
    x="OverTime",
    hue="Attrition",
    palette={"No": "#4C72B0", "Yes": "#DD8452"},
    ax=ax3,
)
ax3.set_xlabel("Horas extra (OverTime)")
ax3.set_ylabel("Cantidad de colaboradores")
ax3.set_title("Relación entre horas extra y rotación")
plt.tight_layout()
st.pyplot(fig3)

# --- Sección 3: Validación estadística ---
st.header("3. Validación estadística")

inc_yes = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
inc_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
t_stat, p_val_t = stats.ttest_ind(inc_yes, inc_no, equal_var=False)

ct_ot = pd.crosstab(df["OverTime"], df["Attrition"])
chi2_stat, p_val_chi, _, _ = stats.chi2_contingency(ct_ot)

st.markdown(
    f"""
    * **Prueba *t* de Welch (Ingreso mensual entre quienes salen y quienes se quedan):**
      * Promedio quienes salen (`Yes`): **${inc_yes.mean():,.2f}** | Promedio quienes permanecen (`No`): **${inc_no.mean():,.2f}**.
      * Resultado: $t = {t_stat:.2f}$, $p = {p_val_t:.2e}$.
      * **Traducción sencilla:** La diferencia salarial entre quienes renuncian y quienes continúan no es casualidad; en promedio, quienes dejan la empresa ganan alrededor de **$2,045 menos al mes**.
    * **Prueba Chi-cuadrado (Horas extra vs. Rotación):**
      * Resultado: $\\chi^2 = {chi2_stat:.2f}$, $p = {p_val_chi:.2e}$.
      * **Traducción sencilla:** Hacer horas extra está fuertemente asociado con una mayor rotación (**30.53 %** de rotación en quienes hacen horas extra frente a **10.44 %** en quienes no).
    """
)

# --- Sección 4: Narrativa para audiencia no técnica ---
st.header("4. Resumen ejecutivo para toma de decisiones")

st.markdown(
    """
    **¿Qué analicé?**  
    Analicé los registros de **1,470 colaboradores** del dataset de IBM HR Analytics para entender qué factores acompañan la salida de personal (*Attrition*), observando áreas como departamentos, compensación mensual, carga de horas extra y antigüedad.

    **¿Qué encontré?**  
    La rotación general de la empresa es del **16.12 %** (237 salidas). El área de **Sales** presenta la tasa de rotación más alta (**20.63 %**), seguida de **Human Resources** (**19.05 %**) y **Research & Development** (**13.84 %**). Además, quienes salen perciben en promedio un ingreso mensual menor (**$4,787.09** frente a **$6,832.74** de quienes permanecen), y la rotación entre quienes realizan horas extra alcanza el **30.53 %**, triplicando el **10.44 %** de quienes no las realizan.

    **¿Qué significa?**  
    Que la salida de talento no ocurre al azar: se concentra en puestos comerciales y operativos con menor remuneración relativa y en equipos sometidos a sobrecarga laboral o horas extra frecuentes. Perder estas personas implica costos de reclutamiento, inducción y pérdida de continuidad en la operación.

    **¿Qué se recomendaría?**  
    Revisar las bandas salariales y comisiones de los roles de entrada y comerciales con mayor rotación, monitorear y redistribuir la carga de horas extra en los equipos críticos, y aplicar entrevistas de retención tempranas en las áreas de mayor salida antes de que se acumule el desgaste.
    """
)

st.subheader("Gráficos clave para dirección")
exec_c1, exec_c2 = st.columns(2)

with exec_c1:
    ot_rate_df = (
        df.groupby("OverTime")["Attrition_Flag"]
        .mean()
        .mul(100)
        .reset_index(name="Tasa_Rotacion_Pct")
    )
    fig_e1, ax_e1 = plt.subplots(figsize=(6, 3.8))
    sns.barplot(
        data=ot_rate_df,
        x="OverTime",
        y="Tasa_Rotacion_Pct",
        hue="OverTime",
        palette="Oranges",
        legend=False,
        ax=ax_e1,
    )
    ax_e1.set_title("¿Qué encontré? Rotación según horas extra (%)")
    ax_e1.set_xlabel("¿Realiza horas extra? (OverTime)")
    ax_e1.set_ylabel("% de colaboradores que salen")
    for c in ax_e1.containers:
        ax_e1.bar_label(c, fmt="%.1f%%", padding=3)
    plt.tight_layout()
    st.pyplot(fig_e1)

with exec_c2:
    inc_mean_df = (
        df.groupby("Attrition")["MonthlyIncome"]
        .mean()
        .reindex(["No", "Yes"])
        .reset_index()
    )
    fig_e2, ax_e2 = plt.subplots(figsize=(6, 3.8))
    sns.barplot(
        data=inc_mean_df,
        x="Attrition",
        y="MonthlyIncome",
        hue="Attrition",
        palette="Teal",
        legend=False,
        ax=ax_e2,
    )
    ax_e2.set_title("¿Qué significa? Ingreso mensual promedio según rotación")
    ax_e2.set_xlabel("Rotación (No = Permanece, Yes = Sale)")
    ax_e2.set_ylabel("Ingreso mensual promedio")
    for c in ax_e2.containers:
        ax_e2.bar_label(c, fmt="$%.0f", padding=3)
    plt.tight_layout()
    st.pyplot(fig_e2)
