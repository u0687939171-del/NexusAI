import streamlit as st
import requests
import os
import datetime 
import random # Aggiunto per la funzione teletrasporto

# =======================================================
# 1. CONFIGURAZIONE CHIAVI API, URL e MAPPATURE
# =======================================================

# LEGGI LE CHIAVI DA SECRETS.TOML O VARIABILI D'AMBIENTE 
GNEWS_API_KEY = os.environ.get("GNEWS_API_KEY", "99a7fe7cbfa85f9403d1639011dc457b")
TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "f0f4286c0556d5918d9bd9883a779be0")
OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "8deda8ae2a258a19620e4629e2c76116")

# URL Base
GNEWS_URL = "https://gnews.io/api/v4/search"
TMDB_BASE_URL = "https://api.themoviedb.org/3"
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
QRCODE_URL = "https://api.qrserver.com/v1/create-qr-code/"

# Mappatura dei Paesi (usata per GNews)
COUNTRY_CODES = {
    "italia": "it", "italiana": "it", "stati uniti": "us", "usa": "us", "america": "us", 
    "spagna": "es", "spagnola": "es", "francia": "fr", "francese": "fr", "germania": "de", 
    "tedesca": "de", "regno unito": "gb", "uk": "gb"
}


# =======================================================
# 2. FUNZIONI API (LOGICA DELLE RICHIESTE)
# =======================================================

# --- FUNZIONALITÀ 1: NOTIZIE GLOBALI (GNEWS) ---
def get_global_news(query, country_code, max_articles=5):
    # ... (Il codice della funzione rimane invariato)
    if GNEWS_API_KEY == "LA_TUA_CHIAVE_GNEWS":
        return "⚠️ Per le notizie, devi configurare la chiave GNews API!"
        
    language_code = country_code.lower() 
    
    params = {"q": query, "lang": language_code, "country": country_code.upper(), "max": max_articles, "apikey": GNEWS_API_KEY}
    
    try:
        response = requests.get(GNEWS_URL, params=params)
        data = response.json()
        articles = data.get('articles', [])
        
        if not articles:
            return f"😔 Oh no! Non ho trovato notizie da **{country_code.upper()}** per: **{query if query else 'i titoli principali'}**"

        news_summary = []
        for a in articles:
            news_summary.append(f"• **{a['title']}** (Fonte: {a['source']['name']})\n  [Leggi l'articolo originale]({a['url']})")
            
        return f"📰 Certo! Ho trovato queste chicche da **{country_code.upper()}**:\n\n" + "\n".join(news_summary)
        
    except requests.exceptions.RequestException as e:
        return f"🤯 Ops! Errore di connessione o API per le notizie: {e}"

# --- FUNZIONALITÀ 2: FILM (TMDB) ---
def get_movie_info(movie_title):
    # ... (Il codice della funzione rimane invariato)
    if TMDB_API_KEY == "LA_TUA_CHIAVE_TMDB":
        return "⚠️ Per i film, devi configurare la chiave TMDB API!"
    
    try:
        search_params = {"api_key": TMDB_API_KEY, "query": movie_title, "language": "it-IT"}
        search_response = requests.get(f"{TMDB_BASE_URL}/search/movie", params=search_params).json()
        
        if not search_response.get('results'):
            return f"🎬 Mi dispiace, non ho trovato un film con il titolo: **{movie_title}**."

        first_result = search_response['results'][0]
        movie_id = first_result['id']
        
        details_url = f"{TMDB_BASE_URL}/movie/{movie_id}?api_key={TMDB_API_KEY}&language=it-IT&append_to_response=credits"
        details_response = requests.get(details_url).json()
        
        title = details_response.get('title', 'N/A')
        release_date = details_response.get('release_date', 'N/A')
        overview = details_response.get('overview', 'Trama non disponibile')
        
        cast = [c['name'] for c in details_response.get('credits', {}).get('cast', [])[:3]]
        cast_str = ", ".join(cast) if cast else "Non disponibile"
        
        output = f"✨ **{title}** ({release_date[:4]})\n"
        output += f"   - **Trama:** *{overview}*\n"
        output += f"   - **Cast principale:** {cast_str}"
        
        return output
    except Exception as e:
        return f"🤯 Ops! Errore nel recupero dati film: {e}"


