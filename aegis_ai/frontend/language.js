const translations = {

    en: {
        welcome: "Welcome Farmer",
        soilHealth: "Soil Health",
        cropDiagnosis: "Crop Diagnosis",
        weather: "Weather",
        community: "Community",
        uploadReport: "Upload Soil Report"
    },

    kn: {
        welcome: "ಸ್ವಾಗತ ರೈತ",
        soilHealth: "ಮಣ್ಣಿನ ಆರೋಗ್ಯ",
        cropDiagnosis: "ಬೆಳೆ ರೋಗ ಪತ್ತೆ",
        weather: "ಹವಾಮಾನ",
        community: "ಸಮುದಾಯ",
        uploadReport: "ಮಣ್ಣಿನ ವರದಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ"
    },

    hi: {
        welcome: "स्वागत किसान",
        soilHealth: "मृदा स्वास्थ्य",
        cropDiagnosis: "फसल निदान",
        weather: "मौसम",
        community: "समुदाय",
        uploadReport: "मृदा रिपोर्ट अपलोड करें"
    },

    te: {
        welcome: "స్వాగత రైతు",
        soilHealth: "నేల ఆరోగ్యం",
        cropDiagnosis: "పంట నిర్ధారణ",
        weather: "వాతావరణం",
        community: "కమ్యూనిటీ",
        uploadReport: "నేల నివేదికను అప్‌లోడ్ చేయండి"
    },

    ta: {
        welcome: "வரவேற்கிறோம் விவசாயி",
        soilHealth: "மண் ஆரோக்கியம்",
        cropDiagnosis: "பயிர் நோய் கண்டறிதல்",
        weather: "வானிலை",
        community: "சமூகம்",
        uploadReport: "மண் அறிக்கையை பதிவேற்றவும்"
    }
};

const selectedLanguage =
localStorage.getItem("language") || "en";

document.querySelectorAll("[data-lang]").forEach(element => {

    const key = element.getAttribute("data-lang");

    if (
        translations[selectedLanguage] &&
        translations[selectedLanguage][key]
    ) {
        element.innerText =
        translations[selectedLanguage][key];
    }

});