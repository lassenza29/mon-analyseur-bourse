import streamlit as st
import yfinance as yf

# Configuration de la page
st.set_page_config(page_title="Analyseur Financier Pro", page_icon="📊", layout="wide")

# Titre principal
st.title("📊 Mon Analyseur Financier Automatique")
st.write("Entrez le symbole boursier d'une entreprise pour générer instantanément son tableau de bord financier personnalisé.")

# Barre de recherche globale
ticker_symbole = st.text_input("🔍 Entrez le symbole (ex: AAPL pour Apple, MSFT pour Microsoft, SAF.PA pour Safran) :", value="AAPL").upper().strip()

if ticker_symbole:
    with st.spinner(f"Récupération des données en direct pour {ticker_symbole}..."):
        try:
            # Connexion à Yahoo Finance
            action = yf.Ticker(ticker_symbole)
            info = action.info

            # Vérification si les données existent
            if 'shortName' not in info and 'longName' not in info:
                st.error("❌ Impossible de trouver cette entreprise. Vérifiez le symbole saisi.")
            else:
                # 1. Extraction des données fondamentales
                nom = info.get('longName', ticker_symbole)
                prix_actuel = info.get('currentPrice') or info.get('regularMarketPrice') or 0
                capitalisation = (info.get('marketCap') or 0) / 1_000_000
                
                dette_brute = (info.get('totalDebt') or 0) / 1_000_000
                tresorerie = (info.get('totalCash') or 0) / 1_000_000
                dette_nette = dette_brute - tresorerie
                ebitda = (info.get('ebitda') or 0) / 1_000_000
                
                ca = (info.get('totalRevenue') or 0) / 1_000_000
                marge_exploit = (info.get('operatingMargins') or 0) * 100
                marge_nette = (info.get('profitMargins') or 0) * 100
                roe = (info.get('returnOnEquity') or 0) * 100
                
                bna = info.get('trailingEps') or 0
                per = info.get('trailingPE') or 0
                actif_net_action = info.get('bookValue') or 0
                
                # Calculs internes
                ratio_dette_ebitda = dette_nette / ebitda if ebitda > 0 else 0
                prix_graham = (22.5 * bna * actif_net_action) ** 0.5 if (bna > 0 and actif_net_action > 0) else 0

                # --- AFFICHAGE DE L'INTERFACE VISUELLE ---
                st.markdown(f"## 🏢 {nom} ({ticker_symbole})")
                
                # Bloc d'en-tête (Prix et Capitalisation)
                col_head1, col_head2 = st.columns(2)
                with col_head1:
                    st.metric("Prix actuel de l'action", f"{prix_actuel:,.2f} $")
                with col_head2:
                    st.metric("Capitalisation Boursière", f"{capitalisation:,.0f} M$")
                
                st.divider()

                # Organisation en sections thématiques
                tab1, tab2, tab3 = st.tabs(["🛡️ Sécurité Financière", "📈 Rentabilité & Qualité", "💰 Valorisation & Prix"])

                with tab1:
                    st.markdown("### Analyse de la Dette et de la Solvabilité")
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Dette Brute", f"{dette_brute:,.0f} M$")
                    c2.metric("Trésorerie (Cash)", f"{tresorerie:,.0f} M$")
                    c3.metric("Dette Nette", f"{dette_nette:,.0f} M$")
                    
                    # Alerte visuelle pour le ratio de dette
                    if ratio_dette_ebitda < 3:
                        c4.metric("Ratio Dette / EBITDA", f"{ratio_dette_ebitda:.2f} x", "✓ Conforme (< 3x)")
                    else:
                        c4.metric("Ratio Dette / EBITDA", f"{ratio_dette_ebitda:.2f} x", "⚠ Trop élevé (> 3x)", delta_color="inverse")

                with tab2:
                    st.markdown("### Performance Opérationnelle")
                    r1, r2, r3, r4 = st.columns(4)
                    r1.metric("Chiffre d'affaires", f"{ca:,.0f} M$")
                    
                    # Marges et ROE
                    r2.metric("Marge d'exploitation", f"{marge_exploit:.2f} %", "✓ Supérieur à 8%" if marge_exploit > 8 else "⚠ Faible (< 8%)", delta_color="normal" if marge_exploit > 8 else "inverse")
                    r3.metric("Marge Nette", f"{marge_nette:.2f} %", "✓ Supérieur à 5%" if marge_nette > 5 else "⚠ Faible (< 5%)", delta_color="normal" if marge_nette > 5 else "inverse")
                    r4.metric("ROE (Rentabilité)", f"{roe:.2f} %", "✓ Excellent (> 10%)" if roe > 10 else "⚠ Faible (< 10%)", delta_color="normal" if roe > 10 else "inverse")

                with tab3:
                    st.markdown("### Multiples de Marché et Formule de Graham")
                    v1, v2, v3 = st.columns(3)
                    
                    # PER et Prix de Graham
                    v1.metric("PER Actuel", f"{per:.2f} x", "✓ Raisonnable (< 20x)" if (0 < per < 20) else "⚠ Cher (> 20x)", delta_color="normal" if per < 20 else "inverse")
                    v2.metric("Actif Net par Action", f"{actif_net_action:.2f} $")
                    v3.metric("Prix théorique (Graham)", f"{prix_graham:.2f} $")

                st.divider()

                # --- BLOC VERDICT AUTOMATIQUE ---
                st.markdown("### 📢 Verdict Automatique du Robot")
                
                # Conditions de qualité
                est_securise = ratio_dette_ebitda < 3
                est_rentable = marge_exploit > 8 and roe > 10
                
                if est_securise and est_rentable:
                    st.success("🟢 **ENTREPRISE DE PREMIER PLAN :** L'entreprise passe tous tes filtres de sécurité financière et de rentabilité avec brio.")
                    if prix_actuel < prix_graham:
                        st.balloons()
                        st.info("🔥 **EXCELLENT TIMING :** L'action est actuellement sous-évaluée selon les critères de Benjamin Graham. Le prix semble très attractif.")
                    else:
                        st.warning("⚠️ **ENTREPRISE TOP, MAIS CHÈRE :** La qualité est indiscutable, mais le marché la paie cher en ce moment. Attends éventuellement un repli ou accepte de payer une prime de qualité.")
                else:
                    st.error("🔴 **ATTENTION :** Cette entreprise échoue sur un ou plusieurs filtres importants (Dette trop lourde ou rentabilité insuffisante). Analyse prudemment avant d'investir.")

        except Exception as e:
            st.error(f"Erreur technique lors de la récupération des données : {e}")
