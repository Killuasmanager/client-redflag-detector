"""
🚩 Client Red Flag Detector
AI-powered tool untuk mendeteksi red flags dari calon klien/project
Membantu freelancer & agency menghindari klien bermasalah

Author: [Your Name]
"""

import streamlit as st
import json
import re
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
import os

# ============================================
# CONFIGURATION
# ============================================

class Config:
    """Application configuration"""
    APP_TITLE = "🚩 Client Red Flag Detector"
    APP_SUBTITLE = "AI-powered tool untuk mendeteksi red flags dari calon klien"
    VERSION = "1.0.0"
    
    # API Configuration
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    DEFAULT_MODEL = "llama-3.3-70b-versatile"
    
    # Risk thresholds
    LOW_RISK_THRESHOLD = 30
    MEDIUM_RISK_THRESHOLD = 60
    HIGH_RISK_THRESHOLD = 80

# ============================================
# ENUMS & DATA CLASSES
# ============================================

class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RedFlagCategory(Enum):
    """Categories of red flags"""
    PAYMENT = "💰 Payment Risk"
    SCOPE = "📋 Scope Creep"
    TIMELINE = "⏰ Unrealistic Timeline"
    REVISION = "🎨 Revision Hell"
    COMMUNICATION = "💬 Communication Issues"
    RESPECT = "🙄 Disrespect"
    CONTRACT = "⚖️ Contract Issues"
    COMMITMENT = "👻 Low Commitment"

@dataclass
class RedFlag:
    """Represents a single red flag detected"""
    category: RedFlagCategory
    severity: RiskLevel
    description: str
    quote: str
    suggestion: str
    
    def to_dict(self) -> Dict:
        return {
            "category": self.category.value,
            "severity": self.severity.value,
            "description": self.description,
            "quote": self.quote,
            "suggestion": self.suggestion
        }

@dataclass
class GreenFlag:
    """Represents a positive indicator"""
    description: str
    quote: str
    
    def to_dict(self) -> Dict:
        return {
            "description": self.description,
            "quote": self.quote
        }

@dataclass
class AnalysisResult:
    """Complete analysis result"""
    risk_score: int
    risk_level: RiskLevel
    red_flags: List[RedFlag] = field(default_factory=list)
    green_flags: List[GreenFlag] = field(default_factory=list)
    summary: str = ""
    recommendations: List[str] = field(default_factory=list)
    checklist: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "risk_score": self.risk_score,
            "risk_level": self.risk_level.value,
            "red_flags": [rf.to_dict() for rf in self.red_flags],
            "green_flags": [gf.to_dict() for gf in self.green_flags],
            "summary": self.summary,
            "recommendations": self.recommendations,
            "checklist": self.checklist
        }

# ============================================
# RED FLAG ANALYZER CLASS (OOP)
# ============================================

class RedFlagAnalyzer:
    """
    Main analyzer class that uses AI to detect red flags in client communication.
    Implements OOP principles with encapsulation and clear responsibilities.
    """
    
    def __init__(self, api_key: str):
        """Initialize analyzer with API key"""
        self.api_key = api_key
        self.model = Config.DEFAULT_MODEL
        self._analysis_history: List[AnalysisResult] = []
    
    @property
    def analysis_count(self) -> int:
        """Get total number of analyses performed"""
        return len(self._analysis_history)
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for AI analysis"""
        return """Kamu adalah AI expert yang menganalisis percakapan antara freelancer/agency dengan calon klien.

Tugasmu adalah mendeteksi RED FLAGS (tanda-tanda klien bermasalah) dan GREEN FLAGS (tanda positif).

KATEGORI RED FLAGS:
1. 💰 Payment Risk - masalah pembayaran (no DP, bayar belakangan, budget tidak jelas)
2. 📋 Scope Creep - permintaan tidak jelas atau terus bertambah
3. ⏰ Unrealistic Timeline - deadline tidak masuk akal
4. 🎨 Revision Hell - revisi unlimited atau ekspektasi tidak realistis
5. 💬 Communication Issues - susah dihubungi, respon lambat, tidak jelas
6. 🙄 Disrespect - meremehkan pekerjaan, tidak menghargai expertise
7. ⚖️ Contract Issues - menolak kontrak, tidak mau komitmen tertulis
8. 👻 Low Commitment - belum pasti, masih tanya-tanya saja

