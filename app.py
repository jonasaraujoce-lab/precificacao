import streamlit as st

from pricing import calculate_course_price, parse_markups

st.set_page_config(page_title="Painel de Precificação 2026", page_icon="📘", layout="wide")

# =================== STATE ===================
ss = st.session_state
ss.setdefault("menu_open", True)           # sidebar expanded by default
ss.setdefault("page", "Simulador")         # current section
ss.setdefault("cad_open", False)           # Cadastros collapsed by default
ss.setdefault("dir_open", False)           # Diretrizes collapsed by default

# =================== STYLES ===================
st.markdown(
    """
    <style>
    section[data-testid="stSidebar"] {
        background: #1F3558;
        padding: 14px 10px;
        transition: all .25s ease-in-out;
    }
    .menu-title {
        color:#fff; font-weight:800; font-size:20px;
        margin: 4px 0 12px 8px; letter-spacing:.2px;
    }
    .stButton > button {
        width: 100%;
        border: 0;
        border-radius: 10px;
        background: #6E86A6;
        color: #fff;
        font-weight: 700;
        letter-spacing: .2px;
        padding: .55rem .9rem;
        margin: .25rem 0;
        box-shadow: inset 0 -2px 0 rgba(0,0,0,.12);
        transition: filter .15s ease;
    }
    .stButton > button:hover { filter: brightness(1.06); }
    .active > button {
        background: #5E779A !important;
        border-left: 5px solid #C65A14 !important;
        border-top-left-radius: 6px; border-bottom-left-radius: 6px;
    }
    .active-orange > button {
        background: #C65A14 !important;
        border-left: 5px solid #C65A14 !important;
    }
    .submenu { margin-left: 6%; width: 94%; }
    .submenu .stButton > button {
        background: #7D91AF;
        font-weight: 600;
        padding: .48rem .8rem;
        margin: .18rem 0;
    }
    .fade-in { animation: fadeIn .28s ease-in-out; }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-2px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .group-spacer { height: 6px; }
    </style>
    """, unsafe_allow_html=True
)

# =================== MENU HELPERS ===================
def menu_button(label: str, target: str, key: str, active_orange=False):
    active = (ss["page"] == target)
    wrapper_cls = "active-orange" if (active and active_orange) else ("active" if active else "")
    st.markdown(f'<div class="{wrapper_cls}">', unsafe_allow_html=True)
    if st.button(label, key=key, use_container_width=True):
        ss["page"] = target
    st.markdown("</div>", unsafe_allow_html=True)

def group_toggle(label: str, key: str, state_key: str):
    if st.button(label, key=key, use_container_width=True):
        ss[state_key] = not ss[state_key]

# =================== SIDEBAR ===================
with st.sidebar:
    st.markdown('<div class="menu-title">Painel de Precificação</div>', unsafe_allow_html=True)
    if st.button("☰ MENU", key="toggle_menu", use_container_width=True):
        ss["menu_open"] = not ss["menu_open"]

    if ss["menu_open"]:
        menu_button("SIMULADOR", "Simulador", key="m_sim", active_orange=True)
        st.markdown('<div class="group-spacer"></div>', unsafe_allow_html=True)

        group_toggle("CADASTROS", key="m_cad", state_key="cad_open")
        if ss["cad_open"]:
            st.markdown('<div class="submenu fade-in">', unsafe_allow_html=True)
            menu_button("Pesquisas de Mercado", "Cadastros: Pesquisas de Mercado", key="m_cad_pesq")
            menu_button("Profissionais", "Cadastros: Profissionais", key="m_cad_prof")
            menu_button("Dados dos Cursos", "Cadastros: Dados dos Cursos", key="m_cad_cursos")
            st.markdown('</div>', unsafe_allow_html=True)

        group_toggle("DIRETRIZES", key="m_dir", state_key="dir_open")
        if ss["dir_open"]:
            st.markdown('<div class="submenu fade-in">', unsafe_allow_html=True)
            menu_button("Markups", "Diretrizes: Markups", key="m_dir_mk")
            menu_button("Preço Interior", "Diretrizes: Preço Interior", key="m_dir_pi")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="group-spacer"></div>', unsafe_allow_html=True)
        menu_button("CHAMADOS", "Chamados", key="m_chamados")
        menu_button("TABELA FINAL", "Tabela Final", key="m_base")

# =================== MAIN ROUTER ===================
st.title(ss["page"])

