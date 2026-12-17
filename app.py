import streamlit as st
from google import genai

# 1. Configurazione della pagina
st.set_page_config(
    page_title="A sua disposizione, capo",
    page_icon="💼",
    layout="wide"
)

# 2. Stile CSS personalizzato: Minimal, elegante, niente blu acceso
st.markdown("""
    <style>
    /* Sfondo principale pulito scuro */
    .stApp {
        background-color: #121212;
        color: #E0E0E0;
    }
    /* Etichette dei campi minimal */
    label, .stRadio label {
        color: #B0B0B0 !important;
        font-weight: 500 !important;
    }
    /* Caselle di testo grigio antracite con bordi sottili */
    .stTextInput input, .stTextArea textarea {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border: 1px solid #333333 !important;
        border-radius: 8px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #666666 !important;
        box-shadow: none !important;
    }
    /* Bottone principale elegante (chiaro/grigio perla su sfondo scuro) */
    .stButton > button {
        background-color: #2C2C2E !important;
        color: #FFFFFF !important;
        border: 1px solid #48484A !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 500 !important;
        width: 100%;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #3A3A3C !important;
        border-color: #8E8E93 !important;
    }
    /* Schede (Tabs) minimal */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #2C2C2E;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8E8E93 !important;
        background-color: transparent !important;
        border: none !important;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        color: #FFFFFF !important;
        border-bottom: 2px solid #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Recupero delle chiavi API dai "Secrets" di Streamlit
chiavi = []
for nome_secret in ["GEMINI_API_KEY", "GEMINI_API_KEY_2"]:
    if nome_secret in st.secrets and st.secrets[nome_secret]:
        chiavi.append(st.secrets[nome_secret])

def chiama_gemini_sicuro(prompt):
    if not chiavi:
        return "⚠️ Nessuna chiave API trovata nei Secrets di Streamlit."
    ultimo_errore = ""
    for chiave in chiavi:
        try:
            client = genai.Client(api_key=chiave)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            return response.text
        except Exception as e:
            ultimo_errore = str(e)
            continue
    return f"Si è verificato un errore con le chiavi API. Riprova tra poco.\nDettaglio: {ultimo_errore}"

# --- INTERFACCIA ---

st.title("A sua disposizione, capo")

tab1, tab2 = st.tabs(["Scrivi Email Veloce", "Riassumi Email Ricevuta"])

with tab1:
    col1, col2 = st.columns(2, gap="large")
    
    with col1:
        destinatario = st.text_input(
            "A chi scrivi? (Nome o Azienda)",
            placeholder="Es. Marco Rossi / Ferramenta Verdi"
        )
        appunto = st.text_area(
            "Cosa devi dirgli? (Scrivi anche di fretta)",
            height=150,
            placeholder="Es. di a marco ke il preventivo è pronto ma vale fino a venerdi"
        )
        tono = st.radio(
            "Che tono vuoi usare?",
            ["Formale", "Amichevole (cliente abituale)", "Sollecito educato"],
            horizontal=True
        )
        btn_genera = st.button("Scrivi Email con l'IA")

    with col2:
        if "email_generata" not in st.session_state:
            st.session_state.email_generata = ""

        if btn_genera:
            if not appunto.strip():
                st.warning("Scrivi prima un breve appunto su cosa vuoi comunicare!")
            else:
                with st.spinner("Sto scrivendo..."):
                    nome = destinatario.strip() if destinatario.strip() else "un cliente"
                    prompt = f"""
                    Sei un assistente esecutivo esperto per un rappresentante commerciale italiano.
                    Scrivi un'email professionale, chiara e naturale pronta da inviare (includi anche un'Oggetto efficace in cima).
                    
                    - Destinatario: {nome}
                    - Tono desiderato: {tono}
                    - Contenuto / appunto veloce da comunicare: {appunto}
                    
                    Non aggiungere commenti extra prima o dopo, scrivi solo l'oggetto e il corpo della mail. Termina la mail lasciando [Il tuo Nome] alla fine.
                    """
                    st.session_state.email_generata = chiama_gemini_sicuro(prompt)

        st.text_area(
            "Email pronta (puoi modificarla o copiarla)",
            value=st.session_state.email_generata,
            height=300
        )

with tab2:
    testo_lungo = st.text_area(
        "Incolla qui l'email lunga che hai ricevuto",
        height=180,
        placeholder="Incolla il testo della mail del cliente..."
    )
    btn_riassumi = st.button("Riassumi con l'IA")

    if "riassunto_generato" not in st.session_state:
        st.session_state.riassunto_generato = ""

    if btn_riassumi:
        if not testo_lungo.strip():
            st.warning("Incolla prima il testo dell'email che hai ricevuto!")
        else:
            with st.spinner("Sto analizzando l'email..."):
                prompt = f"""
                Sei un assistente per un rappresentante commerciale molto impegnato.
                Analizza questa email ricevuta da un cliente e restituisci:
                1. Un riassunto in massimo 3 punti elenco chiarissimi.
                2. Una riga finale chiamata "Azione richiesta:" che spiega cosa deve fare il rappresentante (es. rispondere con un preventivo, richiamare, ecc.).
                
                Email da analizzare:
                {testo_lungo}
                """
                st.session_state.riassunto_generato = chiama_gemini_sicuro(prompt)

    st.text_area(
        "Cosa vuole il cliente in breve:",
        value=st.session_state.riassunto_generato,
        height=200
    )