SEVERITY LEVELS:
- low: Perlu perhatian tapi bukan masalah besar
- medium: Perlu negosiasi atau klarifikasi
- high: Potensi masalah serius, hati-hati
- critical: Sangat berbahaya, pertimbangkan untuk menolak

Analisis percakapan dan berikan output dalam format JSON VALID berikut:
{
    "risk_score": <0-100>,
    "red_flags": [
        {
            "category": "<kategori>",
            "severity": "<low/medium/high/critical>",
            "description": "<penjelasan singkat>",
            "quote": "<kutipan dari chat yang jadi bukti>",
            "suggestion": "<saran untuk menghadapi>"
        }
    ],
    "green_flags": [
        {
            "description": "<hal positif>",
            "quote": "<bukti dari chat>"
        }
    ],
    "summary": "<ringkasan analisis dalam 2-3 kalimat>",
    "recommendations": ["<saran 1>", "<saran 2>", ...],
    "checklist": ["<hal yang harus dipastikan sebelum deal>", ...]
}

PENTING:
- Analisis dengan bahasa Indonesia
- Berikan skor realistis berdasarkan severity dan jumlah red flags
- Jika tidak ada red flags, risk_score bisa rendah (0-20)
- Selalu berikan minimal 1 rekomendasi dan checklist item
- Output HANYA JSON valid, tanpa text lain"""

    def _call_api(self, messages: List[Dict]) -> Optional[str]:
        """Make API call to Groq"""
        import requests
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                Config.GROQ_API_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            st.error(f"API Error: {str(e)}")
            return None

    def _parse_response(self, response: str) -> Optional[Dict]:
        """Parse JSON response from AI"""
        try:
            # Clean response - remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```"):
                cleaned = re.sub(r'^```(?:json)?\n?', '', cleaned)
                cleaned = re.sub(r'\n?```$', '', cleaned)
            
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            st.error(f"Failed to parse AI response: {str(e)}")
            return None

    def _determine_risk_level(self, score: int) -> RiskLevel:
        """Determine risk level based on score"""
        if score < Config.LOW_RISK_THRESHOLD:
            return RiskLevel.LOW
        elif score < Config.MEDIUM_RISK_THRESHOLD:
            return RiskLevel.MEDIUM
        elif score < Config.HIGH_RISK_THRESHOLD:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL

    def _map_category(self, category_str: str) -> RedFlagCategory:
        """Map string category to enum"""
        category_map = {
            "payment": RedFlagCategory.PAYMENT,
            "payment risk": RedFlagCategory.PAYMENT,
            "💰 payment risk": RedFlagCategory.PAYMENT,
            "scope": RedFlagCategory.SCOPE,
            "scope creep": RedFlagCategory.SCOPE,
            "📋 scope creep": RedFlagCategory.SCOPE,
            "timeline": RedFlagCategory.TIMELINE,
            "unrealistic timeline": RedFlagCategory.TIMELINE,
            "⏰ unrealistic timeline": RedFlagCategory.TIMELINE,
            "revision": RedFlagCategory.REVISION,
            "revision hell": RedFlagCategory.REVISION,
            "🎨 revision hell": RedFlagCategory.REVISION,
            "communication": RedFlagCategory.COMMUNICATION,
            "communication issues": RedFlagCategory.COMMUNICATION,
            "💬 communication issues": RedFlagCategory.COMMUNICATION,
            "respect": RedFlagCategory.RESPECT,
            "disrespect": RedFlagCategory.RESPECT,
            "🙄 disrespect": RedFlagCategory.RESPECT,
            "contract": RedFlagCategory.CONTRACT,
            "contract issues": RedFlagCategory.CONTRACT,
            "⚖️ contract issues": RedFlagCategory.CONTRACT,
            "commitment": RedFlagCategory.COMMITMENT,
            "low commitment": RedFlagCategory.COMMITMENT,
            "👻 low commitment": RedFlagCategory.COMMITMENT,
        }
        return category_map.get(category_str.lower(), RedFlagCategory.COMMUNICATION)

    def _map_severity(self, severity_str: str) -> RiskLevel:
        """Map string severity to enum"""
        severity_map = {
            "low": RiskLevel.LOW,
            "medium": RiskLevel.MEDIUM,
            "high": RiskLevel.HIGH,
            "critical": RiskLevel.CRITICAL
        }
        return severity_map.get(severity_str.lower(), RiskLevel.MEDIUM)

    def analyze(self, conversation: str) -> Optional[AnalysisResult]:
        """
        Main analysis method - analyzes conversation and returns structured result
        
        Args:
            conversation: The chat/email text to analyze
            
        Returns:
            AnalysisResult object or None if analysis fails
        """
        if not conversation.strip():
            st.warning("Percakapan kosong!")
            return None
        
        # Build messages for API
        messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": f"Analisis percakapan berikut:\n\n{conversation}"}
        ]
        
        # Call API
        response = self._call_api(messages)
        if not response:
            return None
        
        # Parse response
        data = self._parse_response(response)
        if not data:
            return None
        
        # Build result object
        risk_score = data.get("risk_score", 50)
        risk_level = self._determine_risk_level(risk_score)
        
        # Parse red flags
        red_flags = []
        for rf_data in data.get("red_flags", []):
            red_flag = RedFlag(
                category=self._map_category(rf_data.get("category", "")),
                severity=self._map_severity(rf_data.get("severity", "medium")),
                description=rf_data.get("description", ""),
                quote=rf_data.get("quote", ""),
                suggestion=rf_data.get("suggestion", "")
            )
            red_flags.append(red_flag)
        
        # Parse green flags
        green_flags = []
        for gf_data in data.get("green_flags", []):
            green_flag = GreenFlag(
                description=gf_data.get("description", ""),
                quote=gf_data.get("quote", "")
            )
            green_flags.append(green_flag)
        
        # Create result
        result = AnalysisResult(
            risk_score=risk_score,
            risk_level=risk_level,
            red_flags=red_flags,
            green_flags=green_flags,
            summary=data.get("summary", ""),
            recommendations=data.get("recommendations", []),
            checklist=data.get("checklist", [])
        )
        
        # Store in history
        self._analysis_history.append(result)
        
        return result

# ============================================
# UI COMPONENTS
# ============================================

class UIComponents:
    """Static class for UI rendering components"""
    
    @staticmethod
    def render_risk_meter(score: int, level: RiskLevel):
        """Render visual risk score meter"""
        # Determine color based on level
        colors = {
            RiskLevel.LOW: "#22c55e",      # Green
            RiskLevel.MEDIUM: "#eab308",   # Yellow
            RiskLevel.HIGH: "#f97316",     # Orange
            RiskLevel.CRITICAL: "#ef4444"  # Red
        }
        color = colors.get(level, "#6b7280")
        
        # Level labels
        level_labels = {
            RiskLevel.LOW: "LOW RISK ✅",
            RiskLevel.MEDIUM: "MEDIUM RISK ⚠️",
            RiskLevel.HIGH: "HIGH RISK 🔶",
            RiskLevel.CRITICAL: "CRITICAL RISK 🚨"
        }
        level_label = level_labels.get(level, "UNKNOWN")
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 16px;
            padding: 24px;
            text-align: center;
            border: 1px solid {color}40;
            box-shadow: 0 4px 20px {color}20;
        ">
            <h2 style="color: #fff; margin-bottom: 8px; font-size: 18px;">📊 RISK SCORE</h2>
            <div style="
                font-size: 72px;
                font-weight: bold;
                color: {color};
                text-shadow: 0 0 20px {color}60;
                line-height: 1;
            ">{score}</div>
            <div style="color: #888; font-size: 14px; margin-bottom: 12px;">out of 100</div>
            <div style="
                background: {color}30;
                color: {color};
                padding: 8px 16px;
                border-radius: 20px;
                font-weight: bold;
                display: inline-block;
            ">{level_label}</div>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def render_red_flag(flag: RedFlag, index: int):
        """Render a single red flag card"""
        severity_colors = {
            RiskLevel.LOW: ("#22c55e", "🟢"),
            RiskLevel.MEDIUM: ("#eab308", "🟡"),
            RiskLevel.HIGH: ("#f97316", "🟠"),
            RiskLevel.CRITICAL: ("#ef4444", "🔴")
        }
        color, icon = severity_colors.get(flag.severity, ("#6b7280", "⚪"))
        
        st.markdown(f"""
        <div style="
            background: #1e1e2e;
            border-left: 4px solid {color};
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <span style="font-size: 16px; font-weight: bold; color: #fff;">
                    {flag.category.value}
                </span>
                <span style="
                    background: {color}30;
                    color: {color};
                    padding: 4px 12px;
                    border-radius: 12px;
                    font-size: 12px;
                    font-weight: bold;
                ">{icon} {flag.severity.value.upper()}</span>
            </div>
            <p style="color: #ccc; margin-bottom: 8px; font-size: 14px;">{flag.description}</p>
            <div style="
                background: #2a2a3a;
                border-radius: 6px;
                padding: 10px;
                margin-bottom: 8px;
                border-left: 3px solid #666;
            ">
                <span style="color: #888; font-size: 12px;">💬 Quote:</span>
                <p style="color: #aaa; margin: 4px 0 0 0; font-style: italic; font-size: 13px;">"{flag.quote}"</p>
            </div>
            <div style="
                background: {color}15;
                border-radius: 6px;
                padding: 10px;
            ">
                <span style="color: {color}; font-size: 12px;">💡 Saran:</span>
                <p style="color: #ddd; margin: 4px 0 0 0; font-size: 13px;">{flag.suggestion}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def render_green_flag(flag: GreenFlag, index: int):
        """Render a single green flag card"""
        st.markdown(f"""
        <div style="
            background: #1e2e1e;
            border-left: 4px solid #22c55e;
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
        ">
            <div style="font-size: 14px; font-weight: bold; color: #22c55e; margin-bottom: 8px;">
                ✅ {flag.description}
            </div>
            <div style="
                background: #2a3a2a;
                border-radius: 6px;
                padding: 10px;
                border-left: 3px solid #22c55e40;
            ">
                <p style="color: #aaa; margin: 0; font-style: italic; font-size: 13px;">"{flag.quote}"</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def render_recommendations(recommendations: List[str]):
        """Render recommendations section"""
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1a1a2e 0%, #1e3a5f 100%);
            border-radius: 12px;
            padding: 20px;
            margin-top: 16px;
        ">
            <h3 style="color: #fff; margin-bottom: 16px;">💡 Rekomendasi</h3>
        </div>
        """, unsafe_allow_html=True)
        
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"""
            <div style="
                background: #1e1e2e;
                border-radius: 8px;
                padding: 12px 16px;
                margin-bottom: 8px;
                display: flex;
                align-items: center;
            ">
                <span style="
                    background: #3b82f6;
                    color: white;
                    width: 24px;
                    height: 24px;
                    border-radius: 50%;
                    display: inline-flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 12px;
                    font-weight: bold;
                    margin-right: 12px;
                    flex-shrink: 0;
                ">{i}</span>
                <span style="color: #ddd; font-size: 14px;">{rec}</span>
            </div>
            """, unsafe_allow_html=True)

    @staticmethod
    def render_checklist(items: List[str]):
        """Render checklist section"""
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #2e1a2e 0%, #3e1a3e 100%);
            border-radius: 12px;
            padding: 20px;
            margin-top: 16px;
        ">
            <h3 style="color: #fff; margin-bottom: 16px;">✅ Checklist Sebelum Deal</h3>
        </div>
        """, unsafe_allow_html=True)
        
        for item in items:
            st.markdown(f"""
            <div style="
                background: #1e1e2e;
                border-radius: 8px;
                padding: 12px 16px;
                margin-bottom: 8px;
                display: flex;
                align-items: center;
            ">
                <span style="
                    color: #a855f7;
                    margin-right: 12px;
                    font-size: 18px;
                ">☐</span>
                <span style="color: #ddd; font-size: 14px;">{item}</span>
            </div>
            """, unsafe_allow_html=True)

# ============================================
# SAMPLE DATA
# ============================================

SAMPLE_CONVERSATIONS = {
    "🔴 High Risk Client": """Klien: Halo, saya butuh website e-commerce lengkap dengan payment gateway, inventory management, dan mobile app juga ya.

