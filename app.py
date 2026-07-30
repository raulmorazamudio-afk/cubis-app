import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Configuración de página
st.set_page_config(page_title="Simulador de Cubicaje", layout="wide", page_icon="📦")

st.title("📦 Simulador Visual de Cubicaje y Paletizado")
st.write("Introduce las dimensiones para calcular la disposición exacta y visualizar la carga en 3D.")

# --- FORMULARIO DE ENTRADA ---
col_pallet, col_caja, col_config = st.columns(3)

with col_pallet:
    st.subheader("1. Pallet")
    p_largo = st.number_input("Largo (cm)", value=110.0, step=1.0)
    p_ancho = st.number_input("Ancho (cm)", value=100.0, step=1.0)
    p_alto = st.number_input("Alto base madera (cm)", value=15.0, step=1.0)

with col_caja:
    st.subheader("2. Caja")
    c_largo = st.number_input("Largo caja (cm)", value=54.0, step=1.0)
    c_ancho = st.number_input("Ancho caja (cm)", value=44.0, step=1.0)
    c_alto = st.number_input("Alto caja (cm)", value=28.0, step=1.0)

with col_config:
    st.subheader("3. Objetivo")
    total_cajas = st.number_input("Total de cajas requeridas", value=24, step=1)

# BOTÓN DE SIMULACIÓN
btn_calcular = st.button("🚀 Simular Cubicaje", type="primary", use_container_width=True)

if btn_calcular:
    # --- CÁLCULOS ---
    nx = int(p_largo // c_largo)
    ny = int(p_ancho // c_ancho)
    cajas_capa = nx * ny

    if cajas_capa == 0:
        st.error("⚠️ La caja es demasiado grande para las dimensiones del pallet.")
    else:
        capas = int(np.ceil(total_cajas / cajas_capa))
        altura_carga = capas * c_alto
        altura_total = altura_carga + p_alto

        # Métricas
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Cajas por capa", f"{cajas_capa} u. ({nx}x{ny})")
        m2.metric("Capas de altura", f"{capas} capas")
        m3.metric("Altura total carga", f"{altura_carga:.0f} cm")
        m4.metric("Altura con pallet", f"{altura_total:.0f} cm")

        # --- FIGURA 3D ---
        fig = go.Figure()

        # Dibujar Pallet
        fig.add_trace(go.Mesh3d(
            x=[0, p_largo, p_largo, 0, 0, p_largo, p_largo, 0],
            y=[0, 0, p_ancho, p_ancho, 0, 0, p_ancho, p_ancho],
            z=[0, 0, 0, 0, p_alto, p_alto, p_alto, p_alto],
            i=[7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2],
            j=[3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3],
            k=[0, 7, 5, 3, 6, 7, 1, 1, 5, 5, 7, 6],
            color='#D2B48C', opacity=0.8, name="Pallet"
        ))

        # Dibujar Cajas
        count = 0
        for z_idx in range(capas):
            for x_idx in range(nx):
                for y_idx in range(ny):
                    if count >= total_cajas:
                        break
                    x0, y0, z0 = x_idx * c_largo, y_idx * c_ancho, p_alto + (z_idx * c_alto)
                    x1, y1, z1 = x0 + c_largo, y0 + c_ancho, z0 + c_alto

                    fig.add_trace(go.Mesh3d(
                        x=[x0, x1, x1, x0, x0, x1, x1, x0],
                        y=[y0, y0, y1, y1, y0, y0, y1, y1],
                        z=[z0, z0, z0, z0, z1, z1, z1, z1],
                        i=[7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2],
                        j=[3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3],
                        k=[0, 7, 5, 3, 6, 7, 1, 1, 5, 5, 7, 6],
                        color='#C29B38', opacity=1.0, flatshading=True,
                        hoverinfo="none"
                    ))
                    count += 1

        fig.update_layout(
            scene=dict(
                xaxis=dict(title="Largo (cm)", showbackground=False),
                yaxis=dict(title="Ancho (cm)", showbackground=False),
                zaxis=dict(title="Alto (cm)", showbackground=False),
                aspectmode='data'
            ),
            margin=dict(l=0, r=0, b=0, t=0),
            paper_bgcolor="white"
        )

        st.plotly_chart(fig, use_container_width=True)
