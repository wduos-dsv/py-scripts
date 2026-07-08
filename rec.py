import socket
import time
import streamlit as st
from Crypto.Hash import SHA256

def get_unique_10_digit_code():
    """Generates a unique 10-digit code using SHA-256 of the current timestamp."""
    timestamp_str = str(time.time()).encode('utf-8')
    hash_obj = SHA256.new(data=timestamp_str)
    hash_hex = hash_obj.hexdigest()
    unique_int = int(hash_hex, 16)
    return str(unique_int)[-10:]

def send_to_printer(ip, port, zpl_data):
    """Sends raw ZPL data directly to the Zebra printer via TCP/IP socket."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect((ip, port))
            s.sendall(zpl_data.encode('utf-8'))
        return True, "Sucesso"
    except Exception as e:
        return False, str(e)

# --- Streamlit UI Configuration ---
st.set_page_config(page_title="Impressão de etiquetas REC", page_icon="🏷️", layout="centered")

st.title("Impressão de etiquetas REC")
st.markdown("Imprima etiquetas LPN no formulário abaixo.")
st.markdown("---")

# Sidebar Configuration for Network Info
st.sidebar.header("⚙️ Configurações da Impressora")
printer_ip = st.sidebar.text_input("IP da Impressora", value="10.55.22.240")
printer_port = st.sidebar.number_input("Porta", value=9100, step=1)

# --- Selection of Mode ---
mode = st.selectbox(
    "Selecione o modo de impressão:",
    ["Sequencial", "Reimpressão Manual"]
)

# Render fields based on selected mode
if mode == "Sequencial":
    total_labels = st.number_input(
        "Quantas etiquetas serão impressas?", 
        min_value=1, 
        max_value=999, 
        value=1, 
        step=1,
        help="Escolha um número entre 1 e 999"
    )
    manual_code = None
else:
    st.write("Insira o código numérico da LPN:")
    
    # Visual framing using columns to simulate Prefix - Input - Suffix
    col1, col2, col3 = st.columns([1, 4, 1])
    
    with col1:
        st.text_input("Prefixo", value="REC", disabled=True, label_visibility="collapsed")
        
    with col2:
        manual_code = st.text_input(
            "Código de 13 dígitos",
            max_chars=13,
            placeholder="1234567891001",
            label_visibility="collapsed",
            help="Insira apenas os 13 números centrais."
        )
        
    with col3:
        st.text_input("Sufixo", value="ARQ", disabled=True, label_visibility="collapsed")
        
    total_labels = 1  # Manual mode prints exactly 1 specific label

# Trigger Action Button
if st.button("Iniciar Impressão", type="primary"):
    
    # Validation for manual mode
    if mode == "Reimpressão Manual":
        if not manual_code or not manual_code.isdigit() or len(manual_code) != 13:
            st.error("❌ O código inserido deve conter exatamente 13 dígitos numéricos.")
            st.stop()
            
    # 1. Setup sequence generation/retrieval
    if mode == "Sequencial":
        with st.spinner("Gerando sequência única..."):
            unique_code = get_unique_10_digit_code()
        st.info(f"**Sequência única deste lote:** `{unique_code}`")
    
    # 2. Build configuration header
    all_labels_zpl = (
        "~CT~~CD,~CC^~CT~\n"
        "^XA\n~TA000\n~JSN\n^LT0\n^MNW\n^MTT\n^PON\n^PMN\n^LH0,0\n^JMA\n^PR6,6\n~SD15\n^JUS\n^LRN\n^CI27\n^PA0,1,1,0\n^XZ\n"
    )

    # 3. Assemble the string sequence loop
    for counter in range(1, total_labels + 1):
        if mode == "Sequencial":
            counter_str = f"{counter:03d}"
            barcode_payload = f"REC{unique_code}{counter_str}ARQ"
        else:
            # Manual mode uses the exact 13 digits provided by the user
            barcode_payload = f"REC{manual_code}ARQ"
        
        label_zpl = (
            f"^XA\n"
            f"^MMT\n"
            f"^PW783\n"
            f"^LL384\n"
            f"^LS0\n"
            f"^FO2,7^GB771,369,4^FS\n"
            f"^FT300,145^A0N,102,101^FH\\^CI28^FDLPN^FS^CI27\n"
            f"^FO140,170^BY2^BCN,100,N,N,N^FD{barcode_payload}^FS\n"
            f"^FT165,320^A0N,48,46^FD{barcode_payload}^FS\n"
            f"^FO659,333^GFA,373,512,16,:Z64:eJxlkD1qxDAQhZ9xDIYUZgvXOUIOsIVcKL0L6z6CbQx7Cd8g7bJFHMhFVPoIZgWezJMES8jDI0v+9Dw/gAc08gq8WAtYard/6w4mylJHiQ+gPvTcOzc2TgVUE7nI8S6qb3TkRD2XAU3ia9GC7pb9WSOaUc+YryK7n9cd3Y4kMvQjnySJAXjdYUI+9+Rq7lljyxK2lskT149MMWhyR26WVMK9/sLqn9xVDo4/WwNbEPGHF3JX+MAb9Aeco/Yf4uWB4h9PJ/KpcLOhlSA/B7KfeZV/ZL5AW9eX+bxlf5V56kLBdpUwzxLeZEeZ38Ao/CxRvMbSxYAyP15Ck9pL8wfr7yQU//SHc/JmvaNO7f/TLySEld0=:7C7C\n"
            f"^PQ1,0,1,Y\n"
            f"^XZ\n"
        )
        all_labels_zpl += label_zpl

    # 4. Stream to the Zebra device
    with st.spinner(f"Enviando dados de impressão para {printer_ip}..."):
        success, details = send_to_printer(printer_ip, printer_port, all_labels_zpl)
        
    if success:
        st.success(f"🖨️ Impressão de **{total_labels}** etiqueta(s) enviada(s) para impressão!")
    else:
        st.error(f"❌ Erro ao tentar se conectar à impressora em `{printer_ip}:{printer_port}`.")
        st.caption(f"Detalhes técnicos: {details}")
