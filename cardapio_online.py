import streamlit as st
import requests

# ==============================================================================
# 1. CONFIGURAÇÃO SUPABASE (Use a mesma chave anon do painel)
# ==============================================================================
SUPABASE_URL = "https://fzxvjlgawvubvfwkkojf.supabase.co"
SUPABASE_KEY = "sb_publishable_KSZI3A9OjFJxQXnhCcRcLw_rxjlrfRv"

headers_supa = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json"
}

# ==============================================================================
# 2. DESIGN MOBILE-FIRST (Para abrir bonito no celular do cliente)
# ==============================================================================
st.set_page_config(page_title="Cardápio | Restaurante do Brasinha", page_icon="🔥", layout="centered")

st.markdown("""
    <style>
    .main { background-color: #121212; color: #FFFFFF; }
    .stButton>button {
        background-color: #FF4B1F !important;
        color: white !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        height: 48px;
        width: 100%;
    }
    .box-resumo {
        background-color: #1E1E1E;
        padding: 16px;
        border-radius: 10px;
        border-left: 4px solid #FFC107;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 3. CARREGAR ITENS ATIVOS DO SUPABASE
# ==============================================================================
@st.cache_data(ttl=30)
def buscar_cardapio():
    try:
        url = f"{SUPABASE_URL}/rest/v1/cardapio?disponivel_hoje=eq.true&order=id.asc"
        res = requests.get(url, headers=headers_supa, timeout=15)
        if res.status_code == 200:
            return res.json()
        else:
            st.error(f"Erro Supabase ({res.status_code}): {res.text}")
    except Exception as e:
        st.error(f"Erro de conexão: {e}")
    return []
    return []

itens = buscar_cardapio()

st.markdown("<h1 style='text-align: center; color: #FF4B1F;'>🔥 RESTAURANTE DO BRASINHA</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #CCCCCC;'>Marmitas Caseiras • Entrega Grátis para toda a cidade!</p>", unsafe_allow_html=True)
st.divider()

if not itens:
    st.error("⚠️ Cardápio indisponível no momento. Tente novamente em instantes.")
    st.stop()

# Separar itens por categoria
misturas = [i for i in itens if i.get('preco_p') is not None]
acompanhamentos = [i for i in itens if i.get('categoria') == 'acompanhamento']
bebidas = [i for i in itens if i.get('preco_unitario') is not None]

# ==============================================================================
# 4. MONTAGEM DO PEDIDO PELO CLIENTE
# ==============================================================================
st.subheader("1️⃣ Monte sua Marmita (Base: Arroz e Feijão)")

nomes_misturas = [m['nome'] for m in misturas]
mistura_escolhida = st.selectbox("Escolha a Mistura Principal:", nomes_misturas)

tamanho = st.radio(
    "Escolha o Tamanho:",
    ["P - R$ 16,00", "M - R$ 20,00", "G - R$ 22,00"],
    horizontal=True
)

nomes_acomp = [a['nome'] for a in acompanhamentos]
acomp_escolhidos = st.multiselect(
    "Escolha os Acompanhamentos inclusos:",
    nomes_acomp,
    default=nomes_acomp[:2] if len(nomes_acomp) >= 2 else nomes_acomp
)
qtd_marmitas = st.number_input("Quantidade desta marmita:", min_value=1, max_value=20, value=1)

if "carrinho_marmitas" not in st.session_state:
    st.session_state.carrinho_marmitas = []

preco_marmita_unit = 16.0 if tamanho.startswith("P") else (20.0 if tamanho.startswith("M") else 22.0)

if st.button("➕ Adicionar esta marmita ao pedido", use_container_width=True):
    acomp_item = ", ".join(acomp_escolhidos) if acomp_escolhidos else "Padrão da casa"
    tam_item = tamanho[0]
    subtotal_item = preco_marmita_unit * qtd_marmitas
    st.session_state.carrinho_marmitas.append({
        "texto": f"{qtd_marmitas}x {mistura_escolhida} ({tam_item}) [Acomp: {acomp_item}]",
        "valor": subtotal_item
    })
    st.success(f"✅ {qtd_marmitas}x {mistura_escolhida} ({tam_item}) adicionada! Escolha outro sabor acima ou continue abaixo.")

if st.session_state.carrinho_marmitas:
    st.markdown("#### 🍱 Marmitas adicionadas ao pedido:")
    for idx, m in enumerate(st.session_state.carrinho_marmitas):
        col_m, col_del = st.columns([5, 1])
        col_m.write(f"• **{m['texto']}** — R$ {m['valor']:.2f}")
        if col_del.button("🗑️", key=f"del_m_{idx}"):
            st.session_state.carrinho_marmitas.pop(idx)
            st.rerun()
            
st.divider()
st.subheader("2️⃣ Bebidas e Sucos (Opcional)")

bebidas_selecionadas = []
valor_bebidas = 0.0

for beb in bebidas:
    col_b1, col_b2 = st.columns([3, 1])
    col_b1.write(f"**{beb['nome']}** — R$ {beb['preco_unitario']:.2f}")
    qtd_b = col_b2.number_input("Qtd", min_value=0, max_value=20, value=0, key=f"beb_{beb['id']}", label_visibility="collapsed")
    if qtd_b > 0:
        bebidas_selecionadas.append(f"{qtd_b}x {beb['nome']}")
        valor_bebidas += qtd_b * float(beb['preco_unitario'])

# ==============================================================================
# 5. CÁLCULO DO TOTAL E DADOS DE ENTREGA
# ==============================================================================
if st.session_state.carrinho_marmitas:
    valor_marmitas_total = sum(m["valor"] for m in st.session_state.carrinho_marmitas)
    marmitas_str = " + ".join(m["texto"] for m in st.session_state.carrinho_marmitas)
else:
    valor_marmitas_total = preco_marmita_unit * qtd_marmitas
    acomp_str = ", ".join(acomp_escolhidos) if acomp_escolhidos else "Padrão da casa"
    tam_letra = tamanho[0]
    marmitas_str = f"{qtd_marmitas}x {mistura_escolhida} ({tam_letra}) [Acomp: {acomp_str}]"

valor_total = valor_marmitas_total + valor_bebidas

st.divider()
st.subheader("🚚 Entrega e Pagamento")

nome_cliente = st.text_input("Seu Nome:")
whatsapp_cliente = st.text_input("Seu WhatsApp (com DDD):", placeholder="Ex: 12991317999")
modalidade = st.radio("Como deseja receber?", ["Entrega Grátis", "Retirada no Balcão"], horizontal=True)

endereco = "Retirada no Balcão"
if modalidade == "Entrega Grátis":
    endereco = st.text_input("Endereço Completo + Ponto de Referência:")

pagamento = st.selectbox(
    "Forma de Pagamento:",
    ["Pix", "Dinheiro", "Cartão de Crédito (Maquininha)", "Cartão de Débito (Maquininha)"]
)

troco_str = ""
if pagamento == "Dinheiro":
    troco_para = st.text_input("Precisa de troco? Se sim, para qual valor?", placeholder="Ex: Troco para R$ 50,00 (ou deixe em branco)")
    troco_str = f" ({troco_para})" if troco_para.strip() else " (Sem troco)"

observacoes = st.text_input("Alguma observação? (Ex: sem cebola, caprichar na farofa)", max_chars=150)

# Exibir Resumo Visual
beb_str = " + ".join(bebidas_selecionadas) if bebidas_selecionadas else "Sem bebidas"
obs_str = f" | Obs: {observacoes}" if observacoes else ""

resumo_final = (
    f"Cliente: {nome_cliente} ({whatsapp_cliente}) | "
    f"Itens: {marmitas_str} + {beb_str} | "
    f"Modalidade: {modalidade} ({endereco}) | Pagamento: {pagamento}{troco_str}{obs_str}"
)

# Exibir Resumo Visual
acomp_str = ", ".join(acomp_escolhidos) if acomp_escolhidos else "Padrão da casa"
beb_str = " + ".join(bebidas_selecionadas) if bebidas_selecionadas else "Sem bebidas"
tam_letra = tamanho[0]

resumo_final = (
    f"Cliente: {nome_cliente} ({whatsapp_cliente}) | "
    f"Itens: {qtd_marmitas}x {mistura_escolhida} ({tam_letra}) [Acomp: {acomp_str}] + {beb_str} | "
    f"Modalidade: {modalidade} ({endereco}) | Pagamento: {pagamento} | "
    f"Obs: {observacoes or 'Nenhuma'} | Total: R$ {valor_total:.2f}"
)

st.markdown(f"""
    <div class='box-resumo'>
        <h4>🧾 Resumo do Pedido</h4>
        <p style='margin:2px 0;'><b>Marmita:</b> {qtd_marmitas}x {mistura_escolhida} (Tam. {tam_letra})</p>
        <p style='margin:2px 0;'><b>Acompanhamentos:</b> {acomp_str}</p>
        <p style='margin:2px 0;'><b>Bebidas:</b> {beb_str}</p>
        <h3 style='color:#FF4B1F; margin-top:10px;'>Total: R$ {valor_total:.2f}</h3>
    </div>
""", unsafe_allow_html=True)

# ==============================================================================
# 6. ENVIAR PEDIDO, EXIBIR PIX E NOTIFICAR NO WHATSAPP
# ==============================================================================
CHAVE_PIX_OFICIAL = "012991587902"
TITULAR_PIX = "Ewerton Lima de Moura"

def enviar_pix_whatsapp(telefone, nome, valor, resumo):
    token = st.secrets.get("WHATSAPP_TOKEN", "")
    phone_id = st.secrets.get("WHATSAPP_PHONE_ID", "")
    if not token or not phone_id or not telefone:
        return

    numero = "".join(filter(str.isdigit, str(telefone)))
    if len(numero) in (10, 11):
        numero = "55" + numero

    mensagem = (
        f"🔥 *Restaurante do Brasinha*\n\n"
        f"Olá, *{nome}*! Recebemos o seu pedido:\n"
        f"_{resumo}_\n\n"
        f"💠 *Dados para Pagamento Pix:*\n"
        f"• *Valor:* R$ {valor:.2f}\n"
        f"• *Chave Pix:* `{CHAVE_PIX_OFICIAL}`\n"
        f"• *Favorecido:* {NOME_TITULAR_AQUI}\n\n"
        f"📲 Por favor, envie o comprovante por aqui assim que concluir o pagamento!"
    )

    url = f"https://facebook.com{phone_id}/messages"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": mensagem}
    }
    try:
        requests.post(url, json=payload, headers=headers, timeout=10)
    except Exception:
        pass

if st.button("✅ Finalizar e Enviar Pedido"):
    if not nome_cliente or not whatsapp_cliente:
        st.warning("⚠️ Por favor, preencha seu Nome e WhatsApp para enviarmos o pedido.")
    elif modalidade == "Entrega Grátis" and not endereco:
        st.warning("⚠️ Por favor, informe o endereço completo para entrega.")
    else:
        payload_pedido = {
            "cliente_whatsapp": whatsapp_cliente,
            "resumo_pedido": resumo_final,
            "status_pedido": "Pendente",
            "valor_total": valor_total
        }
        res = requests.post(f"{SUPABASE_URL}/rest/v1/pedidos", json=payload_pedido, headers=headers_supa)
        
        if res.status_code in (200, 201):
            st.success("🎉 Pedido enviado com sucesso para a cozinha do Restaurante do Brasinha!")
            st.balloons()
            
            if pagamento == "Pix":
                st.divider()
                st.subheader("💠 Pague agora com Pix")
                st.write(f"Copie a chave Pix abaixo e transfira o valor de **R$ {valor_total:.2f}**:")
                st.code(CHAVE_PIX_OFICIAL, language="text")
                st.caption(f"👤 Favorecido: **{TITULAR_PIX}**")
                st.info("📲 Também enviamos esses dados para o seu WhatsApp! Envie o comprovante por lá para agilizar a entrega.")
                enviar_pix_whatsapp(whatsapp_cliente, nome_cliente, valor_total, resumo_final)
        else:
            st.error(f"❌ Erro ({res.status_code}): {res.text}")