Freelancer: Baik, bisa dijelaskan lebih detail kebutuhannya? Dan timeline serta budget yang diharapkan?

Klien: Pokoknya yang bagus deh, modern gitu. Budget nanti kita nego aja, yang penting hasilnya memuaskan dulu.

Freelancer: Untuk project sekomplex ini biasanya butuh waktu 2-3 bulan. Budget estimasi sekitar 15-25 juta.

Klien: Wah lama banget, saya butuhnya 2 minggu bisa selesai. Kan tinggal bikin doang, sekarang udah banyak template.

Freelancer: Untuk 2 minggu sangat tidak memungkinkan karena fiturnya kompleks.

Klien: Ya diusahakan dong, nanti bayarnya setelah selesai dan saya puas ya. Oh iya revisi unlimited sampai saya ok.

Freelancer: Untuk pembayaran biasanya DP 50% dulu sebelum mulai.

Klien: Gak usah pakai kontrak dan DP segala, ribet. Kita trust-based aja. Ini bisa jadi portfolio bagus buat kamu loh.""",

    "🟡 Medium Risk Client": """Klien: Hi, saya perlu jasa pembuatan landing page untuk product launch kami.

Freelancer: Halo! Boleh tau detail projectnya seperti apa?

Klien: Jadi kami mau launch skincare baru, butuh landing page yang eye-catching dengan form untuk capture leads.

