import streamlit as st
import pandas as pd

if "table_data" not in st.session_state:
    st.session_state.table_data = pd.DataFrame(
        columns=['Producto', 'Cantidad', 'Precio Unitario', 'Subtotal', 'Impuesto']
    )

if "facturas" not in st.session_state:
    st.session_state.facturas = []

if "form_key" not in st.session_state:
    st.session_state.form_key = 0

if "nombre_producto_input" not in st.session_state:
    st.session_state.nombre_producto_input = ""

st.title("Mercado Galo")

def calcular_subtotal(nombre_producto, cantidad, precio):
    subtotal = float(precio) * float(cantidad)
    impuesto = subtotal * 0.1815
    nueva_fila = {
        'Producto': nombre_producto,
        'Cantidad': cantidad,
        'Precio Unitario': float(precio),
        'Subtotal': subtotal,
        'Impuesto': impuesto
    }

    st.session_state.table_data = pd.concat(
        [st.session_state.table_data,
          pd.DataFrame([nueva_fila])], 
          ignore_index=True  
    )
    st.session_state.form_key += 1
    st.session_state.nombre_producto_input = ""

with st.form("formulario_producto", clear_on_submit=False):
    nombre_producto = st.text_input("Nombre del producto", value=st.session_state.nombre_producto_input, key=f"nombre_{st.session_state.form_key}")
    cantidad = st.number_input("Cantidad", min_value=1, step=1, key=f"cantidad_{st.session_state.form_key}")
    precio = st.number_input("Precio Unitario", min_value=0.0, format="%.2f", key=f"precio_{st.session_state.form_key}")
    
    subtotal_button = st.form_submit_button("Agregar Producto")
    if subtotal_button:
        if nombre_producto.strip():
            calcular_subtotal(nombre_producto, cantidad, precio)
            st.rerun()
        else:
            st.warning("Por favor ingresa el nombre del producto")

col1, col2 = st.columns(2)

with col1:
    if st.button("Calcular Total"):
        if len(st.session_state.table_data) > 0:
            subtotal = st.session_state.table_data['Subtotal'].sum()
            impuesto_total = st.session_state.table_data['Impuesto'].sum()
            total = subtotal + impuesto_total
            
            with st.container(border=True):
                st.metric("Subtotal", f"${subtotal:.2f}")
                st.metric("Impuesto (18.15%)", f"${impuesto_total:.2f}")
                st.metric("Total a pagar", f"${total:.2f}", delta=None)
        else:
            st.warning("Agrega productos primero")

with col2:
    if st.button("Guardar Factura"):
        if len(st.session_state.table_data) > 0:
            numero_factura = len(st.session_state.facturas) + 1
            st.session_state.facturas.append({
                'numero': numero_factura,
                'productos': st.session_state.table_data.copy()
            })
            st.session_state.table_data = pd.DataFrame(
                columns=['Producto', 'Cantidad', 'Precio Unitario', 'Subtotal', 'Impuesto']
            )
            st.session_state.form_key += 1
            st.session_state.nombre_producto_input = ""
            st.success(f"✓ Factura #{numero_factura} guardada")
            st.rerun()
        else:
            st.warning("Agrega productos antes de guardar")

# Mostrar tabla actual
st.subheader("📋 Productos en la factura actual")
if len(st.session_state.table_data) > 0:
    # Formatear la tabla para mostrar
    df_display = st.session_state.table_data.copy()
    df_display['Precio Unitario'] = df_display['Precio Unitario'].apply(lambda x: f"${x:.2f}")
    df_display['Subtotal'] = df_display['Subtotal'].apply(lambda x: f"${x:.2f}")
    df_display['Impuesto'] = df_display['Impuesto'].apply(lambda x: f"${x:.2f}")
    st.table(df_display)
else:
    st.info("No hay productos aún. Agrega productos usando el formulario arriba.")

# Mostrar todas las facturas guardadas
st.subheader("📊 Facturas Guardadas")
if len(st.session_state.facturas) > 0:
    for factura in st.session_state.facturas:
        with st.expander(f"Factura #{factura['numero']}"):
            df_factura = factura['productos'].copy()
            df_factura['Precio Unitario'] = df_factura['Precio Unitario'].apply(lambda x: f"${x:.2f}")
            df_factura['Subtotal'] = df_factura['Subtotal'].apply(lambda x: f"${x:.2f}")
            df_factura['Impuesto'] = df_factura['Impuesto'].apply(lambda x: f"${x:.2f}")
            st.table(df_factura)
            
            # Mostrar totales de la factura
            subtotal_factura = factura['productos']['Subtotal'].sum()
            impuesto_factura = factura['productos']['Impuesto'].sum()
            total_factura = subtotal_factura + impuesto_factura
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Subtotal", f"${subtotal_factura:.2f}")
            with col_b:
                st.metric("Impuesto", f"${impuesto_factura:.2f}")
            with col_c:
                st.metric("Total", f"${total_factura:.2f}")
else:
    st.info("No hay facturas guardadas aún.")

