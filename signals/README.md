# 🤖 LLM Agent - Owners Manual

*MikroBot Trading Signal Analysis Module*

---

## 🎯 Mitä tämä moduuli tekee?

**LLM Agent** (`llm_agent.py`) on MikroBotin "aivot" - se käyttää **OpenAI GPT-4:ää** analysoimaan ja validoimaan PURE Signal Detectorin antamia kaupankäyntisignaaleja.

### 🧠 Yksinkertainen analogia:

Kuvittele, että sinulla on:
- **PURE Signal Detector** = "Hälytyslaite" joka huutaa "KAUPPA TULOSSA!"
- **LLM Agent** = "Kokeneessa trader" joka katsoo hälytyksen ja päättää: "Onko tämä todella hyvä kauppa?"
- **MT5 Executor** = "Robotti" joka tekee varsinaisen kaupan

LLM Agent siis **tarkistaa** jokaisen signaalin ja **laskee** sille:
- ✅ Onko signaali validi?
- 📊 Stop Loss -taso
- 🎯 Take Profit -taso
- ⚡ Luottamustaso (0-100%)
- 🔥 Riskipisteet

---

## 🔄 Miten tämä liittyy MikroBot-arkkitehtuuriin?

```
[PURE EA (MQL5)] → [Django Webhook] → [LLM Agent] → [MCP Decision] → [MT5 Executor]
      |                    |               |              |              |
   "Signaali!"         Vastaanottaa    Analysoi &     Viimeinen      Toteuttaa
                       HTTP POST       Validoi        Tarkistus       Kaupan
```

### 📍 Missä LLM Agent sijaitsee prosessissa:

1. **PURE Signal Detector** lähettää raa'an signaalin
2. **Django Webhook** vastaanottaa ja tallentaa sen
3. **🤖 LLM AGENT** = Analysoi signaalin laadun ja laskee SL/TP
4. **MCP Decision Engine** = Tekee lopullisen päätöksen
5. **MT5 Executor** = Toteuttaa kaupan

---

## 📋 Esimerkki toiminnasta

### 🔴 INPUT: Saapuva signaali PURE EA:lta

```json
{
  "symbol": "EURUSD",
  "direction": "BUY",
  "trigger_price": 1.12450,
  "h1_bos_level": 1.12200,
  "h1_bos_direction": "bullish",
  "m15_break_high": 1.12380,
  "m15_break_low": 1.12220,
  "pip_trigger": 0.4,
  "ea_name": "PURE Signal Detector"
}
```

### 🤖 LLM AGENT PROSESSI:

1. **Tarkistaa rate limit** (max 100 pyyntöä/min)
2. **Luo analyysipromptin** GPT-4:lle
3. **Kutsuu OpenAI API:a** 3 yrityksen kanssa
4. **Parsii JSON-vastauksen**
5. **Validoi SL/TP-tasot**

### 🟢 OUTPUT: LLM:n analyysi

```json
{
  "is_valid": true,
  "confidence": 0.87,
  "stop_loss": 1.12180,
  "take_profit": 1.12750,
  "risk_score": 28.5,
  "reasoning": "Strong H1 BOS with clean M15 retest. Good market structure with 1.8:1 R:R ratio."
}
```

### 📊 Mitä tapahtuu signaalille:

- **Status** → `approved` (tai `rejected`)
- **Stop Loss** → 1.12180 (4+ pipin minimietäisyys)
- **Take Profit** → 1.12750 (min 1.5:1 R:R-suhde)
- **Metadata** → Tallennetaan `raw_signal_data['llm_analysis']`

---

## 🔧 Tekninen toiminta

### 🏗️ Pääkomponentit:

#### 1. **LLMAnalysisResult** (dataclass)
```python
@dataclass
class LLMAnalysisResult:
    is_valid: bool           # Onko signaali hyväksytty?
    confidence: float        # Luottamus 0.0-1.0
    stop_loss: Decimal      # Laskettu SL-taso
    take_profit: Decimal    # Laskettu TP-taso
    risk_score: float       # Riski 0-100
    reasoning: str          # Selitys päätökselle
    error_message: str      # Virheviesti jos epäonnistuu
```