Freelancer: Baik, untuk landing page seperti itu estimasi 3-5 juta dengan timeline 1-2 minggu. Bagaimana?

Klien: Budget kami sekitar 2 juta sih, bisa gak ya? Soalnya ini startup baru.

Freelancer: Hmm, untuk 2 juta bisa tapi fiturnya lebih basic ya.

Klien: Oke deh 2 juta gpp, tapi tambahin juga integration ke Mailchimp sama analytics ya. Deadline-nya seminggu bisa kan?

Freelancer: Untuk penambahan fitur itu ada biaya tambahan lagi.

Klien: Yah, kirain include semua. Ya udah deh nanti kita lihat aja dulu hasilnya gimana.""",

    "🟢 Low Risk Client": """Klien: Selamat siang, saya Budi dari PT Maju Bersama. Kami butuh jasa redesign company profile website kami.

Freelancer: Selamat siang Pak Budi! Silakan jelaskan kebutuhannya.

Klien: Jadi website kami sudah ada tapi designnya outdated. Kami ingin tampilan yang lebih modern dan mobile-friendly. Halaman yang perlu diupdate: Home, About, Services, Portfolio, dan Contact Jean (5 halaman).

Freelancer: Baik, untuk redesign 5 halaman dengan timeline 2-3 minggu, estimasi biaya 8-10 juta. Sudah termasuk 3x revisi.