# --- FUNZIONALITÀ 3: METEO (OPENWEATHERMAP) ---
def get_weather_info(city_name):
    # ... (Il codice della funzione rimane invariato)
    if OPENWEATHER_API_KEY == "LA_TUA_CHIAVE_OPENWEATHERMAP":
        return "⚠️ Per il meteo, devi configurare la chiave OpenWeatherMap API!"

    params = {"q": city_name, "appid": OPENWEATHER_API_KEY, "units": "metric", "lang": "it"}
    
    try:
        response = requests.get(OPENWEATHER_URL, params=params)
        data = response.json()
        
        temp = data['main']['temp']
        description = data['weather'][0]['description'].capitalize()
        
        output = f"☀️ Il tempo a **{data['name']}** è questo:\n"
        output += f"   - **Condizione:** {description}\n"
        output += f"   - **Temperatura:** {temp:.1f}°C"
        
        return output
    except Exception as e:
        if response.status_code == 404:
            return f"Città non trovata: **{city_name}**."
        return f"🤯 Ops! Errore nel recupero dati meteo: {e}"


# --- FUNZIONALITÀ 4: QRCODE (Utilità) ---
def generate_qr_code(text):
    """Genera un QR Code per il testo/URL specificato."""
    params = {"data": text, "size": "250x250", "margin": 5, "ecc": "M"}
    qr_image_url = requests.Request('GET', QRCODE_URL, params=params).prepare().url
    return qr_image_url

# --- FUNZIONALITÀ 5: GENERATORE DI STORIE (NUOVA) ---
def generate_story_prompt():
    """Genera un incipit casuale per una storia usando parole casuali."""
    try:
        # API per ottenere parole casuali (totalmente gratuita)
        url_persona = "https://random-word-api.herokuapp.com/word"
        
        # Tentativo 1: Ottenere un personaggio
        persona_data = requests.get(url_persona, params={"length": 6, "limit": 1}).json()
        persona = persona_data[0] if persona_data else "un vecchio pirata"
        
        # Tentativo 2: Ottenere un oggetto (più lungo)
        oggetto_data = requests.get(url_persona, params={"length": 8, "limit": 1}).json()
        oggetto = oggetto_data[0] if oggetto_data else "una penna magica"
        
        # Tentativo 3: Ottenere un'azione
        azione_data = requests.get(url_persona, params={"length": 7, "limit": 1}).json()
        azione = azione_data[0] if azione_data else "scoprire"

        
        prompt = (
            f"✍️ **INIZIA LA TUA AVVENTURA!**\n\n"
            f"Il tuo compito è scrivere una storia che inizi con questi elementi:\n\n"
            f"1. **Protagonista:** **{persona.capitalize()}**\n"
            f"2. **Oggetto chiave:** **{oggetto.capitalize()}**\n"
            f"3. **L'azione che devi fare:** **{azione.capitalize()}**\n\n"
            f"*Cosa succede quando {persona} usa {oggetto} per {azione} l'ignoto?*"
        )
        return prompt
        
    except Exception:
        return "✍️ **INIZIA LA TUA AVVENTURA!**\n\n*Prova ad inventare una storia su un **robot** che deve **salvare** un **gatto spaziale**!*"

# --- FUNZIONALITÀ 6: INDOVINELLO DEL GIORNO (NUOVA) ---
def get_trivia_question():
    """Restituisce un indovinello o una domanda a risposta rapida (da Numbers API)."""
    API_URL = "http://numbersapi.com/random/math" 
    try:
        response = requests.get(API_URL)
        trivia_text = response.text
        
        return f"🤔 **INDOVINELLO DEL GIORNO!**\n\n*Ecco la domanda:*\n\n{trivia_text}"
    except Exception as e:
        return f"🤯 Ops! Errore API Indovinello: Riprova."


# =======================================================
# 3. INTERFACCIA STREAMLIT E PARSING DEI COMANDI
# =======================================================

