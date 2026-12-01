from typing import List
from app.models import BenchmarkItem

PRESET_TEST_CASES: List[BenchmarkItem] = [
    # --- BILLING CATEGORY ---
    BenchmarkItem(
        id="en-bill-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="I was charged twice for my subscription.",
        expected_category="Billing",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hi-bill-1",
        language="Hindi",
        language_code="hi",
        flag="🇮🇳",
        input_text="मेरे सब्सक्रिप्शन के लिए मुझसे दो बार पैसे लिए गए।",
        expected_category="Billing",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="kn-bill-1",
        language="Kannada",
        language_code="kn",
        flag="🇮🇳",
        input_text="ನನ್ನ ಸಬ್ಸ್ಕ್ರಿಪ್ಶನ್ಗೆ ಎರಡು ಬಾರಿ ಹಣವನ್ನು ಕಡಿತಗೊಳಿಸಲಾಗಿದೆ.",
        expected_category="Billing",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="ta-bill-1",
        language="Tamil",
        language_code="ta",
        flag="🇮🇳",
        input_text="என் சந்தாவிற்கு இரண்டு முறை கட்டணம் வசூலிக்கப்பட்டது.",
        expected_category="Billing",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="te-bill-1",
        language="Telugu",
        language_code="te",
        flag="🇮🇳",
        input_text="నా సబ్‌స్క్రిప్షన్ కోసం నన్ను రెండుసార్లు ఛార్జ్ చేశారు.",
        expected_category="Billing",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-bill-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Mere subscription ka payment two times deduct ho gaya.",
        expected_category="Billing",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="kanglish-bill-1",
        language="Kanglish (Code-Mixed)",
        language_code="kn-en",
        flag="🔀",
        input_text="Nanna subscription ge two times amount deduct aagide.",
        expected_category="Billing",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="tanglish-bill-1",
        language="Tanglish (Code-Mixed)",
        language_code="ta-en",
        flag="🔀",
        input_text="Ennudaiya subscription billing-la double charge pannitaanga.",
        expected_category="Billing",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="teluglish-bill-1",
        language="Teluglish (Code-Mixed)",
        language_code="te-en",
        flag="🔀",
        input_text="Naa subscription ki double charge deduct aindi bro.",
        expected_category="Billing",
        is_code_mixed=True
    ),

    # --- TECHNICAL SUPPORT CATEGORY ---
    BenchmarkItem(
        id="en-tech-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="The app crashes every time I try to upload a image file.",
        expected_category="Technical Support",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hi-tech-1",
        language="Hindi",
        language_code="hi",
        flag="🇮🇳",
        input_text="जब भी मैं फोटो अपलोड करता हूँ तो ऐप क्रैश हो जाता है।",
        expected_category="Technical Support",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="kn-tech-1",
        language="Kannada",
        language_code="kn",
        flag="🇮🇳",
        input_text="ನಾನು ಚಿತ್ರವನ್ನು ಅಪ್ಲೋಡ್ ಮಾಡಲು ಪ್ರಯತ್ನಿಸಿದಾಗ ಅಪ್ಲಿಕೇಶನ್ ಕ್ರ್ಯಾಶ್ ಆಗುತ್ತದೆ.",
        expected_category="Technical Support",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="ta-tech-1",
        language="Tamil",
        language_code="ta",
        flag="🇮🇳",
        input_text="நான் படத்தைப் பதிவேற்ற முயலும் போதெல்லாம் செயலி செயலிழக்கிறது.",
        expected_category="Technical Support",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="te-tech-1",
        language="Telugu",
        language_code="te",
        flag="🇮🇳",
        input_text="నేను ఫోటో అప్‌లోడ్ చేయడానికి ప్రయత్నించిన ప్రతిసారీ యాప్ క్రాష్ అవుతుంది.",
        expected_category="Technical Support",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-tech-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Photo upload karte hi app crash ho jata hai, freeze hota hai.",
        expected_category="Technical Support",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="kanglish-tech-1",
        language="Kanglish (Code-Mixed)",
        language_code="kn-en",
        flag="🔀",
        input_text="File upload maduvaga app complete crash aagta ide.",
        expected_category="Technical Support",
        is_code_mixed=True
    ),

    # --- ACCOUNT CATEGORY ---
    BenchmarkItem(
        id="en-acc-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="I forgot my password and cannot reset my email address.",
        expected_category="Account",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hi-acc-1",
        language="Hindi",
        language_code="hi",
        flag="🇮🇳",
        input_text="मैं अपना पासवर्ड भूल गया हूँ और ईमेल रीसेट नहीं कर पा रहा हूँ।",
        expected_category="Account",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="kn-acc-1",
        language="Kannada",
        language_code="kn",
        flag="🇮🇳",
        input_text="ನನ್ನ ಪಾಸ್‌ವರ್ಡ್ ಮರೆತಿದ್ದೇನೆ ಮತ್ತು ನನ್ನ ಇಮೇಲ್ ಮರುಹೊಂದಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ.",
        expected_category="Account",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="ta-acc-1",
        language="Tamil",
        language_code="ta",
        flag="🇮🇳",
        input_text="நான் எனது கடவுச்சொல்லை மறந்துவிட்டேன், ரீசெட் செய்ய முடியவில்லை.",
        expected_category="Account",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="te-acc-1",
        language="Telugu",
        language_code="te",
        flag="🇮🇳",
        input_text="నేను నా పాస్‌వర్డ్ మరిచిపోయాను, రీసెట్ చేయడం కుదరడం లేదు.",
        expected_category="Account",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-acc-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Mera password bhool gaya hu, account login nahi ho raha hai OTP issue.",
        expected_category="Account",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="kanglish-acc-1",
        language="Kanglish (Code-Mixed)",
        language_code="kn-en",
        flag="🔀",
        input_text="Password maratu hogide, profile update madoke aagtilla.",
        expected_category="Account",
        is_code_mixed=True
    ),

    # --- SHIPPING CATEGORY ---
    BenchmarkItem(
        id="en-ship-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="Where is my order package? Tracking says delayed.",
        expected_category="Shipping",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hi-ship-1",
        language="Hindi",
        language_code="hi",
        flag="🇮🇳",
        input_text="मेरा ऑर्डर पार्सल कहाँ है? ट्रैकिंग में देरी दिख रही है।",
        expected_category="Shipping",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="kn-ship-1",
        language="Kannada",
        language_code="kn",
        flag="🇮🇳",
        input_text="ನನ್ನ ಆರ್ಡರ್ ಡೆಲಿವರಿ ಎಲ್ಲಿದೆ? ಟ್ರ್ಯಾಕಿಂಗ್ ನಲ್ಲಿ ವಿಳಂಬ ತೋರಿಸುತ್ತಿದೆ.",
        expected_category="Shipping",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="ta-ship-1",
        language="Tamil",
        language_code="ta",
        flag="🇮🇳",
        input_text="எனது ஆர்டர் பார்சல் எங்கே? டிராக்கிங்கில் தாமதம் காட்டுகிறது.",
        expected_category="Shipping",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="te-ship-1",
        language="Telugu",
        language_code="te",
        flag="🇮🇳",
        input_text="నా ఆర్డర్ పార్శిల్ ఎక్కడ ఉంది? ట్రాకింగ్‌లో ఆలస్యం చూపుతోంది.",
        expected_category="Shipping",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-ship-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Mera order abhi tak deliver nahi hua, live tracking status dikhao.",
        expected_category="Shipping",
        is_code_mixed=True
    ),

    # --- CANCELLATION CATEGORY ---
    BenchmarkItem(
        id="en-canc-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="I want to cancel my membership immediately.",
        expected_category="Cancellation",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hi-canc-1",
        language="Hindi",
        language_code="hi",
        flag="🇮🇳",
        input_text="मैं तुरंत अपनी सदस्यता रद्द करना चाहता हूँ।",
        expected_category="Cancellation",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="kn-canc-1",
        language="Kannada",
        language_code="kn",
        flag="🇮🇳",
        input_text="ನಾನು ತಕ್ಷಣ ನನ್ನ ಸದಸ್ಯತ್ವವನ್ನು ರದ್ದುಗೊಳಿಸಲು ಬಯಸುತ್ತೇನೆ.",
        expected_category="Cancellation",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="ta-canc-1",
        language="Tamil",
        language_code="ta",
        flag="🇮🇳",
        input_text="நான் எனது உறுப்பினர் சேவையை உடனே ரத்து செய்ய விரும்புகிறேன்.",
        expected_category="Cancellation",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="te-canc-1",
        language="Telugu",
        language_code="te",
        flag="🇮🇳",
        input_text="నేను వెంటనే నా సభ్యత్వాన్ని రద్దు చేసుకోవాలనుకుంటున్నాను.",
        expected_category="Cancellation",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-canc-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Mera auto-renewal subscription cancel kar do please.",
        expected_category="Cancellation",
        is_code_mixed=True
    ),

    # --- AMBIGUOUS / OTHER (For Testing Clarification Route) ---
    BenchmarkItem(
        id="en-oth-1",
        language="English",
        language_code="en",
        flag="🇬🇧",
        input_text="Hello, I have a question regarding yesterday.",
        expected_category="Other",
        is_code_mixed=False
    ),
    BenchmarkItem(
        id="hinglish-oth-1",
        language="Hinglish (Code-Mixed)",
        language_code="hi-en",
        flag="🔀",
        input_text="Sir ek help chahiye thi thoda urgent tha.",
        expected_category="Other",
        is_code_mixed=True
    ),
    BenchmarkItem(
        id="kanglish-oth-1",
        language="Kanglish (Code-Mixed)",
        language_code="kn-en",
        flag="🔀",
        input_text="Namaskara sir, ondu doubt ittu call madi.",
        expected_category="Other",
        is_code_mixed=True
    )
]