Klien: Oke, budget kami 10 juta tidak masalah. Untuk timeline 3 minggu juga acceptable. Bisa kirimkan proposalnya?

Freelancer: Siap, saya buatkan proposal dan kontrak kerjanya.

Klien: Baik, setelah deal nanti DP 50% akan kami transfer. Mohon sertakan juga timeline per milestone ya supaya jelas.

Freelancer: Baik Pak, terima kasih. Proposalnya akan saya kirim hari ini.

Klien: Terima kasih. Kami tunggu. Oh iya, untuk komunikasi selanjutnya bisa via email atau WA saya yang ini, biasanya fast response kok."""
}

# ============================================
# MAIN APPLICATION
# ============================================

def main():
    """Main application entry point"""
    
    # Page configuration
    st.set_page_config(
        page_title=Config.APP_TITLE,
        page_icon="🚩",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .stApp {
            background-color: #0e0e1a;
        }
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 30px;
            border-radius: 16px;
            margin-bottom: 24px;
            text-align: center;
        }
        .main-header h1 {
            color: white;
            margin: 0;
            font-size: 2.5rem;
        }
        .main-header p {
            color: rgba(255,255,255,0.8);
            margin: 8px 0 0 0;
            font-size: 1.1rem;
        }
        .stTextArea textarea {
            background-color: #1e1e2e !important;
            color: #fff !important;
            border: 1px solid #333 !important;
            border-radius: 8px !important;
        }
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 32px;
            border-radius: 8px;
            font-weight: bold;
            width: 100%;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 20px rgba(102, 126, 234, 0.4);
        }
        div[data-testid="stSidebar"] {
            background-color: #12121f;
        }
        .sidebar-info {
            background: #1e1e2e;
            padding: 16px;
            border-radius: 12px;
            margin-bottom: 16px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown(f"""
    <div class="main-header">
        <h1>{Config.APP_TITLE}</h1>
        <p>{Config.APP_SUBTITLE}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Pengaturan")
        
        # API Key input
        api_key = st.text_input(
            "🔑 Groq API Key",
            type="password",
            help="Dapatkan API key gratis di console.groq.com"
        )
        
        if not api_key:
            st.warning("⚠️ Masukkan API Key untuk menggunakan fitur analisis AI")
            st.markdown("""
            <div class="sidebar-info">
                <h4>📝 Cara mendapatkan API Key:</h4>
                <ol>
                    <li>Kunjungi <a href="https://console.groq.com" target="_blank">console.groq.com</a></li>
                    <li>Sign up / Login</li>
                    <li>Buat API Key baru</li>
                    <li>Copy dan paste di sini</li>
                </ol>
                <p><strong>✨ 100% GRATIS!</strong></p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Sample conversations
        st.markdown("### 📋 Contoh Percakapan")
        selected_sample = st.selectbox(
            "Pilih contoh:",
            ["-- Pilih Contoh --"] + list(SAMPLE_CONVERSATIONS.keys())
        )
        
        st.markdown("---")
        
        # About section
        st.markdown("""
        <div class="sidebar-info">
            <h4>ℹ️ Tentang Aplikasi</h4>
            <p>Tool ini membantu freelancer & agency mendeteksi tanda-tanda klien bermasalah <b>sebelum</b> deal.</p>
            <p><b>Fitur:</b></p>
            <ul>
                <li>🔍 Deteksi 8 kategori red flags</li>
                <li>📊 Risk scoring 0-100</li>
                <li>💡 Saran actionable</li>
                <li>✅ Checklist sebelum deal</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"<p style='color:#666; font-size:12px; text-align:center;'>v{Config.VERSION}</p>", unsafe_allow_html=True)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 💬 Input Percakapan")
        
        # Pre-fill with sample if selected
        default_text = ""
        if selected_sample and selected_sample != "-- Pilih Contoh --":
            default_text = SAMPLE_CONVERSATIONS[selected_sample]
        
        conversation = st.text_area(
            "Paste percakapan dengan calon klien:",
            value=default_text,
            height=400,
            placeholder="Contoh:\n\nKlien: Halo, saya butuh website e-commerce...\n\nFreelancer: Baik, bisa dijelaskan lebih detail?\n\nKlien: ..."
        )
        
        # Analyze button
        analyze_clicked = st.button("🔍 Analisis Red Flags", use_container_width=True)
    
    with col2:
        st.markdown("### 📊 Hasil Analisis")
        
        if analyze_clicked:
            if not api_key:
                st.error("❌ Mohon masukkan Groq API Key di sidebar terlebih dahulu!")
            elif not conversation.strip():
                st.warning("⚠️ Mohon masukkan percakapan untuk dianalisis!")
            else:
                with st.spinner("🔄 Menganalisis percakapan..."):
                    # Create analyzer and run analysis
                    analyzer = RedFlagAnalyzer(api_key)
                    result = analyzer.analyze(conversation)
                    
                    if result:
                        # Store in session state
                        st.session_state['analysis_result'] = result
        
        # Display results if available
        if 'analysis_result' in st.session_state:
            result = st.session_state['analysis_result']
            
            # Risk Score
            UIComponents.render_risk_meter(result.risk_score, result.risk_level)
            
            # Summary
            st.markdown(f"""
            <div style="
                background: #1e1e2e;
                border-radius: 12px;
                padding: 16px;
                margin: 16px 0;
            ">
                <h4 style="color: #fff; margin-bottom: 8px;">📝 Ringkasan</h4>
                <p style="color: #ccc; margin: 0;">{result.summary}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Tabs for different sections
            tab1, tab2, tab3 = st.tabs(["🚩 Red Flags", "✅ Green Flags", "💡 Rekomendasi"])
            
            with tab1:
                if result.red_flags:
                    for i, flag in enumerate(result.red_flags):
                        UIComponents.render_red_flag(flag, i)
                else:
                    st.success("🎉 Tidak ada red flags terdeteksi!")
            
            with tab2:
                if result.green_flags:
                    for i, flag in enumerate(result.green_flags):
                        UIComponents.render_green_flag(flag, i)
                else:
                    st.info("Tidak ada green flags spesifik yang terdeteksi.")
            
            with tab3:
                if result.recommendations:
                    UIComponents.render_recommendations(result.recommendations)
                
                if result.checklist:
                    UIComponents.render_checklist(result.checklist)
        else:
            # Empty state
            st.markdown("""
            <div style="
                background: #1e1e2e;
                border-radius: 16px;
                padding: 40px;
                text-align: center;
                border: 2px dashed #333;
            ">
                <div style="font-size: 48px; margin-bottom: 16px;">🔍</div>
                <h3 style="color: #888; margin-bottom: 8px;">Belum ada analisis</h3>
                <p style="color: #666;">Masukkan percakapan dengan calon klien dan klik tombol "Analisis Red Flags"</p>
            </div>
            """, unsafe_allow_html=True)

# ============================================
# RUN APPLICATION
# ============================================

if __name__ == "__main__":
    main()
