import socket
import streamlit as st

# Define the raw ZPL template provided
ZPL_TEMPLATE = """CT~~CD,~CC^~CT~
^XA
~TA000
~JSN
^LT0
^MNW
^MTT
^PON
^PMN
^LH0,0
^JMA
^PR6,6
~SD15
^JUS
^LRN
^CI27
^PA0,1,1,0
^XZ
^XA
^MMT
^PW783
^LL384
^LS0
^FT162,56^A0N,45,46^FH\^CI28^FDEXP1234567891001ARQ^FS^CI27
^FO2,7^GB771,369,4^FS
^FO659,333^GFA,373,512,16,:Z64:eJxlkD1qxDAQhZ9xDIYUZgvXOUIOsIVcKL0L6z6CbQx7Cd8g7bJFHMhFVPoIZgWezJMES8jDI0v+9Dw/gAc08gq8WAtYawfd6w4mylJHiQ+gPvTcOzc2TgVUE7nI8S6qb3TkRD2XAU3ia9GC7pb9WSOaUc+YryK7n9cd3Y4kMvQjnySJAXjdYUI+9+Rq7lljyxK2lskT149MMWhyR26WVMK9/sLqn9xVDo4/WwNbEPGHF3JX+MAb9Aeco/Yf4uWB4h9PJ/KpcLOhlSA/B7KfeZV/ZL5AW9eX+bxlf5V56kLBdpUwzxLeZEeZ38Ao/CxRvMbSxYAyP15Ck9pL8wfr7yQU//SHc/JmvaNO7f/TLySEld0=:7C7C
^FT62,112^A0N,34,33^FH\^CI28^FD10226417 - 30 MIL^FS^CI27
^FO4,67^GB769,0,4^FS
^FO390,78^GFA,29,1124,4,:Z64:eJxjYBgFo2AUjALaAQAEZAAB:DA92
^FT444,112^A0N,34,33^FH\^CI28^FD10226446 - 10 MIL^FS^CI27
^FT62,155^A0N,34,33^FH\^CI28^FD10215610 - 210 MIL^FS^CI27
^FT62,198^A0N,34,33^FH\^CI28^FD10226004 - 80 MIL^FS^CI27
^FT444,155^A0N,34,33^FH\^CI28^FD10226004 - 80 MIL^FS^CI27
^PQ1,0,1,Y
^XZ"""


def send_to_zebra(ip, port, zpl_data):
    """Sends raw ZPL data to a network-connected Zebra printer."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect((ip, int(port)))
            s.sendall(zpl_data.encode("utf-8"))
        return True, "Sucesso! Etiqueta enviada para a impressora."
    except Exception as e:
        return False, f"Erro ao comunicar com a impressora: {e}"


# --- Streamlit UI Layout ---
st.set_page_config(page_title="Zebra Tag Printer", page_icon="🏷️")

# Sidebar Configuration
st.sidebar.header("⚙️ Configurações da Impressora")
printer_ip = st.sidebar.text_input("IP da Impressora", value="10.55.22.240")
printer_port = st.sidebar.number_input("Porta", value=9100, step=1)

# Main Screen Layout
st.title("🏷️ Zebra Tag Printer Interface")
st.write("Envie o layout do seu template diretamente para a impressora Zebra.")

st.divider()

# Preview Section
with st.expander("📄 Visualizar Código ZPL do Template", expanded=False):
    st.code(ZPL_TEMPLATE, language="text")

# Print Button Action
if st.button("🖨️ Imprimir Etiqueta", type="primary"):
    if not printer_ip:
        st.error("Por favor, insira um endereço IP válido para a impressora.")
    else:
        with st.spinner("Enviando dados para a impressora Zebra..."):
            success, message = send_to_zebra(
                printer_ip, printer_port, ZPL_TEMPLATE
            )

        if success:
            st.success(message)
        else:
            st.error(message)