#### 2. **LLMSignalAnalyzer** (pääluokka)
- **Yhteys OpenAI:hin** (`gpt-4`)
- **Rate limiting** (100 req/min)
- **Retry-logiikka** (3 yritystä)
- **SL/TP-validointi**
- **JSON-parsing**

### 🎯 Kriittiset validoinnit:

#### **Stop Loss & Take Profit -säännöt:**

```python
# BUY-signaalille:
stop_loss < entry_price < take_profit

# SELL-signaalille:
take_profit < entry_price < stop_loss

# Minimietäisyydet:
min_distance = 4 pips
risk_reward_ratio >= 1.5:1
```

#### **Pip-laskenta:**
```python
def _get_pip_value(symbol):
    if 'JPY' in symbol:
        return 0.01      # Yen-parit
    else:
        return 0.0001    # Muut valuuttaparit
```

---

## 🛠️ Kuinka testaan LLM-agenttia?

### 🧪 1. Yksinkertainen Django Shell -testi

```bash
cd /path/to/mikrobot_django_dev
python manage.py shell
```

```python
from signals.llm_agent import LLMSignalAnalyzer, analyze_signal_with_llm
from signals.models import MQL5Signal

# Hae viimeisin signaali
signal = MQL5Signal.objects.last()

# Analysoi se
analyzer = LLMSignalAnalyzer()
result = analyzer.analyze_signal(signal)

print(f"Valid: {result.is_valid}")
print(f"Confidence: {result.confidence}")
print(f"SL: {result.stop_loss}")
print(f"TP: {result.take_profit}")
print(f"Reason: {result.reasoning}")
```

### 🌐 2. API-testi Postmanilla/cURL:illa

**Testaa yksittäistä signaalia:**
```bash
curl -X POST "http://localhost:8000/api/v1/signals/{signal_id}/analyze_with_llm/" \
  -H "Authorization: Token your-token-here" \
  -H "Content-Type: application/json"
```

**Massaanalyysi:**
```bash
curl -X POST "http://localhost:8000/api/v1/signals/bulk_analyze_llm/" \
  -H "Authorization: Token your-token-here" \
  -H "Content-Type: application/json" \
  -d '{
    "signal_ids": ["uuid1", "uuid2", "uuid3"]
  }'
```

### 🔄 3. Webhook-testi suoraan

**Lähetä testidata PURE EA:n sijasta:**
```bash
curl -X POST "http://localhost:8000/api/v1/pure-signal/?auto_llm=true" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "EURUSD",
    "direction": "BUY",
    "trigger_price": 1.12450,
    "h1_bos_level": 1.12200,
    "h1_bos_direction": "bullish",
    "m15_break_high": 1.12380,
    "m15_break_low": 1.12220,
    "pip_trigger": 0.4,
    "ea_name": "PURE Signal Detector Test"
  }'
```

---

## 🚫 Milloin tämä ei toimi?

### ❌ Yleisimmät virhetilanteet:

#### 1. **OpenAI API -ongelmat**
```python
# Rate limit ylitetty
"Rate limit exceeded" 

# API timeout
"LLM call failed after retries"

# Virheellinen API-avain
openai.AuthenticationError
```

#### 2. **JSON-parsing epäonnistuu**
```python
# LLM antaa väärän formaatin
"Response parsing error: Expecting value"

# Puuttuvat kentät
"Invalid 'is_valid' field"
```

#### 3. **SL/TP-validointi hylkää**
```python
# Liian pieni stop loss
"Invalid SL/TP levels"

# Huono risk-reward ratio
reward / risk < 1.5
```

#### 4. **Django-integraatio**
```python
# Signaalia ei löydy
"Signal not found"

# Väärä status
"Only pending signals can be analyzed"
```

### 🔧 Korjaustoimenpiteet:

1. **Tarkista OpenAI API-avain** `settings.py`:ssä
2. **Katso rate limit** - odota minuutti
3. **Tutki lokit** → `django.log` tai console
4. **Testaa yksinkertainen LLM-kutsu** Django shellissä

---

## 📊 Lokien tulkinta

### 🟢 Onnistunut analyysi:
```
INFO: Signal 12345678-1234-5678 analyzed: True (confidence: 0.87)
INFO: [HANSEI] LLM_ANALYSIS: {"signal_id": "...", "decision": "APPROVED"}
```

