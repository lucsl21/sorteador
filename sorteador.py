from html import escape
from pathlib import Path
from secrets import choice
import time

import streamlit as st

from sorteador_utils import ler_participantes, logo_html


BASE_DIR = Path(__file__).resolve().parent
LOGOS_DIR = BASE_DIR / "assets" / "patrocinadores"
EXTENSOES_LOGO = {".png", ".jpg", ".jpeg", ".webp"}
DURACAO_ROLETA = 4

st.set_page_config(
    page_title="Encontro Pharmic", page_icon="🎉", layout="wide",
    initial_sidebar_state="expanded",
)


def iniciar_estado():
    for chave, valor in {
        "participantes": [], "nomes_restantes": [], "repetidos": 0,
        "ultimo_sorteado": None, "celebrar": False, "versao_lista": 0,
        "ultima_cor_roleta": None,
    }.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def reiniciar():
    st.session_state.participantes = []
    st.session_state.nomes_restantes = []
    st.session_state.repetidos = 0
    st.session_state.versao_lista += 1
    st.session_state.ultimo_sorteado = None
    st.session_state.celebrar = False


@st.cache_data(show_spinner=False)
def preparar_logo(nome, conteudo):
    """Prepara a imagem sem legenda visível."""
    return logo_html(nome, conteudo)


def mostrar_patrocinadores(arquivos):
    logos = {}
    avisos = []
    if LOGOS_DIR.exists():
        for caminho in sorted(LOGOS_DIR.iterdir()):
            if caminho.is_file() and caminho.suffix.lower() in EXTENSOES_LOGO:
                try:
                    if caminho.stat().st_size > 5 * 1024 * 1024:
                        raise ValueError("a imagem deve ter no máximo 5 MB")
                    logos[caminho.name] = preparar_logo(caminho.name, caminho.read_bytes())
                except (ValueError, OSError) as erro:
                    avisos.append(f"{caminho.name}: {erro}")
    for arquivo in arquivos:
        try:
            logos[arquivo.name] = preparar_logo(arquivo.name, arquivo.getvalue())
        except ValueError as erro:
            avisos.append(f"{arquivo.name}: {erro}")
    for aviso in avisos:
        st.sidebar.warning(aviso)
    if logos:
        st.markdown(
            '<section class="sponsors" aria-label="Empresas doadoras">'
            '<h2>Nosso agradecimento às empresas parceiras!</h2>'
            '<div class="sponsor-grid">' + "".join(logos.values()) + '</div>',
            unsafe_allow_html=True,
        )


iniciar_estado()

with st.sidebar:
    st.header("⚙️ Controles")
    st.caption("Recolha esta barra para dar mais espaço ao sorteio.")

    if not st.session_state.participantes:
        st.subheader("Participantes")
        arquivo = st.file_uploader(
            "Enviar lista CSV", type=["csv"],
            key=f"lista_{st.session_state.versao_lista}",
            help="Nomes na primeira coluna, com ou sem cabeçalho. Para nomes iguais, inclua a matrícula junto ao nome.",
        )
        if arquivo is not None:
            try:
                nomes, repetidos = ler_participantes(arquivo.getvalue())
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.session_state.participantes = nomes
                st.session_state.nomes_restantes = nomes.copy()
                st.session_state.repetidos = repetidos
    if st.session_state.participantes:
        total = len(st.session_state.participantes)
        restantes = len(st.session_state.nomes_restantes)
        st.write(f"{total} participantes · {restantes} restantes")
        if st.session_state.repetidos:
            st.caption(f"Nomes repetidos removidos: {st.session_state.repetidos}.")
        st.button("Limpar e carregar nova lista", on_click=reiniciar, key="reiniciar")

    with st.expander("Empresas doadoras"):
        logos_enviadas = st.file_uploader(
            "Adicionar logos", type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True, key="logos_enviadas",
            help="Até 5 MB por imagem.",
        )
        st.caption("Logos enviadas aqui valem apenas para esta sessão.")