def page_simulador():
    st.subheader("Formulário de Precificação (visual)")
    with st.form("form_simulador"):
        c1, c2, c3 = st.columns(3)
        c1.selectbox("Categoria", ["LIVRE", "TÉCNICO"])
        c2.text_input("Título do Curso")
        carga_horaria = c3.number_input(
            "Carga Horária (h)", min_value=1, max_value=10000, value=40, step=1
        )

        c4, c5, c6 = st.columns(3)
        alunos_previstos = c4.number_input(
            "Alunos previstos", min_value=1, max_value=200, value=20, step=1
        )
        custo_instrutor = c5.number_input(
            "Custo do Instrutor (R$/h)", min_value=0.0, value=80.0, step=1.0
        )
        encargos = c6.number_input(
            "Encargos (R$/h)", min_value=0.0, value=20.0, step=1.0
        )

        c7, c8, c9 = st.columns(3)
        material_consumo = c7.number_input(
            "Material de Consumo (R$/turma)", min_value=0.0, value=0.0, step=10.0
        )
        material_didatico = c8.number_input(
            "Material Didático (R$/aluno)", min_value=0.0, value=0.0, step=5.0
        )
        multiplicador_regional = c9.number_input(
            "Multiplicador Regional", min_value=0.1, max_value=10.0, value=1.0, step=0.01
        )

        c10, c11 = st.columns(2)
        c10.selectbox(
            "Nível do Instrutor",
            ["NÍVEL I", "NÍVEL II", "NÍVEL III", "CONSULTOR"],
        )
        markups_raw = c11.text_input(
            "Markups (%)", value="15, 5", help="Separe múltiplos markups por vírgula"
        )

        st.text_input("Segmento / Eixo / Tipologia (opcional)")

        submitted = st.form_submit_button("Calcular preço")

        if submitted:
            try:
                markups = parse_markups(markups_raw)
                preco_aluno, preco_turma = calculate_course_price(
                    alunos_previstos=alunos_previstos,
                    carga_horaria=carga_horaria,
                    custo_instrutor_por_hora=custo_instrutor,
                    encargos_por_hora=encargos,
                    material_didatico_por_aluno=material_didatico,
                    material_consumo_por_turma=material_consumo,
                    markups=markups,
                    multiplicador_regional=multiplicador_regional,
                )
            except ValueError as error:
                st.error(f"Não foi possível calcular: {error}")
            else:
                st.success("Preço calculado com sucesso!")
                r1, r2 = st.columns(2)
                r1.metric("Preço proposto por aluno (R$)", f"{preco_aluno:,.2f}")
                r2.metric("Preço proposto por turma (R$)", f"{preco_turma:,.2f}")

def page_cad_pesq():
    st.subheader("Cadastros • Pesquisas de Mercado")
    st.text_input("Curso")
    st.text_input("Instituição")
    st.text_input("Cidade/UF")
    st.number_input("Preço (R$)", min_value=0.0, step=10.0)
    st.date_input("Data")

def page_cad_prof():
    st.subheader("Cadastros • Profissionais")
    st.text_input("Nível do Profissional")
    st.number_input("Valor/Hora (R$)", min_value=0.0, step=1.0)
    st.number_input("Encargos (R$/h)", min_value=0.0, step=0.1)

def page_cad_cursos():
    st.subheader("Cadastros • Dados dos Cursos")
    st.text_input("Segmento")
    st.text_input("Tipologia")
    st.text_input("Eixo Tecnológico")

def page_dir_markups():
    st.subheader("Diretrizes • Markups")
    st.text_input("Rubrica")
    st.number_input("Percentual (%)", min_value=0.0, max_value=100.0, step=0.1)

def page_dir_preco_interior():
    st.subheader("Diretrizes • Preço Interior")
    st.number_input("Multiplicador Interior", min_value=0.1, max_value=10.0, value=1.0, step=0.01)

def page_chamados():
    st.subheader("Chamados")
    st.text_input("Título do chamado")
    st.text_area("Descrição")
    st.selectbox("Prioridade", ["Baixa","Média","Alta"])

def page_tabela_final():
    st.subheader("Tabela Final")
    st.info("Em breve: visualização e exportação da planilha consolidada.")

page = ss["page"]
if page == "Simulador":
    page_simulador()
elif page == "Cadastros: Pesquisas de Mercado":
    page_cad_pesq()
elif page == "Cadastros: Profissionais":
    page_cad_prof()
elif page == "Cadastros: Dados dos Cursos":
    page_cad_cursos()
elif page == "Diretrizes: Markups":
    page_dir_markups()
elif page == "Diretrizes: Preço Interior":
    page_dir_preco_interior()
elif page == "Chamados":
    page_chamados()
elif page == "Tabela Final":
    page_tabela_final()