### 🔶 Hylätty signaali:
```
INFO: Signal 12345678-1234-5678 analyzed: False (confidence: 0.23)
INFO: Updated signal status to rejected: Poor risk-reward ratio
```

### 🔴 Virhetilanteet:
```
ERROR: LLM analysis failed for signal 12345678: Rate limit exceeded
WARNING: Rate limit hit, waiting 2.0s
ERROR: Failed to parse LLM response: Expecting value: line 1 column 1
ERROR: LLM call failed on attempt 3: Connection timeout
```

### 📈 LLM-tilastot API:sta:
```bash
curl "http://localhost:8000/api/v1/signals/llm_stats/"
```

Vastaus:
```json
{
  "total_signals": 150,
  "llm_analyzed": 89,
  "llm_approved": 34,
  "llm_rejected": 55,
  "llm_approval_rate": 38.2,
  "average_confidence": 0.675
}
```

---

## 🎛️ Konfiguraatio

### ⚙️ Settings.py -asetukset:

```python
# OpenAI API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your-key-here')

# LLM Configuration
LLM_CONFIG = {
    'model': 'gpt-4',                    # Tai 'gpt-4o', 'gpt-3.5-turbo'
    'max_retries': 3,                    # Montako yritystä epäonnistumisen jälkeen
    'timeout': 30,                       # Sekuntia per API-kutsu
    'rate_limit_per_minute': 100,        # Max kutsuja per minuutti
}
```

### 🔑 Ympäristömuuttujat (.env):

```bash
OPENAI_API_KEY=sk-your-openai-key-here
```

---

## 🔄 Miten simuloida LLM-vastaus ilman API-krediittejä?

### 🎭 Mock-testaus kehityksessä:

```python
# signals/test_llm_mock.py
from unittest.mock import patch, MagicMock
from signals.llm_agent import LLMSignalAnalyzer

def test_llm_without_api():
    # Mock OpenAI response
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '''
    {
        "is_valid": true,
        "confidence": 0.85,
        "stop_loss": 1.12180,
        "take_profit": 1.12750,
        "risk_score": 25.0,
        "reasoning": "Test signal analysis"
    }
    '''
    
    with patch('openai.OpenAI') as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        analyzer = LLMSignalAnalyzer()
        # Testaa analysoija mock-datalla
        # ...
```

### 🛠️ Development Override:

```python
# settings_local.py (kehityksessä)
class MockLLMAnalyzer:
    def analyze_signal(self, signal):
        return LLMAnalysisResult(
            is_valid=True,
            confidence=0.80,
            stop_loss=signal.entry_price - Decimal('0.00030'),
            take_profit=signal.entry_price + Decimal('0.00050'),
            reasoning="Mock analysis for development"
        )

# Korvaa todellinen analyzeri kehityksessä
if DEBUG:
    LLMSignalAnalyzer = MockLLMAnalyzer
```

---

## 🧩 Miten tämä integroituu muihin moduuleihin?

### 🔗 Riippuvuudet:

```python
# TARVITSEE:
from .models import MQL5Signal          # Signal-data
from django.conf import settings        # Konfiguraatio
import openai                           # LLM API

# KÄYTTÄVÄT TÄTÄ:
from .llm_agent import analyze_signal_with_llm    # webhooks.py
from .llm_agent import LLMSignalAnalyzer          # views.py
```

### 📡 API-endpointit jotka käyttävät LLM Agentia:

1. **Yksittäinen analyysi:**
   - `POST /api/v1/signals/{id}/analyze_with_llm/`

2. **Massaanalyysi:**
   - `POST /api/v1/signals/bulk_analyze_llm/`

3. **Automaattinen webhook:**
   - `POST /api/v1/pure-signal/?auto_llm=true`

4. **Tilastot:**
   - `GET /api/v1/signals/llm_stats/`

### 🔄 Datan virtaus:

```
Signal Model → LLM Agent → Analysis Result → Signal Update → MCP Pipeline → MT5 Execution
```

---

## 🚀 Miten kehitän tätä edelleen?

### 🎯 Mahdolliset parannukset:

#### 1. **Prompt Engineering**
```python
# Parenna promptia signals/llm_agent.py:158
def _create_analysis_prompt(self, signal_data):
    # Lisää markkinaolosuhteet
    # Lisää tekninen analyysi
    # Lisää aikaperusteinen filtterointi
```