titulo = "clamp(2.5rem, 7vw, 11.25rem)"
ganhador = "clamp(3rem, 8vw, 10rem)"
botao = "clamp(1.5rem, 3vw, 3.5rem)"
st.markdown(f"""
<style>
    .block-container {{ padding-top: 4rem; padding-bottom: 2rem; }}
    .main-header {{
        text-align: center; color: #2F3286; font-size: {titulo} !important;
        font-weight: 800; line-height: 1.05; margin: .5rem 0 1.5rem;
        overflow-wrap: anywhere;
    }}
    .event-label {{ text-align: center; font-size: 1.3rem; margin: 0; }}
    .winner-animation {{
        animation: fadeIn .8s ease-in-out; text-align: center;
        color: #176b35; background: linear-gradient(135deg, #f5f5f5, #e8f5e8);
        padding: clamp(1rem, 3vw, 2.5rem); border-radius: 20px;
        margin: 1.5rem 0; overflow-wrap: anywhere;
    }}
    .winner-label {{ font-size: clamp(1.2rem, 2vw, 2rem); margin-bottom: .5rem; }}
    .winner-name {{ font-size: {ganhador}; font-weight: 800; line-height: 1.15; }}
    .roulette-stage {{ display: flex; justify-content: center; padding: 1.5rem 0; }}
    .roulette-frame {{ position: relative; width: clamp(180px, 35vw, 360px); max-width: 100%; }}
    .roulette-frame::before {{
        content: ""; position: absolute; top: -8px; left: 50%; z-index: 1;
        transform: translateX(-50%); border-left: 18px solid transparent;
        border-right: 18px solid transparent; border-top: 36px solid #1f2937;
    }}
    .roulette-wheel {{
        width: 100%; aspect-ratio: 1; border-radius: 50%; position: relative;
        border: 6px solid white; box-sizing: border-box;
        background: repeating-conic-gradient(
            #2563eb 0deg 30deg, #16a34a 30deg 60deg,
            #f97316 60deg 90deg, #9333ea 90deg 120deg
        );
        box-shadow: 0 6px 24px #00000026;
        animation: girarRoleta {DURACAO_ROLETA}s cubic-bezier(.12, .65, .15, 1) forwards;
    }}
    .roulette-wheel::after {{
        content: ""; position: absolute; inset: 37%; border-radius: 50%;
        background: white; box-shadow: 0 2px 10px #00000026;
    }}
    /* O Markdown remove estilos inline; as classes preservam a parada de cada cor.
       O ponteiro está no topo: seis voltas menos o centro da faixa de 30 graus. */
    .roulette-cor-0 {{ --angulo-final: 2145deg; }}
    .roulette-cor-1 {{ --angulo-final: 2115deg; }}
    .roulette-cor-2 {{ --angulo-final: 2085deg; }}
    .roulette-cor-3 {{ --angulo-final: 2055deg; }}
    @keyframes girarRoleta {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(var(--angulo-final)); }} }}
    [data-testid="stMain"] button[kind="primary"],
    .main button[kind="primary"] {{
        background-color: #2F3286; color: white; border-radius: 14px;
        min-height: 80px; padding: .8rem 2rem; height: auto;
    }}
    [data-testid="stMain"] button[kind="primary"] p,
    .main button[kind="primary"] p {{ font-size: {botao}; font-weight: 700; }}
    .sponsors {{ text-align: center; margin-top: 2rem; padding-top: 1rem;
        border-top: 1px solid #b8bfd0; }}
    .sponsors h2 {{ font-size: clamp(1.3rem, 2vw, 2rem); }}
    .sponsor-grid {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 1rem; }}
    .sponsor-card {{ flex: 0 1 290px; max-width: 100%; margin: 0;
        padding: 1rem; background: white; color: #1f2937; border-radius: 14px;
        border: 1px solid #e2e5ee; box-sizing: border-box; }}
    .sponsor-card img {{ width: 100%; height: 140px; object-fit: contain; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: scale(.96); }} to {{ opacity: 1; transform: scale(1); }} }}
    @media (prefers-reduced-motion: reduce) {{
        .winner-animation, .roulette-wheel {{ animation: none; }}
    }}
</style>
""", unsafe_allow_html=True)

logo_local = BASE_DIR / "assets" / "pharmic.webp"
st.image(
    str(logo_local) if logo_local.is_file()
    else "https://pharmic.com.br/Themes/FormulaCertaTheme/Content/images/logo.webp",
    width=280,
)
st.markdown('<p class="event-label">SORTEIO DE BRINDES</p>'
            '<h1 class="main-header">ENCONTRO PHARMIC  JORNADA INTEGRATIVA 2026</h1>', unsafe_allow_html=True)

if not st.session_state.participantes:
    st.info("Carregue a lista de participantes na barra lateral para começar.")
else:
    sortear = st.button(
        "🎯 SORTEAR NOME" if not st.session_state.ultimo_sorteado else "🎯 PRÓXIMO SORTEIO",
        type="primary", use_container_width=True, key="sortear",
        disabled=not st.session_state.nomes_restantes,
    )
    # A mesma área exibe a roleta e o resultado, substituindo o ganhador anterior.
    area_resultado = st.empty()
    if sortear and st.session_state.nomes_restantes:
        cor_roleta = choice([
            cor for cor in range(4) if cor != st.session_state.ultima_cor_roleta
        ])
        area_resultado.markdown(
            '<div class="roulette-stage" role="status" aria-label="Sorteando, aguarde">'
            '<div class="roulette-frame" aria-hidden="true">'
            f'<div class="roulette-wheel roulette-cor-{cor_roleta}"></div></div></div>',
            unsafe_allow_html=True,
        )
        time.sleep(DURACAO_ROLETA + 0.4)
        nome = choice(st.session_state.nomes_restantes)
        st.session_state.nomes_restantes.remove(nome)
        st.session_state.ultimo_sorteado = nome
        st.session_state.ultima_cor_roleta = cor_roleta
        st.session_state.celebrar = True
        st.rerun()
    if st.session_state.ultimo_sorteado:
        area_resultado.markdown(
            '<div class="winner-animation" role="status">'
            '<div class="winner-label">🎉 Parabéns!</div>'
            f'<div class="winner-name">{escape(st.session_state.ultimo_sorteado)}</div></div>',
            unsafe_allow_html=True,
        )
    if st.session_state.celebrar:
        st.balloons()
        st.session_state.celebrar = False
    if not st.session_state.nomes_restantes:
        st.success("Todos os participantes foram sorteados! Obrigado por participar.")

mostrar_patrocinadores(logos_enviadas)
