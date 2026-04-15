import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(layout="wide")

# =========================
# ESTILO BOCA 💙💛
# =========================
st.markdown("""
    <style>
    .stApp {
        background-color: #0a1e3f;
        color: white;
    }
    h1, h2, h3 {
        color: #ffcc00;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏆 Libertadores 2026 - Modo Dios")

# =========================
# CARGAR DATA
# =========================
df = pd.read_csv("fixture.csv")
df["fecha_dt"] = pd.to_datetime(df["fecha"], format="%d/%m/%Y")

# =========================
# FUNCIONES
# =========================

def calcular_tabla(df):

    tabla = []

    for g in df["grupo"].unique():

        data = df[df["grupo"] == g]
        equipos = set(data["local"]).union(set(data["visitante"]))

        stats = {e: {"pts":0, "gf":0, "gc":0} for e in equipos}

        for _, row in data.iterrows():

            if pd.isna(row["goles_local"]) or pd.isna(row["goles_visitante"]):
                continue

            l = row["local"]
            v = row["visitante"]
            gl = int(row["goles_local"])
            gv = int(row["goles_visitante"])

            stats[l]["gf"] += gl
            stats[l]["gc"] += gv

            stats[v]["gf"] += gv
            stats[v]["gc"] += gl

            if gl > gv:
                stats[l]["pts"] += 3
            elif gv > gl:
                stats[v]["pts"] += 3
            else:
                stats[l]["pts"] += 1
                stats[v]["pts"] += 1

        tabla_grupo = []

        for equipo, s in stats.items():
            tabla_grupo.append({
                "grupo": g,
                "equipo": equipo,
                "pts": s["pts"],
                "dif": s["gf"] - s["gc"],
                "gf": s["gf"]
            })

        tabla_grupo = sorted(tabla_grupo, key=lambda x: (x["pts"], x["dif"], x["gf"]), reverse=True)
        tabla.extend(tabla_grupo)

    return pd.DataFrame(tabla)


def armar_octavos(tabla):

    clasificados = {}

    for g in tabla["grupo"].unique():
        tg = tabla[tabla["grupo"] == g]
        clasificados[g] = tg.head(2)["equipo"].tolist()

    # solo arma si hay todos los grupos
    if len(clasificados) < 2:
        return []

    cruces = []
    grupos = sorted(clasificados.keys())

    for i in range(0, len(grupos), 2):
        g1 = grupos[i]
        g2 = grupos[i+1] if i+1 < len(grupos) else None

        if g2:
            cruces.append((clasificados[g1][0], clasificados[g2][1]))
            cruces.append((clasificados[g2][0], clasificados[g1][1]))

    return cruces


def jugar_eliminacion(partidos, nombre):

    st.subheader(f"🏆 {nombre}")

    ganadores = []

    for i, (a, b) in enumerate(partidos):

        col1, col2, col3 = st.columns([3,1,1])

        col1.write(f"{a} 🆚 {b}")

        g1 = col2.number_input(f"{nombre}_{i}_1", 0, 20, key=f"{nombre}_{i}_1")
        g2 = col3.number_input(f"{nombre}_{i}_2", 0, 20, key=f"{nombre}_{i}_2")

        if st.button(f"Confirmar {nombre} {i}", key=f"btn_{nombre}_{i}"):

            if g1 > g2:
                ganador = a
            elif g2 > g1:
                ganador = b
            else:
                ganador = a  # desempate simple

            st.success(f"Pasa: {ganador}")
            ganadores.append(ganador)

    return ganadores


# =========================
# TABS
# =========================
tab1, tab2, tab3 = st.tabs(["📊 Tablas", "📅 Fixture", "🏆 Eliminación"])

# =========================
# TAB 1
# =========================
with tab1:

    tabla = calcular_tabla(df)

    for g in tabla["grupo"].unique():
        st.write(f"### Grupo {g}")
        tg = tabla[tabla["grupo"] == g]
        st.dataframe(tg)

        top2 = tg.head(2)
        st.success(f"Pasan: {top2.iloc[0]['equipo']} y {top2.iloc[1]['equipo']}")


# =========================
# TAB 2
# =========================
with tab2:

    for i, row in df.iterrows():

        jugado = pd.notna(row["goles_local"]) and pd.notna(row["goles_visitante"])
        pasado = row["fecha_dt"] < datetime.now()

        col1, col2, col3, col4 = st.columns([2,1,1,2])

        col1.write(f"{row['local']} vs {row['visitante']}")
        col4.write(row["fecha"])

        if jugado or pasado:
            col2.write(row["goles_local"])
            col3.write(row["goles_visitante"])
        else:
            g1 = col2.number_input(f"g1_{i}", 0, 20)
            g2 = col3.number_input(f"g2_{i}", 0, 20)

            if st.button(f"Guardar {i}"):
                df.at[i, "goles_local"] = g1
                df.at[i, "goles_visitante"] = g2
                df.to_csv("fixture.csv", index=False)
                st.rerun()


# =========================
# TAB 3
# =========================
with tab3:

    tabla = calcular_tabla(df)
    octavos = armar_octavos(tabla)

    if len(octavos) == 0:
        st.warning("Faltan datos para armar cruces")
    else:

        ganadores_8 = jugar_eliminacion(octavos, "Octavos")

        if len(ganadores_8) >= 2:
            cuartos = [(ganadores_8[i], ganadores_8[i+1]) for i in range(0, len(ganadores_8), 2)]
            ganadores_4 = jugar_eliminacion(cuartos, "Cuartos")

            if len(ganadores_4) >= 2:
                semi = [(ganadores_4[i], ganadores_4[i+1]) for i in range(0, len(ganadores_4), 2)]
                ganadores_2 = jugar_eliminacion(semi, "Semifinal")

                if len(ganadores_2) == 2:
                    final = [(ganadores_2[0], ganadores_2[1])]
                    ganador = jugar_eliminacion(final, "Final")

                    if ganador:
                        st.success(f"🏆 CAMPEÓN: {ganador[0]}")