def main():
    st.set_page_config(page_title="DiGio Assistant", page_icon="🤖")
    st.title("🤖 DiGio: Il tuo Assistente Interattivo (Versione Kids Edition)")
    st.markdown("Ciao! Sono **DiGio**, potenziato con 6 funzionalità stabili e divertenti. Fammi vedere cosa posso fare!")
    
    # Lista Completa Comandi (per la tendina)
    with st.expander("✨ Clicca qui per vedere i miei 6 Super Poteri (Comandi)"):
        st.markdown("""
        **🤩 DIVERTIMENTO E CREATIVITÀ**
        - **storia**: (Random Word) Genera un incipit casuale per una storia da inventare.
        - **indovinello**: (Numbers API) Metti alla prova le tue capacità di calcolo!
        ---
        **🌍 INFORMAZIONI E UTILITY**
        - **notizie** *[Paese] [argomento]*: (GNews) Notizie globali. Es. `notizie Spagna calcio`
        - **meteo** *<città>*: (OpenWeatherMap) Condizioni meteo. Es. `meteo Roma`
        - **film** *<titolo>*: (TMDB) Dettagli film. Es. `film Interstellar`
        - **qrcode** *<testo>*: (QR Code API) Genera un QR code. Es. `qrcode www.digio.it`
        """)

    user_input = st.text_input("💬 Cosa vuoi chiedermi oggi?", key="user_query")

    if user_input:
        user_query = user_input.lower().strip()
        result = ""
        
        try:
            # --- Logica per Comandi che Restituiscono Immagini (st.image) ---
            if user_query.startswith("qrcode"):
                text_to_encode = user_query.split(" ", 1)[1].strip()
                st.info(f"🤖 DiGio: Genero il QR Code per '{text_to_encode}'...")
                qr_url = generate_qr_code(text_to_encode)
                
                st.markdown("---")
                st.markdown(f"**🤖 DiGio risponde:**")
                st.image(qr_url, caption=f"QR Code generato per: {text_to_encode}")
                st.markdown("---")
                return 
            
            # --- Logica per Comandi FUN/CREATIVITÀ (Nuovi) ---
            elif user_query == "storia":
                st.info("🤖 DiGio: Accendo la macchina della creatività... prepara la penna!")
                result = generate_story_prompt()
            
            elif user_query == "indovinello":
                st.info("🤖 DiGio: Metti in moto le sinapsi!")
                result = get_trivia_question()
            
            # --- Logica per Comandi UTILITY (Rimanenti) ---
            elif user_query.startswith("notizie"):
                parts = user_query.split(" ", 1)
                search_query = parts[1].strip()
                country_code = "it" 
                topic_query = search_query 
                
                words = search_query.split()
                for word in words:
                    if word in COUNTRY_CODES:
                        country_code = COUNTRY_CODES[word]
                        topic_query = search_query.replace(word, "").strip()
                        break
                        
                final_query = topic_query if topic_query else ""
                st.info(f"🤖 DiGio: Cerco notizie da **{country_code.upper()}** su: *{final_query if final_query else 'i titoli principali'}*...")
                result = get_global_news(final_query, country_code)
                
            elif user_query.startswith("film"):
                movie_title = user_query.split(" ", 1)[1].strip()
                st.info(f"🤖 DiGio: Cerco dettagli su '{movie_title}'...")
                result = get_movie_info(movie_title)
                
            elif user_query.startswith("meteo"):
                city_name = user_query.split(" ", 1)[1].strip()
                st.info(f"🤖 DiGio: Cerco il meteo per '{city_name}'...")
                result = get_weather_info(city_name)
                
            else:
                result = "🤔 Comando non trovato. Dai un'occhiata alla lista dei Super Poteri!"

            # Mostra il risultato standard (solo se non è stato gestito l'output immagine)
            if result:
                st.markdown("---")
                st.markdown(f"**🤖 DiGio risponde:**")
                st.markdown(result)
                st.markdown("---")
            
        except IndexError:
            st.warning("Ehi! Sembra che tu abbia dimenticato l'argomento. Riprova con un comando completo!")
        except Exception as e:
            st.error(f"Ehi, si è verificato un errore critico in DiGio: {e}")


if __name__ == "__main__":
    main()