#### 2. **Caching & Performance**
```python
# Tallenna samankaltaisten signaalien tulokset
@cache.memoize(timeout=300)
def analyze_similar_signals(symbol, direction, price_range):
    # ...
```

#### 3. **Multi-model Support**
```python
# Käytä useita malleja rinnakkain
class EnsembleLLMAnalyzer:
    def __init__(self):
        self.models = ['gpt-4', 'claude-3', 'gemini-pro']
    
    def analyze_with_consensus(self, signal):
        # Yhdistä usean mallin tulokset
```

#### 4. **Real-time Market Data**
```python
# Integroi live market data
def _get_current_market_conditions(self, symbol):
    # ATR, ADX, volatility, news events
    # Paranna analyysin tarkkuutta
```

### 🔬 A/B Testing Framework:

```python
# Vertaile eri prompteja/malleja
class LLMExperiment:
    def compare_prompts(self, signal, prompt_a, prompt_b):
        # Mittaa suorituskykyä
        # Kerää feedback
        # Optimoi automaattisesti
```

---

## 🏆 Miksi tämä rakenne on älykäs?

### ✅ **Vahvuudet:**

1. **🧠 Älykäs päätöksenteko** - GPT-4 ymmärtää markkinoiden monimutkaisuutta
2. **🔄 Modulaarinen** - Voi vaihtaa mallia tai logiikkaa helposti  
3. **📊 Mitattava** - Kaikki päätökset tallennetaan ja voidaan analysoida
4. **⚡ Nopea** - Rate limiting ja caching optimoi suorituskykyä
5. **🛡️ Turvallinen** - Validointi ja retry-logiikka estää virheet
6. **📈 Skaalautuva** - Helppo lisätä uusia ominaisuuksia

### 🎯 **Business Logic:**

```
Human Trader Experience + AI Speed + Consistent Execution = Profitable Trading
```

**LLM Agent** tuo **inhimillisen intuition** automatisoidulle kaupankäynnille - se "näkee" samoja kuvioita kuin kokenut trader, mutta tekee päätökset millisekunnissa ja 24/7.

### 🔮 **Tulevaisuuden visio:**

- **Koneoppiminen** omista tuloksista
- **Real-time** markkinadatan integrointi  
- **Multi-asset** tuki (kryptot, osakkeet, hyödykkeet)
- **Sentiment analysis** uutisista ja sosiaalisesta mediasta

---

## 📞 Yhteenveto & Next Steps

### 🎓 **Mitä nyt osaat:**

✅ Ymmärrät LLM Agentin roolin MikroBotissa  
✅ Tiedät miten testata ja debugata sitä  
✅ Osaat tulkita lokeja ja virheitä  
✅ Voit kehittää sitä edelleen  

### 🚀 **Seuraavat askeleet:**

1. **Testaa** LLM Agent omilla signaaleillasi
2. **Monitoroi** sen suorituskykyä production-ympäristössä  
3. **Optimoi** prompt engineeringillä parempia tuloksia varten
4. **Analysoi** LLM-tilastoja säännöllisesti
5. **Kehitä** uusia ominaisuuksia tarpeen mukaan

---

*Olet nyt MikroBot LLM Agentin Superuser! 💪*

**Muista:** Tämä moduuli on **kriittinen** - se päättää mitkä signaalit hyväksytään kaupankäyntiin. Testaa aina perusteellisesti ennen production-käyttöä.

---

### 📋 Quick Reference - Tärkeimmät komennot:

```bash
# Testaa yksittäinen signaali
python manage.py shell -c "from signals.llm_agent import analyze_signal_with_llm; print(analyze_signal_with_llm('signal-id-here'))"

# Katso LLM-tilastoja  
curl "http://localhost:8000/api/v1/signals/llm_stats/"

# Lähetä testisignaali automaattisella LLM-analyysillä
curl -X POST "http://localhost:8000/api/v1/pure-signal/?auto_llm=true" -H "Content-Type: application/json" -d '{"symbol":"EURUSD","direction":"BUY","trigger_price":1.1245}'
```

**Onnea kaupankäyntiin! 🎯📈**